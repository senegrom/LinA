"""Merge per-source manifests into catalogue.tsv, apply the visual-QA overrides
for Commons (kind corrections, exclusions), and print summary tables."""
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from common import ROOT, WORK, read_tsv, write_tsv, log

SOURCES = ["manifest_commons.tsv", "manifest_sigla.tsv", "manifest_ashmolean.tsv",
           "manifest_linearbxyz.tsv", "manifest_ia.tsv"]

# visual QA of contact sheets (cs_unknown_*.jpg, cs_other_*.jpg), 2026-09-24
COMMONS_KIND = {
    "195920995": "photo+drawing", "195922180": "drawing", "199692196": "photo",
    "199692195": "photo", "199692199": "photo", "199692201": "photo", "105402438": "drawing",
    "17430575": "photo", "175182670": "photo", "12628326": "drawing", "173436027": "photo",
    "166267550": "drawing", "165193038": "drawing", "165051178": "photo+drawing",
    "165576175": "drawing", "29977846": "photo", "29977897": "photo", "166263033": "photo",
    "163203779": "drawing", "162074037": "drawing", "159470134": "drawing", "160964206": "drawing",
    "38342003": "photo", "888313": "photo+drawing", "12792603": "photo+drawing",
    "195210597": "drawing", "195088844": "photo+drawing", "53250129": "photo",
    "184385598": "photo", "184532094": "photo", "189346579": "drawing", "184501427": "photo",
    "183820426": "photo", "183085761": "photo", "16204635": "photo", "4494576": "drawing",
    "183808985": "photo", "4317176": "photo", "848401": "photo", "53346614": "photo",
    "848404": "photo", "3671114": "photo", "145394645": "photo", "155628301": "drawing",
    "155627356": "drawing", "155627737": "drawing", "155627058": "drawing", "155627913": "drawing",
    "155626298": "drawing", "159416573": "drawing", "57023538": "photo", "161551955": "drawing",
    "184661504": "photo", "184098236": "photo", "184096788": "photo", "184074598": "photo",
    "158486755": "photo", "29980183": "photo", "168518134": "photo", "168518142": "photo",
    "168518143": "photo", "166875564": "photo", "31764187": "photo", "31764188": "photo",
    "31167914": "photo", "31167913": "photo", "183872654": "photo", "194087933": "drawing",
    "189344444": "drawing", "184188925": "photo", "184307479": "photo", "6514384": "photo",
    "391073": "photo", "39796041": "drawing", "10387207": "photo", "10387185": "photo",
    "161547427": "drawing", "193211247": "drawing", "196185310": "photo+drawing",
    "4490540": "drawing", "187122611": "drawing", "187174489": "drawing", "186342267": "drawing",
    "186346413": "drawing", "186351434": "drawing", "186487523": "drawing", "38342335": "photo",
    "9432564": "photo", "190942054": "drawing",
    "4495615": "drawing", "4495727": "drawing", "4495784": "drawing", "4495831": "drawing",
    "4495849": "drawing", "4495892": "drawing", "4495896": "drawing", "4496010": "drawing",
    "4496037": "drawing", "4496042": "drawing", "4496045": "drawing", "4496051": "drawing",
    "4496055": "drawing",
    # tiny originals fetched in the slow pass (cs_unknown2_00.jpg)
    "4496059": "drawing", "18514941": "drawing", "199798389": "drawing", "165458565": "drawing",
    "165130677": "drawing", "200052562": "drawing", "173525757": "drawing", "173867782": "drawing",
    "164857434": "drawing", "173435387": "drawing",
}
COMMONS_EXCLUDE = {
    "4314053": "Aegean numeral glyph rendering (Linear AB 10000), not an inscription",
    "112977897": "syllabary chart (Lineární písmo B 202112), not an inscription",
    "108310758": "modern gravestone (Grave of Nurihan Fattah), not an ancient inscription",
    "109052767": "museum information board (text panel), no tablet visible",
    "95634584": "museum description panel (text), not an inscription photo",
}


def main():
    rows = []
    excluded = []
    for s in SOURCES:
        part = read_tsv(WORK / s)
        log(s, len(part))
        rows.extend(part)
    out = []
    for r in rows:
        if r["source"] == "wikimedia_commons":
            pid = r["id"].split(":", 1)[1]
            if pid in COMMONS_EXCLUDE:
                excluded.append((r, COMMONS_EXCLUDE[pid]))
                lp = r.get("local_path")
                if lp and Path(lp).exists():
                    dst = WORK / "excluded_commons" / Path(lp).name
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(lp, dst)
                continue
            if pid in COMMONS_KIND and COMMONS_KIND[pid] != r["kind"]:
                r["notes"] = f"kind set by visual check (was {r['kind']}) | " + r["notes"]
                r["kind"] = COMMONS_KIND[pid]
        out.append(r)
    # duplicate detection by sha256
    by_sha = defaultdict(list)
    for r in out:
        if r.get("sha256"):
            by_sha[r["sha256"]].append(r["id"])
    ndup = 0
    for r in out:
        ids = by_sha.get(r.get("sha256"), [])
        if len(ids) > 1:
            ndup += 1
            r["notes"] = "EXACT DUPLICATE (sha256) of " + ",".join(i for i in ids if i != r["id"]) + " | " + r["notes"]
    write_tsv(ROOT / "catalogue.tsv", out)
    log("catalogue rows", len(out), "excluded", len(excluded), "rows in duplicate groups", ndup)
    # summaries
    have = [r for r in out if r.get("local_path")]
    tot = sum(int(r["bytes"] or 0) for r in have)
    log("downloaded files", len(have), f"{tot / 1e9:.2f} GB", "listed-not-downloaded",
        len(out) - len(have))
    c = Counter((r["source"], r["script"], r["kind"], r["license"].split(" <")[0][:60]) for r in have)
    for k, v in sorted(c.items()):
        print(v, *k, sep="\t")
    (WORK / "excluded_commons.tsv").write_text(
        "\n".join(f"{r['id']}\t{why}\t{r['page_url']}" for r, why in excluded), encoding="utf-8")


if __name__ == "__main__":
    main()
