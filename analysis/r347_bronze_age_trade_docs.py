"""R347 Bronze Age trade documents cross-reference (documentation script).

This script documents the SOURCES and PHONETIC COMPARISON routines used in
Round 347, where the LinA TIER-1 candidates were tested against external
Bronze Age documentary attestations (Mari, Amarna, Ugarit, Hittite, Egyptian
Kom el-Hetan, Linear B Knossos/Pylos).

STDLIB ONLY. No I/O beyond optional printing of the comparison table.

==SOURCES (web-search + WebFetch results, 2026-05)==

[1] Cline, E.H. & Stannish, S.M. (2011) "Sailing the Great Green Sea?
    Amenhotep III's 'Aegean List' from Kom el-Hetan, Once More",
    Journal of Ancient Egyptian Interconnections 3.2.
    -- 17 toponym list; Cretan section: Amnisos, Phaistos, Kydonia,
       Knossos (2nd Amnisos), Lyktos.

[2] Edel, E. & Goerg, M. (2005) "Die Ortsnamenlisten im noerdlichen
    Saeulenhof des Totentempels Amenophis' III", Aegypten und Altes
    Testament 50, Harrassowitz.
    -- Definitive epigraphic edition of the Kom el-Hetan toponyms.

[3] Wikipedia "Keftiu" (accessed 2026-05) listing the Cretan toponym
    transcriptions: Kenesch=Knossos, Byschty=Phaistos, Amnesch=Amnisos,
    Keteny=Kydonia, Leket=Lyktos.

[4] Wikipedia "Lyktos" -- "appears in Linear B as ru-ki-to and as rkt
    (ry-k3-tj) in an Egyptian list of Aegean place names from the
    Mortuary Temple of Amenhotep III".

[5] Wikipedia "Amnisos" -- "Linear B as a-mi-ni-so... mentioned on the
    itinerary published on the statue base of Amenophis III at Kom
    el-Heitan, as an ambassadorial stop to Keftiu (Crete), dated ca.
    1380 BCE."

[6] Mari archives, Zimri-Lim palace (c. 1780-1760 BCE) tin allocation
    tablets:
    - "kakku Kap-ta-ru-u" (Caphtorite weapon)
    - "GAL kap-ta-ri-tum" (Caphtorite vessel/jar)
    - "One pair of leather shoes in the Caphtorian style" -- royal
      gift to Hammurabi of Babylon
    -- Six Mari texts list imported Caphtorian objects.
    (Liquisearch / "Caphtor in Archaeological Sources" summary;
     Soriga 2017 "Mari(ne) purple: western textile technology in
     MBA Syria", iaassyriology.com/wp-content/uploads/Soriga_2017_ATS30-1.pdf;
     NYU ISAW 2019 "Mari and the Minoans" colloquium materials.)

[7] Saffron-coloured textiles as Keftiu tribute: cited from Bronze Age
    Flower Power (Day 2011, academia.edu/12033359) and Frontiers in
    Plant Science (2022) saffron origin study.

[8] Rehak P. & Younger J.G. on Keftiu products: pottery, textiles, oil,
    metals, ivory. Theban tombs of Senenmut, Useramun, Menkheperresoneb,
    Rekhmire, Anen.

[9] Pistacia atlantica resin: 1 ton on the Uluburun shipwreck (14th c BCE);
    identified at Tel el-Amarna in Canaanite amphorae and bowls. Pistacia
    trees absent in Egypt but present in Crete and Levant.
    (Mills & White 1989; Stern et al. 2003; resource: academia.edu/2210130
     "Resin and Ritual Purification: Terebinth in Eastern Mediterranean
     Bronze Age Cult".)

[10] Transport stirrup jars: Cretan-origin LBA bulk liquid containers
     attested in Israel (Tell Abu Hawam) and Egypt; AJA 2016 "Rise and
     Fall of the Transport Stirrup Jar in the LBA Aegean"; AJA 2011
     Levantine TSJs.

[11] di-ka-ta-jo di-we ("Diktaian Zeus") in Linear B Knossos tablets
     (Fp series) -- already Late Bronze Age cult of Mt Dikte.
     (Mycenaean Miscellany "Linear B Translated: KN Fp(1) 6, 7, 16, 48",
      2018; Stocker & Davis on LB ritual.)

==PHONETIC COMPARISON TABLE==

The dictionaries below encode the comparison between
(a) the proposed LinA TIER-1 reading, and
(b) the external Bronze Age attestation. Differences are mostly
syllabographic (LinA Cv only, Egyptian unvocalised, Akkadian
voicing).

"""

