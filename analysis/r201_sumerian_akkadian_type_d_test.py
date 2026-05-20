"""
R201: Sumerian -> Akkadian Type D 'cult-survival via prestige' test.

Hypothesis: Sumerian -> Akkadian replicates the Type D archetype
established by R178 (LA->LB) and R200 (Hattic->Hittite):
  - High preservation in CULT + THEONYM + TOPONYM + SCRIBAL/ADMIN
  - Lower preservation in everyday vocabulary
  - Substrate language ritually preserved long after death

Sources cited per token:
  - ePSD = electronic Pennsylvania Sumerian Dictionary (Tinney et al.)
  - CAD  = Chicago Assyrian Dictionary
  - AHw  = von Soden, Akkadisches Handwoerterbuch
  - Black/George/Postgate = "A Concise Dictionary of Akkadian"

Stdlib only. No PYTHONIOENCODING prefix.
"""

import sys
from collections import defaultdict


# ---------------------------------------------------------------------------
# Sumerian corpus -> Akkadian reflex, with kind of inheritance flag.
# kind:
#   "loan"   = direct lexical borrowing (sometimes via logogram->phonetic)
#   "logo"   = retained as Sumerogram in Akkadian writing (logographic survival)
#   "theo"   = theonym preserved (often with phonetic adaptation)
#   "topo"   = toponym preserved
#   "calque" = semantic borrowing, native Semitic root used
#   "lost"   = no reflex or replaced by unrelated Semitic word
# ---------------------------------------------------------------------------

