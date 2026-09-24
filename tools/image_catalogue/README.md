# Image catalogue of Linear A / Linear B inscriptions

These scripts collect photographs and drawings of Aegean inscriptions from lawful, openly served sources. The images
are used locally to train and test the sign reader (`tools/signreader/`).
- **Rate limits:** requests to any one host are at least 1.1 s apart.
- **Robots and terms:** robots.txt is honoured, and each site's terms are checked; sites that forbid scraping or bulk
  download are only listed.
- **User-Agent:** descriptive, with no personal data.
- **Storage:** everything goes under `LINA_IMAGE_CATALOGUE` (default: the gitignored
  `data/intake/local/image_catalogue`), with one manifest row per file in `catalogue.tsv`: source, URL, licence, credit,
  size and sha256.
- **Nothing downloaded is committed.**

| Script | Source |
|---|---|
| `commons_discover.py`, `commons_collect.py`, `commons_collect_signs.py`, `commons_review.py`, `commons_select_download.py` | Wikimedia Commons (API; per-file licences; standard thumbnail sizes as the server requests) |
| `sigla_scrape.py`, `sigla_annotations.py` | SigLA, sigla.phis.me (CC BY-NC-SA 4.0): drawings and labelled sign boxes |
| `linearb_xyz_fetch.py`, `linearb_xyz_manifest.py` | linearb.xyz / LinearBExplorer (GitHub): Linear B photos, facsimiles and sign boxes (no licence stated: local research copy only) |
| `ashmolean_evans.py` | Ashmolean "Sir Arthur Evans" website gallery (Knossos Linear B photos; rights uncertain: local only) |
| `ia_scripta_minoa.py` | Internet Archive: Evans, *Scripta Minoa* I (1909), public domain |
| `dataset_search.py`, `museum_probe.py` | searches for open sign datasets and museum APIs (listing only) |
| `build_catalogue.py`, `write_readme.py` | manifest and catalogue README |

**Built on 2026-09-24:** 4,711 files (about 1 GB) were downloaded and 20 were listed but not downloaded.
- linearb.xyz: 3,511
- SigLA: 802
- Commons: 352
- Ashmolean: 44
- Internet Archive: 2

**Not used, and why:**
- LiBER and PA-I-TO: all rights reserved, or reproduction prohibited.
- Flickr: its terms forbid scraping.
- Louvre: robots.txt blocks AI crawlers from its images.
- British Museum: the site did not resolve from here.

**Legal basis for the local copies (Germany):** §§ 44b, 60c and 60d UrhG, and § 68 UrhG for faithful photographs of
public-domain objects. Drawings and tracings stay protected. Material marked NC, with no licence, or uncertain must not
be redistributed.

**RILA-S1 is never sought or used.** The lineara.xyz image of PK Za 28, credited to Zurbach and Del Freo, is not in any
training set.