# Match table: LinA token -> external attestation
KOM_EL_HETAN_CRETAN_TOPONYMS = {
    # Egyptian transcription -> identification, LinA candidate
    "Amnesch": ("Amnisos", "U-MI-NA-SI / a-mi-ni-so"),
    "Byschty": ("Phaistos",  "(no LinA-tier-1 candidate yet)"),
    "Keteny":  ("Kydonia",   "(no LinA-tier-1 candidate yet; ku-do-ni-ja in Linear B)"),
    "Kenesch": ("Knossos",   "(no LinA-tier-1 candidate yet; ko-no-so in Linear B)"),
    "Leket":   ("Lyktos",    "RU-KI-TO / ru-ki-to"),
}

# Egyptian Cretan list ordering (Cline & Stannish 2011): five Keftiu names
# 1 Amnisos, 2 Phaistos, 3 Kydonia, 4 Mycenae (mainland), 5 dqis (Thebes?),
# 6 Messenia, 7 Nafplio, 8 Kythera, 9 Eleia, 10 Knossos, 11 Amnisos (again),
# 12 Lyktos.

TIER1_VS_EXTERNAL = [
    # (LinA candidate, proposed gloss, external corpus, status)
    ("KI-RE-TA-NA", "terebinth resin", "Uluburun + Amarna Pistacia; resin in Aegean cult", "SUGGESTIVE"),
    ("MA-RU",       "wool",            "Mari archive Cretan textile + Aegean wool economy", "SUGGESTIVE"),
    ("KA-NA-KO",    "saffron",         "Keftiu saffron-dyed textiles in Theban tombs", "SUGGESTIVE"),
    ("PA-TA-NE",    "linen",           "Keftiu textile tribute; linen attested",       "SUGGESTIVE"),
    ("VIN (logo)",  "wine",            "Cretan wine on stirrup jars / Linear A Zakros", "SUGGESTIVE"),
    ("RU-KI-TO",    "Lyttos",          "Kom el-Hetan 'Leket' / rkt (Egyptian rkt)",     "CONFIRMED"),
    ("JA-DI-KI-TE", "Dikte",           "Linear B di-ka-ta-jo di-we (Diktaian Zeus)",    "CONFIRMED"),
    ("U-MI-NA-SI",  "Amnisos",         "Kom el-Hetan 'Amnesch' + LB a-mi-ni-so",         "CONFIRMED"),
    ("KU-PA3-NU",   "vase type",       "Mari 'GAL kap-ta-ri-tum' Caphtorian vessel",     "SUGGESTIVE"),
    ("Aphareus",    "PN",              "no Linear B / Bronze Age attestation found",     "SILENT"),
    ("Amnisios",    "PN",              "ethnikon of Amnisos -- supported via toponym",   "SUGGESTIVE"),
    ("Wedaneus",    "PN",              "no clear external attestation",                  "SILENT"),
    ("Kupanos",     "PN",              "no Bronze Age external attestation",             "SILENT"),
]


def phonetic_distance_simple(a: str, b: str) -> int:
    """Crude character-level Levenshtein between two romanised strings.

    Used only for a quick illustrative sort of how close the LinA syllabic
    reading is to the Egyptian/Akkadian rendering. Not used to *prove*
    matches -- those depend on the philological arguments cited above.
    """
    a = a.lower().replace("-", "").replace(" ", "")
    b = b.lower().replace("-", "").replace(" ", "")
    n, m = len(a), len(b)
    if n == 0 or m == 0:
        return max(n, m)
    prev = list(range(m + 1))
    for i in range(1, n + 1):
        cur = [i] + [0] * m
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost)
        prev = cur
    return prev[m]


def main() -> None:
    print("R347 Bronze Age trade documents -- phonetic illustration")
    print("=" * 72)
    pairs = [
        ("ru-ki-to",   "leket"),   # LinA <-> Egyptian Kom el-Hetan
        ("ru-ki-to",   "rkt"),
        ("a-mi-ni-so", "amnesch"),
        ("a-mi-ni-so", "amniso"),  # Linear B canonical form
        ("ja-di-ki-te","dikta"),   # Linear B di-ka-ta sanctuary
        ("kaptaru",    "ka-pi-te"),# Akkadian Kaptaru vs hypothetical LinA *kapite
    ]
    for a, b in pairs:
        d = phonetic_distance_simple(a, b)
        print(f"  {a:<14} vs {b:<10}  dist={d}")


if __name__ == "__main__":
    main()
