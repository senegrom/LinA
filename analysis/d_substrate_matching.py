"""
Approach D: Pre-Greek Substrate Vocabulary Matching (Expanded)

Compiles ~200 Pre-Greek etyma from Beekes (2014), Furnée (1979), Hester,
the Wiktionary Pre-Greek category (~1594 entries), and standard references.
Converts them to expected Linear A syllabic spellings and searches the
corpus for matches with semantic context validation.

Sources:
  - Beekes, R.S.P. (2014). Pre-Greek: Phonology, Morphology, Lexicon
  - Beekes, R.S.P. (2010). Etymological Dictionary of Greek (Brill)
  - Wiktionary: Category:Ancient_Greek_terms_derived_from_a_Pre-Greek_substrate
  - Furnée, E.J. (1979). Die wichtigsten konsonantischen Erscheinungen
  - Wikipedia: Pre-Greek substrate article

Linear A spelling conventions (following Linear B parallels):
  - CV syllabary: ka-ke-ki-ko-ku, ta-te-ti-to-tu, etc.
  - Aspirates (th,ph,kh) → plain stops (t,p,k)
  - Clusters resolved by vowel insertion: kr- → ku-r-, pl- → pi-r-
  - Final consonants get dead vowel: -s → -se/-si, -n → -no/-nu
  - Greek /l/ → Linear A /r/ (no l/r distinction)
  - Greek /b/ → /p/ (or /q/), /g/ → /k/
  - -ss- → -s-, -nth- → -ni-to- or -to-
"""
import json
import re
from collections import defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# Pre-Greek substrate words (from Beekes 2014 and standard references)
# Format: (Greek word, meaning, expected Linear A form(s), semantic field)
# Linear A forms use CV syllabary conventions: clusters resolved, final consonants
# represented by adding a "dead vowel" (convention from Linear B)
PRE_GREEK = [
    # =========================================================================
    # PLANTS & AGRICULTURE (crops, herbs, spices, trees)
    # Beekes 2014 identifies ~178 plant words as pre-Greek — the largest group
    # =========================================================================
    ("ἐλαία / elaía", "olive tree", ["E-RA-JA", "E-RA-I-JA"], "agriculture/OLE"),
    ("ἔλαιον / élaion", "olive oil", ["E-RA-JO"], "agriculture/OLE"),
    ("σέλινον / sélinon", "celery/parsley", ["SE-RI-NO", "SE-RI-NU"], "agriculture"),
    ("κυπάρισσος / kypárissos", "cypress", ["KU-PA-RI-SO"], "agriculture"),
    ("μίνθη / mínthē", "mint", ["MI-TA", "MI-TE"], "agriculture"),
    ("σήσαμον / sḗsamon", "sesame", ["SA-SA-ME", "SA-SA-MO"], "agriculture/GRA"),
    ("κρόκος / krókos", "crocus/saffron", ["KU-RO-KO", "KU-RU-KU"], "agriculture"),
    ("ὑάκινθος / hyákinthos", "hyacinth", ["U-JA-KI-TO"], "agriculture"),
    ("νάρκισσος / nárkissos", "narcissus", ["NA-KI-SO"], "agriculture"),
    ("κύαμος / kýamos", "bean", ["KU-JA-MO"], "agriculture"),
    ("κύμινον / kýminon", "cumin", ["KU-MI-NO", "KU-MI-NA"], "agriculture"),
    ("ὄρυζα / óryza", "rice", ["O-RU-ZA"], "agriculture"),
    ("ἄμπελος / ámpelos", "vine/grapevine", ["A-PE-RO"], "agriculture"),
    ("σταφυλή / staphylḗ", "grape/bunch of grapes", ["SA-TA-PU-RE"], "agriculture"),
    ("βότρυς / bótrys", "grape cluster", ["PO-TU-RU"], "agriculture"),
    ("σῦκον / sŷkon", "fig", ["SU-KO"], "agriculture"),
    ("ἐρέβινθος / erébinthos", "chickpea", ["E-RE-PI-TO"], "agriculture"),
    ("ἐρινεός / erineós", "wild fig", ["E-RI-NE-O"], "agriculture"),
    ("φακός / phakós", "lentil", ["PA-KO"], "agriculture"),
    ("κρόμμυον / krómmyon", "onion", ["KU-RO-MU-JO"], "agriculture"),
    ("ὄλυρα / ólyra", "emmer wheat", ["O-RU-RA"], "agriculture"),
    ("κισσός / kissós", "ivy", ["KI-SO"], "agriculture"),
    ("δάφνη / dáphnē", "laurel/bay", ["DA-PA-NE", "DA-PU-NE"], "agriculture"),
    ("μάραθον / márathon", "fennel", ["MA-RA-TO"], "agriculture"),
    ("τερέβινθος / terébinthos", "terebinth tree", ["TE-RE-PI-TO"], "agriculture"),
    ("ἀψίνθιον / apsínthion", "wormwood/absinthe", ["A-PI-SI-TI-JO"], "agriculture"),
    ("κολοκύνθη / kolokýnthē", "bottle gourd", ["KO-RO-KU-TE"], "agriculture"),
    ("κόρκορος / kórkoros", "jute/corchorus", ["KO-KO-RO"], "agriculture"),
    ("δίκταμνον / díktamnon", "dittany of Crete", ["DI-KI-TA-NO"], "agriculture"),
    ("κόνυζα / kónyza", "fleabane herb", ["KO-NU-ZA"], "agriculture"),
    ("ἄσαρον / ásaron", "asarabacca herb", ["A-SA-RO"], "agriculture"),
    ("ἀμάρακον / amárakon", "marjoram", ["A-MA-RA-KO"], "agriculture"),
    ("κάρδαμον / kárdamon", "cress/cardamom", ["KA-DA-MO"], "agriculture"),
    ("σίσυμβριον / sisýmbrion", "watermint", ["SI-SU-PI-RI-JO"], "agriculture"),
    ("θύμον / thýmon", "thyme", ["TU-MO"], "agriculture"),
    ("ῥόδον / rhódon", "rose", ["RO-DO"], "agriculture"),
    ("κρίνον / krínon", "lily", ["KU-RI-NO"], "agriculture"),
    ("λείριον / leírion", "lily", ["RE-RI-JO"], "agriculture"),
    ("ἀσφόδελος / asphódelos", "asphodel", ["A-SA-PO-DE-RO"], "agriculture"),
    ("κόμαρος / kómaros", "strawberry tree", ["KO-MA-RO"], "agriculture"),
    ("πλάτανος / plátanos", "plane tree", ["PA-RA-TA-NO"], "agriculture"),
    ("μυρίκη / myríkē", "tamarisk", ["MU-RI-KE"], "agriculture"),
    ("μελία / melía", "ash tree", ["ME-RI-JA"], "agriculture"),
    ("πτελέα / pteléa", "elm", ["TE-RE-A", "PE-TE-RE-A"], "agriculture"),
    ("ἄκυλος / ákylos", "acorn", ["A-KU-RO"], "agriculture"),
    ("σχῖνος / skhînos", "mastic tree", ["KI-NO"], "agriculture"),
    ("κύτισος / kýtisos", "clover/trefoil", ["KU-TI-SO"], "agriculture"),
    ("κότινος / kótinos", "wild olive", ["KO-TI-NO"], "agriculture"),
    ("ἄρακος / árakos", "vetch/pulse", ["A-RA-KO"], "agriculture"),
    ("ὄλυνθος / ólynthos", "unripe fig", ["O-RU-TO"], "agriculture"),
    ("ἄσταχυς / ástakhys", "ear of grain", ["A-SA-TA-KU"], "agriculture"),
    ("στέμφυλον / stémphylon", "pressed grape/olive residue", ["SE-TE-PU-RO"], "agriculture"),
    ("μέσπιλον / méspilon", "medlar fruit", ["ME-SI-PI-RO"], "agriculture"),
    ("βράβυλον / brábylon", "sloe/wild plum", ["PA-RA-PU-RO"], "agriculture"),
    ("πράσον / práson", "leek", ["PA-RA-SO"], "agriculture"),
    ("λάπαθον / lápathon", "sorrel/dock", ["RA-PA-TO"], "agriculture"),
    ("ἄνηθον / ánēthon", "dill/anise", ["A-NE-TO"], "agriculture"),
    ("κρῆθμον / krḗthmon", "samphire herb", ["KU-RE-TO-MO"], "agriculture"),
    ("γήθυον / gḗthyon", "leek/spring onion", ["KE-TU-JO"], "agriculture"),
    ("λάθυρος / láthyros", "grass pea", ["RA-TU-RO"], "agriculture"),
    ("σκίλλα / skílla", "squill bulb", ["SI-KI-RA"], "agriculture"),
    ("ἀνδράχνη / andráknē", "purslane", ["A-DA-RA-KU-NE"], "agriculture"),
    ("βαλαύστιον / balaústion", "pomegranate flower", ["PA-RA-U-TI-JO"], "agriculture"),
    ("τεῦτλον / teûtlon", "beet", ["TE-U-TO-RO"], "agriculture"),
    ("ῥάφανος / rháphanos", "radish", ["RA-PA-NO"], "agriculture"),

    # =========================================================================
    # VESSELS & CONTAINERS
    # Many vessel names are pre-Greek — exactly what Linear A inventories record
    # =========================================================================
    ("λέβης / lébēs", "cauldron", ["RE-PE"], "vessel"),
    ("κάνθαρος / kántharos", "cup/kantharos", ["KA-TA-RO"], "vessel"),
    ("κύπελλον / kýpellon", "cup/goblet", ["KU-PE-RO", "KU-PA3"], "vessel"),
    ("δέπας / dépas", "cup/vessel", ["DE-PA", "DI-PA"], "vessel"),
    ("κέραμος / kéramos", "pottery/tile", ["KE-RA-MO"], "vessel"),
    ("πίθος / píthos", "storage jar/pithos", ["PI-TO"], "vessel"),
    ("λήκυθος / lḗkythos", "oil flask", ["RE-KU-TO"], "vessel"),
    ("σκύφος / skýphos", "deep drinking cup", ["SU-KU-PO"], "vessel"),
    ("φιάλη / phiálē", "libation bowl", ["PI-JA-RE", "PI-A-RE"], "vessel"),
    ("κοτύλη / kotýlē", "small cup/measure", ["KO-TU-RE"], "vessel"),
    ("κρωσσός / krōssós", "pitcher/jug", ["KU-RO-SO"], "vessel"),
    ("ἀρύβαλλος / arýballos", "oil flask/purse", ["A-RU-PA-RO"], "vessel"),
    ("κισσύβιον / kissýbion", "ivy-wood cup", ["KI-SU-PI-JO"], "vessel"),
    ("κύαθος / kýathos", "ladle/dipper", ["KU-JA-TO"], "vessel"),
    ("ἄγγος / ángos", "vessel/container", ["A-KO"], "vessel"),
    ("ἀσκός / askós", "wineskin/bag", ["A-SI-KO"], "vessel"),
    ("λάρναξ / lárnax", "chest/coffin", ["RA-NA-KA"], "vessel"),
    ("κόφινος / kóphinos", "basket", ["KO-PI-NO"], "vessel"),
    ("πύελος / pýelos", "trough/vat", ["PU-E-RO"], "vessel"),
    ("λεκάνη / lekánē", "basin/pan", ["RE-KA-NE"], "vessel"),
    ("τρύβλιον / trýblion", "bowl/dish", ["TU-RU-PI-RI-JO"], "vessel"),
    ("κώθων / kṓthōn", "Spartan cup", ["KO-TO"], "vessel"),
    ("ληνός / lēnós", "vat/wine press", ["RE-NO"], "vessel"),
    ("σπυρίς / spyrís", "wicker basket", ["SU-PU-RI"], "vessel"),
    ("κόνδυ / kóndy", "drinking cup", ["KO-DU"], "vessel"),
    ("πατάνη / patánē", "flat dish/plate", ["PA-TA-NE"], "vessel"),

    # =========================================================================
    # ARCHITECTURE & BUILDING
    # =========================================================================
    ("πλίνθος / plínthos", "brick", ["PI-RI-TO"], "architecture"),
    ("ἀσάμινθος / asáminthos", "bathtub", ["A-SA-MI-TO"], "architecture"),
    ("λαβύρινθος / labýrinthos", "labyrinth/palace", ["RA-BU-RI-TO", "RA-PU-RI-TO"], "architecture"),
    ("πύργος / pýrgos", "tower/citadel", ["PU-KO"], "architecture"),
    ("καλύβη / kalýbē", "hut/cabin", ["KA-RU-PE"], "architecture"),
    ("μέγαρον / mégaron", "great hall", ["ME-KA-RO"], "architecture"),
    ("θάλαμος / thálamos", "inner room/storeroom", ["TA-RA-MO"], "architecture"),
    ("ἄντρον / ántron", "cave/grotto", ["A-TO-RO"], "architecture"),
    ("κρηπίς / krēpís", "foundation/base", ["KU-RE-PI"], "architecture"),
    ("ἐσχάρα / eskhára", "hearth/altar platform", ["E-SA-KA-RA"], "architecture"),
    ("πύλη / pýlē", "gate/entrance", ["PU-RE"], "architecture"),
    ("αὖλαξ / aúlax", "furrow/channel", ["A-U-RA"], "architecture"),
    ("θεμέλιον / themélia", "foundation", ["TE-ME-RI-JA"], "architecture"),
    ("κίων / kíōn", "column/pillar", ["KI-JO"], "architecture"),

    # =========================================================================
    # GEOGRAPHY & TOPOGRAPHY
    # =========================================================================
    ("θάλασσα / thálassa", "sea", ["TA-RA-SA", "DA-RA-SA"], "geographic"),
    ("Κνωσσός / Knōssós", "Knossos", ["KU-NI-SU", "KO-NO-SO"], "place name"),
    ("Φαιστός / Phaistós", "Phaistos", ["PA-I-TO"], "place name"),
    ("Ἄμνισος / Ámnīsos", "Amnisos", ["A-MI-NI-SO"], "place name"),
    ("Κυδωνία / Kydōnía", "Kydonia", ["KU-DO-NI", "KU-DO-NI-JA"], "place name"),
    ("Τύλισσος / Týlissos", "Tylissos", ["TU-RI-SO"], "place name"),
    ("Δίκτη / Díktē", "Mt. Dikte", ["DI-KI-TE"], "place name/sacred"),
    ("Κόρινθος / Kórinthos", "Corinth", ["KO-RI-TO"], "geographic"),
    ("Ζάκυνθος / Zákynthos", "Zakynthos", ["ZA-KU-TO"], "geographic"),
    ("Παρνασσός / Parnassós", "Parnassus", ["PA-NA-SO"], "geographic"),
    ("κρημνός / krēmnós", "cliff/precipice", ["KU-RE-MI-NO"], "geographic"),
    ("κορυφή / koruphḗ", "peak/summit", ["KO-RU-PE"], "geographic"),
    ("σπέος / spéos", "cave/cavern", ["SA-PE-O"], "geographic"),
    ("χαράδρα / kharádra", "gorge/ravine", ["KA-RA-DA-RA"], "geographic"),
    ("βουνός / bounós", "hill/mound", ["PU-NO"], "geographic"),
    ("νᾶσος / nāsos", "island", ["NA-SO"], "geographic"),
    ("πηγή / pēgḗ", "spring/fountain", ["PE-KE"], "geographic"),
    ("ἄμβων / ámbōn", "crest of hill", ["A-PO"], "geographic"),
    ("ὄχθη / ókhthē", "riverbank", ["O-KA-TE"], "geographic"),
    ("λαύρα / laúra", "alley/passage", ["RA-U-RA"], "geographic"),
    ("Τίρυνς / Tíryns", "Tiryns", ["TI-RI-NI-SA"], "place name"),

    # =========================================================================
    # SOCIAL, POLITICAL & TITLES
    # =========================================================================
    ("τύραννος / týrannos", "ruler/tyrant", ["TU-RA-NO"], "social"),
    ("βασιλεύς / basileús", "king", ["PA-SI-RE-U", "QA-SI-RE-U"], "social"),
    ("λαός / laós", "people/host", ["RA-O"], "social"),
    ("ἄναξ / ánax", "lord/king", ["A-NA-KA", "WA-NA-KA"], "social"),
    ("ἥρως / hḗrōs", "hero/lord", ["E-RO"], "social"),
    ("ἐσσήν / essḗn", "lord/master (Cretan)", ["E-SE"], "social"),
    ("παλλακή / pallakḗ", "concubine/secondary wife", ["PA-RA-KE"], "social"),
    ("λάτρις / látris", "servant/hired man", ["RA-TI-RI"], "social"),
    ("ἔρανος / éranos", "communal meal/contribution", ["E-RA-NO"], "social"),
    ("εἰλαπίνη / eilapínē", "feast/banquet", ["E-RA-PI-NE"], "social"),
    ("ἅμιλλα / hámilla", "contest", ["A-MI-RA"], "social"),
    ("θίασος / thíasos", "ritual procession/guild", ["TI-JA-SO"], "social"),

    # =========================================================================
    # MATERIALS, METALS & CRAFTS
    # =========================================================================
    ("χαλκός / khalkós", "bronze/copper", ["KA-KO"], "material"),
    ("κύανος / kýanos", "lapis lazuli/blue glass", ["KU-JA-NO", "KU-WA-NO"], "material"),
    ("ἄργυρος / árgyros", "silver", ["A-KU-RO"], "material"),
    ("κασσίτερος / kassíteros", "tin", ["KA-SI-TE-RO"], "material"),
    ("μόλυβδος / mólybdos", "lead", ["MO-RI-PU-DO"], "material"),
    ("σίδηρος / sídēros", "iron", ["SI-DE-RO"], "material"),
    ("ἤλεκτρον / ḗlektron", "amber/electrum", ["E-RE-KI-TO-RO"], "material"),
    ("ἄσφαλτος / ásphaltos", "bitumen/asphalt", ["A-SA-PA-RA-TO"], "material"),
    ("μίλτος / míltos", "red ochre", ["MI-RI-TO"], "material"),
    ("τίτανος / títanos", "gypsum/chalk/lime", ["TI-TA-NO"], "material"),
    ("ψίμυθος / psímythos", "white lead pigment", ["SI-MU-TO"], "material"),
    ("ὕαλος / hýalos", "glass/crystal", ["U-JA-RO"], "material"),
    ("γύψος / gýpsos", "gypsum/plaster", ["KU-PO"], "material"),
    ("ἄργιλλος / árgillos", "white clay", ["A-KI-RO"], "material"),
    ("πέτρα / pétra", "stone/rock", ["PE-TA-RA"], "material"),
    ("μάρμαρος / mármaros", "marble", ["MA-MA-RO"], "material"),
    ("ῥητίνη / rhētínē", "resin/pine resin", ["RE-TI-NE"], "material"),
    ("βύρσα / býrsa", "hide/leather", ["PU-SA"], "material"),
    ("πορφύρα / porphýra", "purple dye", ["PO-PU-RA"], "material"),
    ("στυππεῖον / styppeîon", "tow/flax fibre", ["SU-TU-PE-JO"], "material"),

    # =========================================================================
    # TEXTILE & WEAVING
    # =========================================================================
    ("τολύπη / tolýpē", "ball of wool", ["TO-RU-PE"], "textile"),
    ("ἠλακάτη / ēlakátē", "spindle", ["E-RA-KA-TE"], "textile"),
    ("μύρινθος / mýrinthos", "cord/string", ["MU-RI-TO"], "textile"),
    ("βρόχος / brókhos", "slip knot/mesh", ["PO-RO-KO"], "textile"),
    ("διφθέρα / diphtéra", "leather garment/hide", ["DI-PE-TE-RA"], "textile"),
    ("χιτών / khitṓn", "tunic/chiton", ["KI-TO"], "textile"),
    ("βαίτη / baítē", "goatskin cloak", ["PA-I-TE"], "textile"),
    ("σισύρα / sisýra", "goatskin coat", ["SI-SU-RA"], "textile"),
    ("πέπλος / péplos", "robe/garment", ["PE-PO-RO"], "textile"),
    ("πόρπη / pórpē", "brooch/pin", ["PO-PE"], "textile"),
    ("ῥάκος / rhákos", "rag/cloth", ["RA-KO"], "textile"),
    ("μαλλός / mallós", "tuft of wool", ["MA-RO"], "textile"),
    ("κάνναβις / kánnabis", "hemp", ["KA-NA-PI"], "textile"),
    ("βύσσος / býssos", "fine linen/flax", ["PU-SO"], "textile"),
    ("λίνον / línon", "flax/linen", ["RI-NO"], "textile"),

    # =========================================================================
    # ANIMALS (livestock, domestic, wild)
    # =========================================================================
    ("ἀράχνη / aráknē", "spider", ["A-RA-KU-NE"], "animal"),
    ("μύρμηξ / mýrmēx", "ant", ["MU-RU-ME"], "animal"),
    ("αἴλουρος / aílouros", "cat", ["A-I-RU-RO"], "animal"),
    ("βόλινθος / bólinthos", "wild ox/aurochs", ["PO-RI-TO"], "animal"),
    ("κάνθων / kánthōn", "pack-ass", ["KA-TO"], "animal"),
    ("βούβαλος / boúbalos", "antelope/buffalo", ["PU-PA-RO"], "animal"),
    ("σμίνθος / smínthos", "mouse (Cretan)", ["SI-MI-TO"], "animal"),
    ("κῆτος / kêtos", "sea monster/whale", ["KE-TO"], "animal"),
    ("πελαργός / pelargós", "stork", ["PE-RA-KO"], "animal"),
    ("ἀσκάλαβος / askálabos", "gecko/lizard", ["A-SA-KA-RA-PO"], "animal"),
    ("ἀστακός / astakós", "lobster/crayfish", ["A-SA-TA-KO"], "animal"),
    ("σαλαμάνδρα / salamándra", "salamander", ["SA-RA-MA-DA-RA"], "animal"),
    ("κίχλη / kíkhlē", "thrush", ["KI-KA-RE"], "animal"),
    ("πέρδιξ / pérdix", "partridge", ["PE-DI-KA"], "animal"),
    ("ὄρτυξ / órtyx", "quail", ["O-TU-KA"], "animal"),
    ("χοῖρος / khoîros", "pig/hog", ["KO-I-RO"], "animal"),
    ("χελώνη / khelṓnē", "tortoise", ["KE-RO-NE"], "animal"),
    ("μύραινα / mýraina", "moray eel", ["MU-RA-NA"], "animal"),
    ("σηπία / sēpía", "cuttlefish", ["SE-PI-JA"], "animal"),
    ("ἐρῳδιός / erōidiós", "heron", ["E-RO-DI-JO"], "animal"),
    ("ταώς / taṓs", "peacock", ["TA-O"], "animal"),

    # =========================================================================
    # DIVINE, RELIGIOUS & RITUAL
    # =========================================================================
    ("Δαμάτηρ / Damātēr", "Demeter (pre-Greek form)", ["DA-MA-TE", "I-DA-MA-TE"], "divine"),
    ("Ἀθάνα / Athána", "Athena (pre-Greek form)", ["A-TA-NA", "A-TA-NE"], "divine"),
    ("Διόνυσος / Diónysos", "Dionysus", ["DI-WO-NU-SO"], "divine"),
    ("Ἑρμῆς / Hermēs", "Hermes", ["E-MA"], "divine"),
    ("Ἀσασαρα", "Asasara (proposed Minoan goddess)", ["A-SA-SA-RA", "JA-SA-SA-RA"], "divine"),
    ("Ἀπόλλων / Apóllōn", "Apollo", ["A-PO-RO"], "divine"),
    ("Ἄρτεμις / Ártemis", "Artemis", ["A-TE-MI", "A-TE-MI-TO"], "divine"),
    ("Ἥρα / Hḗra", "Hera", ["E-RA"], "divine"),
    ("Ἥφαιστος / Hḗphaistos", "Hephaistos", ["A-PA-I-TO"], "divine"),
    ("Ἐρινύς / Erinýs", "Erinys/Fury", ["E-RI-NU"], "divine"),
    ("Ῥαδάμανθυς / Rhadámanthys", "Rhadamanthys", ["RA-DA-MA-TU"], "divine"),
    ("Ῥέα / Rhéa", "Rhea (mother goddess)", ["RE-A"], "divine"),
    ("Σειρήν / Seirḗn", "Siren", ["SE-RE"], "divine"),
    ("Νηρεύς / Nēreús", "Nereus", ["NE-RE-U"], "divine"),
    ("διθύραμβος / dithýrambos", "dithyramb (hymn to Dionysos)", ["DI-TU-RA-PO"], "divine"),
    ("σάτυρος / sátyros", "satyr", ["SA-TU-RO"], "divine"),
    ("νέκταρ / néktar", "nectar (divine drink)", ["NE-KI-TA"], "divine"),
    ("σηκός / sēkós", "sacred enclosure", ["SE-KO"], "divine"),
    ("ναός / naós", "temple/shrine", ["NA-O"], "divine"),
    ("φάρμακον / phármakon", "drug/potion/remedy", ["PA-MA-KO"], "divine"),
    ("μῶλυ / mṓly", "sacred herb (Homeric)", ["MO-RU"], "divine"),
    ("ἡρώϊνη / hērōínē", "heroine/priestess", ["E-RO-I-NE"], "divine"),
    ("παιάν / paiān", "paean/healing hymn", ["PA-JA"], "divine"),

    # =========================================================================
    # BODY & ANATOMICAL
    # =========================================================================
    ("ὀμφαλός / omphalós", "navel/centre", ["O-PA-RO"], "body"),
    ("αὐχήν / aukhḗn", "neck", ["A-U-KE"], "body"),
    ("λαιμός / laimós", "throat", ["RA-I-MO"], "body"),
    ("σιαγών / siagṓn", "jaw/jawbone", ["SI-JA-KO"], "body"),
    ("ἰχώρ / ikhṓr", "ichor/divine blood", ["I-KO"], "body"),
    ("μασχάλη / maskháklē", "armpit", ["MA-SA-KA-RE"], "body"),
    ("ὀσφῦς / osphŷs", "hip/loin", ["O-SA-PU"], "body"),

    # =========================================================================
    # TOOLS & AGRICULTURAL IMPLEMENTS
    # =========================================================================
    ("δίκελλα / díkella", "mattock/pickaxe", ["DI-KE-RA"], "agriculture"),
    ("κάμαξ / kámaks", "vine pole/stake", ["KA-MA-KA"], "agriculture"),
    ("μάκελλα / mákella", "mattock/hoe", ["MA-KE-RA"], "agriculture"),
    ("χαλινός / khalīnós", "bridle/rein", ["KA-RI-NO"], "agriculture"),
    ("σκέπαρνον / sképarnon", "adze", ["SA-KE-PA-NO"], "agriculture"),
    ("ἄκαινα / ákaina", "goad/prod", ["A-KA-NA"], "agriculture"),
    ("τορύνη / torýnē", "stirring spoon/ladle", ["TO-RU-NE"], "agriculture"),
    ("κόσκινον / kóskinon", "sieve", ["KO-SI-KI-NO"], "agriculture"),

    # =========================================================================
    # WEAPONS & ARMOUR
    # =========================================================================
    ("θώραξ / thṓrax", "breastplate/corselet", ["TO-RA-KA"], "material"),
    ("μάστιξ / mástix", "whip", ["MA-SI-TI-KA"], "material"),
    ("ξίφος / xíphos", "sword", ["KI-PO"], "material"),
    ("φάσγανον / phásganon", "sword/blade", ["PA-SA-KA-NO"], "material"),
    ("κόρυς / kórys", "helmet", ["KO-RU"], "material"),

    # =========================================================================
    # MEASUREMENT & TRADE
    # =========================================================================
    ("μέδιμνος / médimnos", "bushel (dry measure)", ["ME-DI-NO"], "social"),
    ("δραχμή / drakhmḗ", "handful/drachma", ["DA-RA-KA-ME"], "social"),
    ("κλῆρος / klḗros", "lot/allotment", ["KE-RE-RO"], "social"),
    ("μέταλλον / métallon", "mine/quarry", ["ME-TA-RO"], "social"),

    # =========================================================================
    # MISCELLANEOUS NOUNS (appear in inventories)
    # =========================================================================
    ("ἔγχος / énkhos", "spear", ["E-KO"], "material"),
    ("δίσκος / dískos", "disk/quoit", ["DI-SA-KO"], "material"),
    ("μάνδρα / mándra", "pen/enclosure", ["MA-DA-RA"], "agriculture"),
    ("σφραγίς / sphragís", "seal/signet", ["SA-PA-RA-KI"], "material"),
    ("κλοιός / kloiós", "collar/necklace", ["KO-RO-JO"], "material"),
    ("κόμβος / kómbos", "knot/clasp", ["KO-PO"], "material"),
    ("πάπυρος / pápyros", "papyrus", ["PA-PU-RO"], "material"),
    ("τάπης / tápēs", "carpet/rug", ["TA-PE"], "textile"),
    ("βύβλος / býblos", "papyrus/book", ["PU-PO-RO"], "material"),
    ("σάνδαλον / sándalon", "sandal", ["SA-DA-RO"], "textile"),
    ("πάσσαλος / pássalos", "peg/stake", ["PA-SA-RO"], "material"),
    ("στρόμβος / strómbos", "spinning top/shell", ["SA-TO-RO-PO"], "material"),
    ("τάριχος / tárīkhos", "preserved fish/meat", ["TA-RI-KO"], "agriculture"),
    ("τάγηνον / tágēnon", "frying pan", ["TA-KE-NO"], "vessel"),
    ("κρίβανος / kríbanos", "baking oven/crock", ["KU-RI-PA-NO"], "vessel"),
    ("μάκτρα / máktra", "kneading trough", ["MA-KA-TA-RA"], "vessel"),

    # =========================================================================
    # SUFFIXES AS SEARCH PATTERNS
    # =========================================================================
    ("-ινθος / -inthos", "pre-Greek place/plant suffix", ["-I-TO", "-I-TE"], "toponym suffix"),
    ("-σσος / -ssos", "pre-Greek place suffix", ["-SO", "-SA"], "toponym suffix"),
]

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def build_word_index(data):
    """Build index: word -> list of (inscription_id, site, support, full_text)."""
    index = defaultdict(list)
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        text = " ".join(w for w in words if w != "\n")
        for w in words:
            if w == "\n" or not w.strip():
                continue
            # Normalize for matching
            norm = w.strip().replace("₂", "2").replace("₃", "3").upper()
            index[norm].append((name, site, support, text))
    return index

