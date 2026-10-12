"""Relit renders of INSCRIBE's 3D tablet models (INSCRIBE-derived code; the models, renders and anything trained on
them stay local: all rights reserved by INSCRIBE, private research use only -- see README.md, "Data").

A tablet face becomes a height field on a 0.1 mm grid, built as heightfield.py of the local INSCRIBE incision study
builds it (that code stays local), so that sign boxes registered there apply unchanged:
- the model frame is kept when its z axis is (within 20 degrees) the thinnest principal axis, else the PCA frame;
- side +1 is the face whose outward normal is +z, side -1 the -z face, mirrored in x so that it reads like the obverse;
- column = floor((x - x0) / PIX), row = floor(H - 1 - (y - y0) / PIX), row 0 at the top;
- each pixel keeps its highest vertex; holes inside the face are filled from the nearest vertex; outside is NaN.
A render is Lambertian shading under one directional light with cast shadows, times the model's vertex colour where
the scan has one, on a neutral background (the median shade of the face, so the border carries no cue that no
photograph has).
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage

PIX = 0.1                                   # mm per pixel
NORMAL_COS = float(np.cos(np.radians(50)))  # a vertex belongs to a face if its normal is within 50 deg of the face's
# The registered lighting set: azimuth (deg, clockwise from image-up) and elevation (deg above the face).
LIGHTS = ((315, 35), (0, 35), (45, 35), (90, 35), (135, 35), (180, 35), (225, 35), (270, 35),
          (315, 20), (135, 20), (45, 55), (225, 55))
TYPES = {"float": "<f4", "float32": "<f4", "double": "<f8", "uchar": "u1", "uint8": "u1", "char": "i1",
         "short": "<i2", "ushort": "<u2", "int": "<i4", "uint": "<u4"}


def read_ply(path, with_colour: bool = True):
    """Binary little-endian PLY as written by nxsedit: vertex properties from the header (float xyz, optional uchar
    RGBA), triangles as uchar-count int lists. Returns (verts, faces, colour or None)."""
    with open(path, "rb") as f:
        header = b""
        while not header.endswith(b"end_header\n"):
            header += f.readline()
        nv = nf = 0
        vprops, current = [], None
        for ln in header.decode("ascii").splitlines():
            parts = ln.split()
            if parts[:2] == ["element", "vertex"]:
                nv, current = int(parts[2]), "vertex"
            elif parts[:2] == ["element", "face"]:
                nf, current = int(parts[2]), "face"
            elif parts and parts[0] == "property" and current == "vertex":
                vprops.append((parts[2], TYPES[parts[1]]))
        vdt = np.dtype(vprops)
        vrec = np.frombuffer(f.read(nv * vdt.itemsize), dtype=vdt)
        verts = np.stack([vrec["x"], vrec["y"], vrec["z"]], 1).astype(np.float64)
        raw = np.frombuffer(f.read(nf * 13), dtype=np.dtype([("n", "u1"), ("i", "<i4", 3)]))
        if not (raw["n"] == 3).all():
            raise ValueError(f"{path}: non-triangle face")
        faces = raw["i"].astype(np.int64)
    colour = None
    if with_colour and "red" in vdt.names:
        colour = np.stack([vrec[c] for c in ("red", "green", "blue")], 1)
    return verts, faces, colour


def frame(verts: np.ndarray) -> np.ndarray:
    c = verts - verts.mean(0)
    sub = c[:: max(1, len(c) // 200000)]
    _, _, vt = np.linalg.svd(sub, full_matrices=False)
    return np.eye(3) if abs(vt[2][2]) > np.cos(np.radians(20)) else vt


def vertex_normals(verts: np.ndarray, faces: np.ndarray) -> np.ndarray:
    fn = np.cross(verts[faces[:, 1]] - verts[faces[:, 0]], verts[faces[:, 2]] - verts[faces[:, 0]])
    vn = np.zeros_like(verts)
    for k in range(3):
        np.add.at(vn, faces[:, k], fn)
    return vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)


def face_raster(verts, faces, side: int, colour=None):
    """(height field, albedo or None, info) of one face on the PIX grid; info holds the grid's frame."""
    R = frame(verts)
    mu = verts.mean(0)
    p = (verts - mu) @ R.T
    n = vertex_normals(verts, faces) @ R.T
    sel = (n[:, 2] * side > NORMAL_COS) & (p[:, 2] * side > 0)
    q = p[sel]
    x, y, z = q[:, 0] * (1 if side > 0 else -1), q[:, 1], q[:, 2] * side
    x0, y0 = float(x.min()), float(y.min())
    W = int(np.ceil((x.max() - x0) / PIX)) + 1
    H = int(np.ceil((y.max() - y0) / PIX)) + 1
    ix = ((x - x0) / PIX).astype(np.int64)
    iy = (H - 1 - (y - y0) / PIX).astype(np.int64)
    flat = iy * W + ix
    order = np.lexsort((z, flat))
    last = np.ones(len(order), bool)
    last[:-1] = flat[order][1:] != flat[order][:-1]
    top = order[last]
    h = np.full(H * W, np.nan)
    h[flat[top]] = z[top]
    h = h.reshape(H, W)
    alb = None
    if colour is not None:
        a = np.full(H * W, np.nan)
        a[flat[top]] = colour[sel][top].astype(np.float64).mean(1) / 255.0
        alb = a.reshape(H, W)
    valid = np.isfinite(h)
    region = ndimage.binary_fill_holes(ndimage.binary_closing(valid, iterations=3))
    _, (ii, jj) = ndimage.distance_transform_edt(~valid, return_indices=True)
    h = np.where(valid, h, h[ii, jj])
    h[~region] = np.nan
    if alb is not None:
        alb = np.where(valid, alb, alb[ii, jj])
        alb[~region] = np.nan
    info = {"pix": PIX, "H": H, "W": W, "x0": x0, "y0": y0, "mu": mu.tolist(), "R": R.tolist(), "side": side}
    return h, alb, info