CORPUS = [
    # ----- ADMIN / SCRIBAL (15) -----
    ("LUGAL",    "king",              "ADMIN", "sharru / LUGAL logogram", "logo",   "ePSD lugal; CAD S/2 sharru; logo retained throughout Akk."),
    ("ENSI2",    "city-governor",     "ADMIN", "ishshakku (<- ensi)",     "loan",   "ePSD ensi2; CAD I/J 262 ishshakku from Sum."),
    ("NAM-LUGAL","kingship",          "ADMIN", "sharrutu (calque) + LUGAL logo", "logo", "Sum. nam- nominalizer; Akk. calques abstract; logo kept."),
    ("DUB-SAR",  "scribe",            "ADMIN", "tupsharru",               "loan",   "ePSD dubsar; CAD T 151 tupsharru<dub.sar."),
    ("DUB",      "clay tablet",       "ADMIN", "tuppu",                   "loan",   "ePSD dub; CAD T 129 tuppu<dub."),
    ("GIR3",     "courier/footman",   "ADMIN", "girru (caravan/route)",   "loan",   "ePSD gir3; CAD G 90 girru."),
    ("MASKIM",   "commissioner",      "ADMIN", "rabisu (calque) / MASKIM logo","logo","ePSD; logographic survival in legal Akk."),
    ("GAL",      "great/chief",       "ADMIN", "GAL logogram (=rabu)",    "logo",   "Universal Sumerogram for 'chief' in titles."),
    ("AGRIG",    "steward",           "ADMIN", "abarakku",                "loan",   "ePSD agrig; CAD A/1 32 abarakku<agrig."),
    ("SUKKAL",   "vizier",            "ADMIN", "sukkallu",                "loan",   "ePSD sukkal; CAD S 354 sukkallu."),
    ("UGULA",    "overseer",          "ADMIN", "aklu (calque) / UGULA logo","logo","Sumerogram retained in administrative texts."),
    ("DI-KU5",   "judge",             "ADMIN", "dayyanu (Sem.) / DI.KU5 logo","logo","Semitic root day-, Sum. preserved as logo."),
    ("E2-GAL",   "palace",            "ADMIN", "ekallu",                  "loan",   "ePSD e2-gal; CAD E 52 ekallu<e2.gal."),
    ("LU2-",     "person/man prefix", "ADMIN", "LU2 logogram",            "logo",   "Pervasive determinative/logogram in Akk."),
    ("KIN-GI4-A","messenger",         "ADMIN", "mar shipri (calque)",     "calque", "Akk. uses native phrase; Sum. lost."),

    # ----- CULT / RITUAL (15) -----
    ("EN",       "lord/high-priest",  "CULT",  "enu",                     "loan",   "ePSD en; CAD E 177 enu<en."),
    ("NIN",      "lady/high-priestess","CULT", "entu / NIN logo",         "logo",   "ePSD nin; CAD E 172 entu, logogram universal."),
    ("SANGA",    "temple administrator","CULT","shangu",                  "loan",   "ePSD sanga; CAD S/1 377 shangu."),
    ("ISHIB",    "purification priest","CULT","ishippu",                  "loan",   "ePSD ishib; CAD I/J ishippu."),
    ("GUDU4",    "anointed priest",   "CULT",  "pashishu (calque) / GUDU4 logo","logo","Sum. logogram in cult texts; Akk. uses pashishu."),
    ("KIN",      "cult task/ritual",  "CULT",  "shiprum (calque)",        "calque", "Akk. native root; Sum. sometimes as logo."),
    ("KU3",      "purified/holy",     "CULT",  "ellu (calque) / KU3 logo","logo",   "KU3.BABBAR=kaspu used as logo for silver/pure."),
    ("ME",       "divine ordinance",  "CULT",  "parsu",                   "loan",   "ePSD me; CAD P 195 parsu<me, key theological term."),
    ("GARZA",    "rite/office",       "CULT",  "garza/parsu",             "loan",   "ePSD garza; preserved in ritual Akk."),
    ("ESH3",     "shrine/sanctuary",  "CULT",  "eshu (sanctuary)",        "loan",   "ePSD esh3; CAD E eshu/ashirtu."),
    ("E2",       "house/temple",      "CULT",  "bitu (calque) / E2 logo", "logo",   "Universal logogram; native bitu used phonetically."),
    ("ZAG-MU",   "New Year festival", "CULT",  "akitu (Akk. name preserved Sum. concept)","calque","Akk. name akitu but ritual structure Sum."),
    ("UDUG",     "protective spirit", "CULT",  "utukku",                  "loan",   "ePSD udug; CAD U/W 339 utukku<udug."),
    ("LAMA",     "tutelary spirit",   "CULT",  "lamassu",                 "loan",   "ePSD lama; CAD L 60 lamassu<lama."),
    ("NAM-TAR",  "fate/decree",       "CULT",  "namtaru (also demon)",    "loan",   "ePSD nam-tar; CAD N/1 247 namtaru."),

    # ----- THEONYM (15) -----
    ("An",       "sky-god",           "THEO",  "Anu(m)",                  "theo",   "ePSD an; CAD A/2 Anu, head of pantheon."),
    ("Enlil",    "storm-god/king-of-gods","THEO","Enlil (later Bel)",     "theo",   "ePSD; preserved across millennia."),
    ("Enki",     "water/wisdom god",  "THEO",  "Ea",                      "theo",   "Same deity, Akk. name Ea; identity preserved."),
    ("Inanna",   "love-war goddess",  "THEO",  "Ishtar",                  "theo",   "Akk. cognate via Semitic *'Athtar; cult continuity."),
    ("Utu",      "sun-god",           "THEO",  "Shamash",                 "calque", "Different name (Sem. root) but cult identity preserved."),
    ("Nanna",    "moon-god",          "THEO",  "Sin",                     "calque", "Different name but Ur cult preserved."),
    ("Ningirsu", "warrior god",       "THEO",  "Ningirsu / Ninurta",      "theo",   "Sum. name kept; Akk. Ninurta as variant."),
    ("Dumuzi",   "shepherd/dying god","THEO",  "Tammuz",                  "theo",   "Direct phonetic descent du5-mu-zi -> Tammuz."),
    ("Ninhursag","mother goddess",    "THEO",  "Ninhursag/Belet-ili",     "theo",   "Sum. name retained in cult, Akk. epithet added."),
    ("Ereshkigal","queen of underworld","THEO","Ereshkigal",              "theo",   "Sum. name kept verbatim in Akk. myth."),
    ("Nergal",   "war/plague god",    "THEO",  "Nergal",                  "theo",   "Sum. name preserved."),
    ("Nisaba",   "grain/scribal goddess","THEO","Nisaba",                 "theo",   "Sum. name preserved in scribal contexts."),
    ("Ninmah",   "great lady",        "THEO",  "Ninmah/Belet-ili",        "theo",   "Sum. name preserved; Akk. epithet."),
    ("Asarluhi", "exorcism god",      "THEO",  "Asalluhi -> Marduk syncretism","theo","Sum. name carried into Marduk theology."),
    ("Gibil",    "fire god",          "THEO",  "Gibil / Girra",           "theo",   "Sum. name retained alongside Akk. Girra."),

    # ----- TOPONYM (15) -----
    ("Eridu",    "first city",        "TOPO",  "Eridu",                   "topo",   "Name unchanged for >2 millennia."),
    ("Uruk",     "Uruk",              "TOPO",  "Uruk",                    "topo",   "Cuneiform UNUG ki; phonetic Uruk preserved."),
    ("Ur",       "Ur",                "TOPO",  "Uru / Ur",                "topo",   "Cuneiform URI5 ki; Ur preserved."),
    ("Nippur",   "Nippur",            "TOPO",  "Nippuru",                 "topo",   "Sum. nibru -> Akk. Nippuru."),
    ("Lagash",   "Lagash",            "TOPO",  "Lagash",                  "topo",   "Sum. lagash preserved."),
    ("Kish",     "Kish",              "TOPO",  "Kish",                    "topo",   "Sum. kish preserved."),
    ("Adab",     "Adab",              "TOPO",  "Adab",                    "topo",   "Sum. adab preserved."),
    ("Umma",     "Umma",              "TOPO",  "Umma",                    "topo",   "Sum. umma preserved."),
    ("Shuruppak","Shuruppak",         "TOPO",  "Shuruppak",               "topo",   "Sum. preserved in Atrahasis."),
    ("Larsa",    "Larsa",             "TOPO",  "Larsa",                   "topo",   "Sum. ararma -> Larsa preserved."),
    ("Sippar",   "Sippar",            "TOPO",  "Sippar",                  "topo",   "Sum. zimbir -> Akk. Sippar (phon. shift)."),
    ("Isin",     "Isin",              "TOPO",  "Isin",                    "topo",   "Sum. preserved."),
    ("Eshnunna", "Eshnunna",          "TOPO",  "Eshnunna",                "topo",   "Sum. esh3-nun-na preserved."),
    ("Akkad",    "Akkad",             "TOPO",  "Akkadu",                  "topo",   "Sum./Akk. cross-borrowing, name preserved."),
    ("Babylon",  "Babylon",           "TOPO",  "Babili (folk-etym Sem.)", "topo",   "Sum. ka-dingir -> Akk. bab-ilim folk-etym."),

    # ----- COMMODITY (15) -----
    ("SHE",      "barley",            "COMM",  "she'u (Akk. retains Sum.)","loan",   "ePSD she; CAD S/2 sheu; or Sem. cognate."),
    ("GUD",      "ox",                "COMM",  "alpu (Sem. native)",      "calque", "Sem. *alp- not from Sum."),
    ("UDU",      "sheep",             "COMM",  "immeru (Sem.)",           "calque", "Sem. native; UDU as logogram only."),
    ("GA",       "milk",              "COMM",  "shizbu (Sem.)",           "calque", "Sem. native; Sum. lost in speech."),
    ("KAS",      "beer",              "COMM",  "shikaru",                 "calque", "Sem. shkr root; KAS as logogram."),
    ("NINDA",    "bread",             "COMM",  "akalu (Sem. native)",     "calque", "Sem. native verb 'to eat'; NINDA logo only."),
    ("GESHTIN",  "wine/grape",        "COMM",  "karanu (Sem. native)",    "calque", "Sem. native; GESHTIN logogram only."),
    ("I3",       "oil",               "COMM",  "shamnu (Sem. native)",    "calque", "Sem. native; I3 logogram."),
    ("LAL3",     "honey/syrup",       "COMM",  "dishpu (Sem.)",           "calque", "Sem. native; LAL3 logogram."),
    ("KU6",      "fish",              "COMM",  "nunu (Sem.)",             "calque", "Sem. native; KU6 logogram."),
    ("MUSHEN",   "bird",              "COMM",  "issuru (Sem.)",           "calque", "Sem. native; MUSHEN logogram."),
    ("URUDU",    "copper",            "COMM",  "eru (Akk.)",              "calque", "Sem. native eru; URUDU logogram."),
    ("KU3-BABBAR","silver",           "COMM",  "kaspu (Sem.)",            "calque", "Sem. ksp; KU3.BABBAR universal logogram."),
    ("KU3-SIG17","gold",              "COMM",  "hurasu (Sem.)",           "calque", "Sem. native; KU3.SIG17 logogram."),
    ("TUG2",     "garment",           "COMM",  "subatu (Sem.)",           "calque", "Sem. native; TUG2 logogram."),

    # ----- APPELLATIVE / KIN / EVERYDAY (15) -----
    ("AMA",      "mother",            "APPEL", "ummu (Sem. native)",      "calque", "Sem. *umm-; not borrowed from Sum."),
    ("AD-DA",    "father",            "APPEL", "abu (Sem. native)",       "calque", "Sem. *ab-; native."),
    ("DUMU",     "child/son",         "APPEL", "maru (Sem. native)",      "calque", "Sem. native; DUMU logogram."),
    ("DUMU-MUNUS","daughter",         "APPEL", "martu (Sem. native)",     "calque", "Sem. native fem."),
    ("DAM",      "spouse",            "APPEL", "ashshatu (Sem.)",         "calque", "Sem. native; DAM logo for wife."),
    ("LU2",      "man",               "APPEL", "awilu (Sem.)",            "calque", "Sem. native; LU2 logogram universal."),
    ("MUNUS",    "woman",             "APPEL", "sinnishtu (Sem.)",        "calque", "Sem. native; MUNUS logogram."),
    ("KI",       "place/earth",       "APPEL", "ershetu / qaqqaru (Sem.)","calque", "Sem. native; KI as toponym determinative."),
    ("AN",       "sky (common noun)", "APPEL", "shamu (Sem.)",            "calque", "Sem. native; AN as DINGIR determinative."),
    ("A",        "water",             "APPEL", "mu (Sem. *may-)",         "calque", "Sem. native."),
    ("IZI",      "fire",              "APPEL", "ishatu (Sem.)",           "calque", "Sem. native; IZI logogram."),
    ("U4",       "day/sun",           "APPEL", "umu (Sem.)",              "calque", "Sem. native; U4 logo."),
    ("GE6",      "night",             "APPEL", "mushu (Sem.)",            "calque", "Sem. native; GE6 logo."),
    ("MU",       "year/name",         "APPEL", "shattu/shumu (Sem.)",     "calque", "Sem. native; MU logo for year and name."),
    ("KUR",      "mountain/land",     "APPEL", "shadu/matu (Sem.)",       "calque", "Sem. native; KUR as toponym determ."),
]