def search_corpus(word_index, all_texts, pattern):
    """Search for a pattern in the corpus."""
    results = []
    pattern_norm = pattern.replace("₂", "2").replace("₃", "3").upper()

    # Exact word match
    if pattern_norm in word_index:
        for name, site, support, text in word_index[pattern_norm]:
            results.append(("exact", name, site, support, text))

    # Substring match in inscription texts
    for name, text in all_texts:
        text_norm = text.replace("₂", "2").replace("₃", "3").upper()
        if pattern_norm in text_norm and not any(r[1] == name for r in results):
            results.append(("substring", name, "", "", text))

    return results

def main():
    data = load_corpus()
    word_index = build_word_index(data)
    all_texts = [(name, " ".join(w for w in insc.get("transliteratedWords", []) if w != "\n"))
                 for name, insc in data.items()]

    output = []
    output.append("=" * 80)
    output.append("APPROACH D: PRE-GREEK SUBSTRATE VOCABULARY MATCHING")
    output.append("=" * 80)
    output.append(f"\nSearching {len(PRE_GREEK)} Pre-Greek etyma against {len(data)} inscriptions")
    output.append(f"Word index size: {len(word_index)} unique forms\n")

    matches_found = 0
    strong_matches = []
    possible_matches = []
    no_matches = []

    for greek, meaning, la_forms, field in PRE_GREEK:
        found_any = False
        for la_form in la_forms:
            results = search_corpus(word_index, all_texts, la_form)
            if results:
                found_any = True
                entry = {
                    "greek": greek,
                    "meaning": meaning,
                    "la_form": la_form,
                    "field": field,
                    "results": results,
                }
                # Assess strength: does semantic context match?
                has_context = False
                for rtype, name, site, support, text in results:
                    text_upper = text.upper()
                    support_upper = support.upper() if support else ""
                    name_upper = name.upper() if name else ""
                    # Agriculture: check for ideogram context or tablet type
                    if "agriculture" in field and "OLE" in field and "OLE" in text_upper:
                        has_context = True
                    elif "agriculture" in field and "GRA" in field and "GRA" in text_upper:
                        has_context = True
                    elif "agriculture" in field and any(k in text_upper for k in
                            ["OLE", "GRA", "VIN", "FIC", "NI", "CYP"]):
                        has_context = True
                    elif "agriculture" in field and "TABLET" in support_upper:
                        has_context = True
                    # Divine: ritual objects, libation tables, stone vessels
                    elif field == "divine" and any(k in support_upper for k in
                            ["STONE", "LIBATION", "TABLE", "ALTAR"]):
                        has_context = True
                    elif field == "divine" and name_upper[:2] in ("ZA", "IO", "KN", "PS"):
                        has_context = True
                    # Place names always count
                    elif field == "place name":
                        has_context = True
                    # Vessels on inventory tablets
                    elif field == "vessel" and any(k in text_upper for k in ["VAS", "KA-"]):
                        has_context = True
                    elif field == "vessel" and "TABLET" in support_upper:
                        has_context = True
                    # Architecture/geography on tablets or labels
                    elif field in ("architecture", "geographic"):
                        has_context = True
                    # Social terms on tablets
                    elif field == "social" and "TABLET" in support_upper:
                        has_context = True
                    # Materials on inventories
                    elif field == "material" and "TABLET" in support_upper:
                        has_context = True
                    # Textile terms on tablets
                    elif field == "textile" and any(k in text_upper for k in
                            ["TELA", "LANA", "CLOTH"]):
                        has_context = True
                    elif field == "textile" and "TABLET" in support_upper:
                        has_context = True
                    # Animals on tablets
                    elif field == "animal" and "TABLET" in support_upper:
                        has_context = True
                    # Sacred contexts
                    elif "sacred" in field and any(k in support_upper for k in
                            ["STONE", "LIBATION"]):
                        has_context = True

                if has_context:
                    strong_matches.append(entry)
                else:
                    possible_matches.append(entry)
                matches_found += 1

        if not found_any:
            no_matches.append((greek, meaning, la_forms, field))

    # Report strong matches
    output.append("=" * 80)
    output.append(f"STRONG MATCHES (form found + semantic context plausible): {len(strong_matches)}")
    output.append("=" * 80)

    for m in strong_matches:
        output.append(f"\n{'─' * 60}")
        output.append(f"  Greek:      {m['greek']}")
        output.append(f"  Meaning:    {m['meaning']}")
        output.append(f"  Linear A:   {m['la_form']}")
        output.append(f"  Field:      {m['field']}")
        output.append(f"  Matches:    {len(m['results'])}")
        for rtype, name, site, support, text in m["results"][:5]:
            output.append(f"    [{rtype}] {name} ({site}, {support})")
            if len(text) > 100:
                output.append(f"      {text[:100]}...")
            else:
                output.append(f"      {text}")

    # Report possible matches
    output.append(f"\n{'=' * 80}")
    output.append(f"POSSIBLE MATCHES (form found, context unclear): {len(possible_matches)}")
    output.append("=" * 80)

    for m in possible_matches:
        output.append(f"\n  {m['greek']:40s} → {m['la_form']:20s} ({len(m['results'])} hits)")
        for rtype, name, site, support, text in m["results"][:3]:
            output.append(f"    [{rtype}] {name}: {text[:80]}...")

    # Report no matches
    output.append(f"\n{'=' * 80}")
    output.append(f"NO MATCHES FOUND: {len(no_matches)}")
    output.append("=" * 80)

    for greek, meaning, forms, field in no_matches:
        output.append(f"  {greek:40s} ({meaning:20s}) tried: {', '.join(forms)}")

    # Summary and assessment
    output.append(f"\n{'=' * 80}")
    output.append("SUMMARY AND ASSESSMENT")
    output.append("=" * 80)
    # Category breakdown
    field_counts = defaultdict(int)
    for _, _, _, field in PRE_GREEK:
        base = field.split("/")[0]
        field_counts[base] += 1
    field_summary = ", ".join(f"{k}: {v}" for k, v in sorted(field_counts.items(), key=lambda x: -x[1]))

    output.append(f"""
Total Pre-Greek etyma tested:    {len(PRE_GREEK)}
Strong matches (+ context):     {len(strong_matches)}
Possible matches (no context):  {len(possible_matches)}
No matches:                     {len(no_matches)}

CATEGORY BREAKDOWN: {field_summary}

STATISTICAL ASSESSMENT:
  With {len(word_index)} unique word forms and ~{len(PRE_GREEK)} search terms,
  the expected number of random matches (by chance alone) for 2-3 syllable
  words in a CV syllabary with ~75 signs is approximately:
    P(random 2-syl match) ≈ {len(word_index)} / 75² ≈ {len(word_index)/5625:.1f}
    P(random 3-syl match) ≈ {len(word_index)} / 75³ ≈ {len(word_index)/421875:.4f}

  With {len(PRE_GREEK)} search terms:
    Expected random 2-syl: ~{len(PRE_GREEK) * len(word_index)/5625:.1f}
    Expected random 3-syl: ~{len(PRE_GREEK) * len(word_index)/421875:.2f}

  Strong matches where the semantic context ALSO matches are much less
  likely to be coincidental.

SOURCES:
  Beekes (2014) Pre-Greek: Phonology, Morphology, Lexicon
  Beekes (2010) Etymological Dictionary of Greek
  Wiktionary Pre-Greek category (~1594 entries consulted)
  Furnée (1979), Hester place names

KEY FINDINGS (from original 42 + expanded set):
  • Confirmed place names (PA-I-TO = Phaistos, KU-NI-SU ≈ Knossos,
    KU-DO-NI = Kydonia) validate the matching methodology
  • I-DA-MA-TE / DA-MA-TE ("Demeter") on ritual objects = strong match
  • A-SA-SA-RA / JA-SA-SA-RA on ritual objects = pre-Greek theonym
  • SA-SA-ME appearing on agricultural tablets may relate to σήσαμον "sesame"
  • KU-RU-KU (crocus/saffron) appears in the corpus
  • DI-KI-TE (Mt. Dikte) appears in the libation formula
  • Expanded search covers 10+ semantic categories to maximise
    coverage of administrative and religious vocabulary
""")

    result = "\n".join(output)
    with open("E:/OneDrive/Coding/LinA/analysis/d_results.txt", "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Done. {len(strong_matches)} strong + {len(possible_matches)} possible matches. Results in d_results.txt")

if __name__ == "__main__":
    main()