def shade(h: np.ndarray, az: float, alt: float, max_shadow_mm: float = 4.0) -> np.ndarray:
    """Lambertian shading under a directional light, with cast shadows traced over the height field."""
    hn = np.where(np.isfinite(h), h, np.nanmin(h))
    gy, gx = np.gradient(hn, PIX)
    nrm = np.stack([-gx, gy, np.ones_like(hn)])
    nrm /= np.linalg.norm(nrm, axis=0)
    a, e = np.radians(az), np.radians(alt)
    light = np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])
    lam = np.clip(np.tensordot(light, nrm, axes=1), 0, None)
    dx, dy, rise = np.sin(a), -np.cos(a), np.tan(e) * PIX
    shadow = np.zeros_like(hn, bool)
    for k in range(1, int(max_shadow_mm / PIX)):
        shadow |= ndimage.shift(hn, (-dy * k, -dx * k), order=0, mode="nearest") > hn + k * rise
    return lam * np.where(shadow, 0.15, 1.0)


def render(h: np.ndarray, alb, az: float, alt: float, ambient: float = 0.18) -> np.ndarray:
    """8-bit grayscale render (the reader's input pipeline needs 8-bit images)."""
    img = ambient + (1 - ambient) * shade(h, az, alt)
    if alb is not None:
        ref = max(float(np.nanpercentile(alb, 95)), 1e-6)
        img = img * (0.35 + 0.65 * np.clip(np.nan_to_num(alb, nan=ref) / ref, 0, 1.2))
    inside = np.isfinite(h)
    img = np.clip(img / max(float(np.percentile(img[inside], 99.5)), 1e-6), 0, 1)
    img[~inside] = float(np.median(img[inside]))
    return (img * 255).round().astype(np.uint8)