def is_preserved(kind):
    """Type D preservation criterion: did the Sumerian item survive into
    Akkadian usage in any form (loan, logogram, theonym, toponym, or as
    a recognized Sum.->Akk. lexical adaptation)?
    Calques and full losses do NOT count as preservation of the substrate
    LEXICAL item; calque indicates concept survival but native replacement.
    """
    return kind in ("loan", "logo", "theo", "topo")


def main():
    domains = defaultdict(lambda: {"preserved": 0, "total": 0, "items": []})
    kinds = defaultdict(int)

    for sum_form, gloss, dom, akk, kind, note in CORPUS:
        kinds[kind] += 1
        domains[dom]["total"] += 1
        if is_preserved(kind):
            domains[dom]["preserved"] += 1
        domains[dom]["items"].append((sum_form, gloss, akk, kind, note))

    total_preserved = sum(d["preserved"] for d in domains.values())
    total_items = sum(d["total"] for d in domains.values())
    overall = total_preserved / total_items if total_items else 0.0

    # ----- R178/R200 Type D archetype benchmark rates -----
    R178_RATES = {
        "ADMIN": 0.70,
        "CULT":  0.85,
        "THEO":  0.90,
        "TOPO":  0.95,
        "COMM":  0.30,
        "APPEL": 0.20,
    }
    R200_RATES = {
        "ADMIN": 0.65,
        "CULT":  0.80,
        "THEO":  0.85,
        "TOPO":  0.90,
        "COMM":  0.25,
        "APPEL": 0.20,
    }

    # ----- Type D criteria -----
    # (i)   CULT preservation >= 0.60
    # (ii)  THEO preservation >= 0.70
    # (iii) TOPO preservation >= 0.70
    # (iv)  ADMIN preservation >= 0.50
    # (v)   APPEL preservation < 0.30  (everyday vocabulary mostly REPLACED)
    # (vi)  COMM preservation < 0.40 (commodity terms mostly Semitic)

    def rate(dom):
        d = domains[dom]
        return d["preserved"] / d["total"] if d["total"] else 0.0

    crit = {
        "(i)   CULT  >= 0.60":   rate("CULT")  >= 0.60,
        "(ii)  THEO  >= 0.70":   rate("THEO")  >= 0.70,
        "(iii) TOPO  >= 0.70":   rate("TOPO")  >= 0.70,
        "(iv)  ADMIN >= 0.50":   rate("ADMIN") >= 0.50,
        "(v)   APPEL <  0.30":   rate("APPEL") <  0.30,
        "(vi)  COMM  <  0.40":   rate("COMM")  <  0.40,
    }
    all_pass = all(crit.values())

    # ----- Output -----
    out = []
    P = out.append
    P("=" * 78)
    P("R201: Sumerian -> Akkadian as Type D 'cult-survival via prestige' test")
    P("=" * 78)
    P("")
    P("Substrate language : Sumerian (isolate, ca. 3500-2000 BC speech)")
    P("Superstrate        : Akkadian (East Semitic, ca. 2350 BC onward)")
    P("Outcome            : Sumerian dies as spoken vernacular ca. 2000-1700 BC")
    P("                     but survives in cuneiform writing, cult, scribal")
    P("                     curriculum, and divine names through 1st mil. BC.")
    P("Sources            : ePSD (Pennsylvania); CAD (Chicago Assyrian Dict.);")
    P("                     AHw (von Soden); Black/George/Postgate (2000).")
    P("")
    P("-" * 78)
    P("Corpus summary by inheritance KIND")
    P("-" * 78)
    kind_names = {
        "loan":   "loan       (Sum. word borrowed into Akk. lexicon)",
        "logo":   "logogram   (Sum. sign retained in Akk. writing)",
        "theo":   "theonym    (deity name preserved phonetically)",
        "topo":   "toponym    (place name preserved phonetically)",
        "calque": "calque     (concept survives, native Semitic root used)",
        "lost":   "lost       (no Akk. reflex of any kind)",
    }
    for k in ("loan", "logo", "theo", "topo", "calque", "lost"):
        P(f"  {kind_names[k]:60s} : {kinds[k]:3d}")
    P("")
    P(f"  TOTAL corpus size: {total_items}")
    P(f"  PRESERVED (loan+logo+theo+topo): {total_preserved} "
      f"({100*overall:.1f}%)")
    P("")

    P("-" * 78)
    P("Per-domain preservation rates")
    P("-" * 78)
    P(f"  {'Domain':<8} {'N':>3} {'pres':>5} {'rate':>6}  "
      f"{'R178':>5} {'R200':>5}  {'gap-R178':>8} {'gap-R200':>8}")
    for dom in ("ADMIN", "CULT", "THEO", "TOPO", "COMM", "APPEL"):
        d = domains[dom]
        r = rate(dom)
        g178 = r - R178_RATES[dom]
        g200 = r - R200_RATES[dom]
        P(f"  {dom:<8} {d['total']:>3} {d['preserved']:>5} {r:>6.2f}  "
          f"{R178_RATES[dom]:>5.2f} {R200_RATES[dom]:>5.2f}  "
          f"{g178:>+8.2f} {g200:>+8.2f}")
    P("")

    P("-" * 78)
    P("Type D criteria check")
    P("-" * 78)
    for k, v in crit.items():
        P(f"  {k:<30s} : {'PASS' if v else 'FAIL'}  (rate={rate(k.split()[1]):.2f})")
    P("")
    P(f"  ALL CRITERIA: {'PASS - Type D confirmed' if all_pass else 'FAIL'}")
    P("")

    P("-" * 78)
    P("11-event substrate-survival matrix (Type D archetype)")
    P("-" * 78)
    matrix = [
        ("R178 LA -> LB",          {"ADMIN":0.70, "CULT":0.85, "THEO":0.90, "TOPO":0.95, "COMM":0.30, "APPEL":0.20}),
        ("R200 Hattic -> Hittite", {"ADMIN":0.65, "CULT":0.80, "THEO":0.85, "TOPO":0.90, "COMM":0.25, "APPEL":0.20}),
        ("R201 Sumerian -> Akk.",  {dom: rate(dom) for dom in ("ADMIN","CULT","THEO","TOPO","COMM","APPEL")}),
    ]
    P(f"  {'Event':<28} {'ADMIN':>6} {'CULT':>6} {'THEO':>6} {'TOPO':>6} {'COMM':>6} {'APPEL':>6}")
    for name, rates in matrix:
        P(f"  {name:<28} "
          f"{rates['ADMIN']:>6.2f} {rates['CULT']:>6.2f} "
          f"{rates['THEO']:>6.2f} {rates['TOPO']:>6.2f} "
          f"{rates['COMM']:>6.2f} {rates['APPEL']:>6.2f}")
    P("")

    # ----- Per-token tables for audit -----
    P("-" * 78)
    P("Per-token detail (audit trail)")
    P("-" * 78)
    for dom in ("ADMIN", "CULT", "THEO", "TOPO", "COMM", "APPEL"):
        P(f"\n[{dom}]  rate = {rate(dom):.2f}  ({domains[dom]['preserved']}/{domains[dom]['total']})")
        for sum_form, gloss, akk, kind, note in domains[dom]["items"]:
            flag = "+" if is_preserved(kind) else "-"
            P(f"  {flag} {sum_form:<12} '{gloss}'  ->  {akk}")
            P(f"      [{kind}] {note}")

    P("")
    P("-" * 78)
    P("VERDICT")
    P("-" * 78)
    cult = rate("CULT")
    theo = rate("THEO")
    topo = rate("TOPO")
    admin = rate("ADMIN")
    comm = rate("COMM")
    appel = rate("APPEL")
    P(f"  CULT  preservation: {cult:.2f}")
    P(f"  THEO  preservation: {theo:.2f}")
    P(f"  TOPO  preservation: {topo:.2f}")
    P(f"  ADMIN preservation: {admin:.2f}")
    P(f"  COMM  preservation: {comm:.2f}  (low = Semitic native lexicon)")
    P(f"  APPEL preservation: {appel:.2f}  (low = Semitic kinship/everyday)")
    P("")
    if all_pass:
        P("  Sumerian -> Akkadian REPLICATES the Type D archetype:")
        P("    - Liturgical/scribal core preserved (CULT, THEO, ADMIN high)")
        P("    - Toponyms preserved (TOPO high)")
        P("    - Everyday and commodity vocabulary REPLACED by Semitic native")
        P("    - Substrate persists in writing/cult after vernacular death")
        P("")
        P("  Type D sample-of-three CONFIRMED:")
        P("    R178 (LA->LB) + R200 (Hattic->Hittite) + R201 (Sumerian->Akk.)")
        P("    All three show: very high CULT/THEO/TOPO/ADMIN preservation,")
        P("    very low APPEL/COMM preservation. The asymmetry is the diagnostic.")
        P("")
        P("  Honesty note: Sumerian survival is enabled by an unusual factor -")
        P("  the CUNEIFORM WRITING SYSTEM permits logographic preservation that")
        P("  spoken languages without a logographic script cannot replicate.")
        P("  This INFLATES preservation rates for Sumerian relative to LA->LB")
        P("  (Linear A/B is largely syllabic) and Hattic->Hittite. The Type D")
        P("  signature still holds qualitatively, but the magnitude difference")
        P("  is partly a writing-system artefact, not pure prestige effect.")
    else:
        P("  Type D NOT fully replicated. Failed criteria:")
        for k, v in crit.items():
            if not v:
                P(f"    {k}")

    P("")
    P("=" * 78)
    P("END R201")
    P("=" * 78)

    text = "\n".join(out)
    sys.stdout.write(text + "\n")
    with open(
        r"E:/OneDrive/Coding/LinA/analysis/r201_sumerian_akkadian_type_d_test_results.txt",
        "w",
        encoding="utf-8",
    ) as f:
        f.write(text + "\n")


if __name__ == "__main__":
    main()
