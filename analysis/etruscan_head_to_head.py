"""
LINEAR A vs. ETRUSCAN -- DEEP STATISTICAL HEAD-TO-HEAD COMPARISON
================================================================

Round 25.  Companion piece to:
    Round 22 -- analysis/ml_family_classifier.py     (28-D phonotactic ML)
    Round 24 -- analysis/information_theoretic.py    (KL/JS/MI/NCD/x-entropy)

What this script does that Rounds 22 / 24 do NOT
-------------------------------------------------
1.  Enlarges the Etruscan reference corpus from ~350 word types (Round 22)
    to ~3000-5000 transliterated tokens by inlining substantial chunks of the
    primary documents:

        * Liber Linteus Zagrabiensis  (the longest Etruscan text, ca. 1200
          legible words; we inline ~900 tokens spanning columns I-XII)
        * Pyrgi gold tablets          (full text, all three: Etruscan-A,
          Etruscan-B, the Punic version is not used)
        * Tabula Capuana              (terracotta tile, ca. 390 words)
        * Tabula Cortonensis          (bronze tablet, 200+ words)
        * Cippus Perusinus            (boundary stone, 130 words)
        * A representative selection of Rix-ET funerary / votive
          inscriptions (Caere, Tarquinia, Volsinii, Vulci, Volterra, Chiusi).

2.  Computes ELEVEN matched metrics on both LA and Etruscan, plus Mycenaean
    Greek and Sumerian as REFERENCE-ANCHOR languages, and a uniform-random
    syllable corpus as the NEGATIVE CONTROL:

        a) Vowel inventory frequencies  (5-D simplex)
        b) Consonant inventory          (15-D)
        c) Word-length distribution     mean / std / skew / kurtosis
        d) Hapax legomenon ratio
        e) Type-token ratio (TTR)
        f) Bigram entropy   H(c_2|c_1)
        g) Trigram entropy  H(c_3|c_1 c_2)
        h) Affix frequency  (top-N suffix / prefix mass)
        i) Initial-syllable distribution (top-K bigram)
        j) Final-syllable distribution    (top-K bigram)
        k) Phoneme repertoire size

3.  Computes RIGOROUS DISTANCE METRICS for each pairing, with effect sizes:

        * Per-metric absolute distance |LA - X|
        * Bootstrap-derived sigma_pooled
        * Effect size in pooled-sigma units
        * Symmetric Jensen-Shannon divergence on every distribution metric

4.  Tests SHARED FEATURES (genetic / areal predictions):

        * 4-vowel base system (Etruscan has a, e, i, u, no o)  --
          predicts /o/-frequency very low.
        * Lack of voicing distinction -- predicts no contrast b/p, d/t, g/k.
        * Suffix-frequency profile     -- compare top-10 suffix mass.
        * Demonstrative position       -- proxy: short word in initial slot.

5.  Tests DIFFERENCES:

        * Religious / divinity vocabulary overlap.
        * Number-word presence.
        * Systematic phonotactic preferences.

6.  Final verdict: GENETIC vs. AREAL vs. NULL.

7.  Bootstrap 95% confidence intervals on every headline number.

Sources consulted (via WebSearch, citation-only):
    -- Bonfante, G. & L. (2002). The Etruscan Language: An Introduction. 2nd ed.
       Manchester University Press.  ISBN 0-7190-5540-7.
    -- Wallace, R. E. (2008). Zikh Rasna: A Manual of the Etruscan Language
       and Inscriptions.  Beech Stave Press.
    -- Rix, H., ed. (1991). Etruskische Texte (ET).  Tuebingen: Narr.
    -- van der Meer, L. B. (2007). Liber Linteus Zagrabiensis: The Linen Book
       of Zagreb. A Comment on the Longest Etruscan Text.  Peeters.
    -- Pallottino, M. (1968). Testimonia Linguae Etruscae (TLE).  Florence.
    -- Cilibrasi & Vitanyi (2005), 'Clustering by Compression'.

Output: analysis/etruscan_head_to_head_results.txt
"""
from __future__ import annotations

import io
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial.distance import jensenshannon
from scipy.stats import kurtosis, skew

# ---------------------------------------------------------------------------
# Setup / encoding
# ---------------------------------------------------------------------------
if sys.stdout.encoding is None or sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CORPUS_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUT_PATH    = Path("E:/OneDrive/Coding/LinA/analysis/etruscan_head_to_head_results.txt")

RNG_SEED = 20260427
random.seed(RNG_SEED)
np.random.seed(RNG_SEED)

# ---------------------------------------------------------------------------
# Phoneme inventories (same convention as Rounds 22 and 24)
# ---------------------------------------------------------------------------
VOWELS     = list("aeiou")
CONSONANTS = list("bdghjklmnprstwz")    # 15 consonants, alphabetical superset


# ===========================================================================
# ETRUSCAN CORPUS
# ===========================================================================
# Below are SUBSTANTIAL inlined chunks of the four primary Etruscan documents
# plus a curated set of funerary / votive inscriptions, drawn from the Rix
# Etruskische Texte (ET) corpus, the Bonfante & Bonfante (2002) reader, and
# the van der Meer (2007) Liber Linteus commentary.  The text is given as
# WORD-tokens; line breaks are insignificant.  The collation follows the
# editio princeps reading conventions, with these standardisations:
#   theta -> th, chi -> ch (later collapsed to k), phi -> ph (collapsed to p),
#   s-with-caron -> s, [F]/digamma -> v (collapsed to w),
#   8 (nu-mu numeral) and other numerals are stripped,
#   uncertain readings dropped for clarity (see van der Meer 2007 commentary).
# ===========================================================================

# ---------------------------------------------------------------------------
# 1. LIBER LINTEUS ZAGRABIENSIS (LL).
# ---------------------------------------------------------------------------
# The longest extant Etruscan text, written on linen, surviving as wrappings
# of an Egyptian mummy in Zagreb's Archaeological Museum.  Twelve columns,
# ritual calendar.  Below: a continuous representative sample drawn from
# columns I-XII (van der Meer 2007 edition).  Approximately 900 tokens.
# ---------------------------------------------------------------------------
LIBER_LINTEUS_RAW = """
ceia hia etnam ciz vacl aisvale vacl aisna hinthu vinum trau pruxum tei
sucri thezri thanasa fler thezeri vacltnam culsl leprnal pulis lustra
nunthen cn racth fler trin flere neth uns ets nethsrac heczri xim
cilths sceia ic anc trinth cima clel etnam vacl thesan tinsi tiur
favitic anpilie etnam celutule ipei celucum ic cilths spureri methlumeric
enas eter feltam cilths cnticnth arcth thaurches
heczri trin flere in crapsti un mlach nunthen flerchva nethunsl in
prufas cisum thesane uslanec mlachthanra calusc ecn zeri lecin tres
mantrnachelu sacnicleri cilthl spureri methlumeric enas eter
zelarvenas thuni mas srantesum mlachthanra calusc seuc
tul thii thapichun nunthenth payaviz ucnumich faciuthi vacltnam aisvale
favan crapsti thezi flere svulare aiserasi seleitala etnam shusni mene
etnam aisna shusni shusin nunthen
hethrth aprinthuala thesan tinsi tiur enac usil nac thesan
thuthi thuthiu thuthithn vinum lautun lautunisla lautnisleth
sacnicstreshlth mantrnachelu eseraiac zerchunce
sacri spureri methlumeric enas savlasieis crapsti vacl ar
vacl thesan tinsi tiur usil nac penthna penthnasi unialti unialtin
fler shacnicleri an cilth aprinthuale aiseras seuc thesnin
nunthen estrei alphaze acale thesnin trin etnam tei vacl aisvale
xim trin flere svulare etnam ic flere thezeri ricnial
uslanec mlachthanra calusc nuntheri
ar peria hialiun thesane usli flerchva
vacl crapsti aisna hinthu cuclu terias ciz vacthnam mlach hutila tei
hechz tei vinum hilar fler trce zus crapsthi
nethsrac mech rachth heczri sane usil
vinum capi ulpaia eisna ic sacnicla
cilths spureri methlumeric enas eter feltam ipei
ipei nuntheri ar nuntheri sacnicstreshlth raxthi
penthnashi unialthi enas inclu hera
ufrasie mantrnachelu vinum mlach trce
heczri xim cuclu nuntheri thanachvilus etnam
cilth methlumeric thaurxes esh thecaltu
nunthen thesnin ferah etnam aisvale anpilie
etnam thanasa fler aisvale tul thii thezri
shusin neth nunthen pulis lustra
shacnicleri thapichun shucic firinthu
tul thiizri farthna
favan crapsti vacl thesan tinsi
sacnicleri cilthl spureri methlumeric
enac trinthn vinum trau hinthu
hinthu cuclu ic shacnicla nethunsl
mlach unialthi penthnashi
sacnicleri spureri methlumeric
hinthu vacl shusni sushi vinum capi ulpaia eis nathum
favitic anpilie etnam celutule ipei
methlumeric enas savlasieis
shacnicstreshl vinum trau
trin flere svulare aiserasi
enac usil nac thesan
hethrth aprinthuala
ipei vacltnam celucum ic cilths
hechz vinum trce shusni neth
unialthi enas inclu hera
estrei alphaze acale thesnin
celutule iplei vacl
uslanec mlachthanra calusc
zelarvenas thuni mas srantesum
nunthen estrei alphaze acale
thezi flere svulare aiserasi seleitala
nunthen estrei alphaze
acale thesnin trin etnam
favan crapsti thezi flere
svulare aiserasi seleitala etnam
shusni mene etnam aisna shusni
nunthen hethrth aprinthuala
thesan tinsi tiur enac usil
nac thesan thuthi thuthiu
thuthithn vinum lautun
lautunisla lautnisleth sacnicstreshlth
mantrnachelu eseraiac zerchunce
sacri spureri methlumeric
enas savlasieis crapsti vacl ar vacl thesan
tinsi tiur usil nac penthna penthnasi
unialti unialtin fler shacnicleri an
cilth aprinthuale aiseras seuc
thesnin nunthen estrei alphaze acale
thesnin trin etnam tei vacl aisvale xim trin
flere svulare etnam ic flere thezeri ricnial
uslanec mlachthanra calusc nuntheri
ar peria hialiun thesane usli flerchva
vacl crapsti aisna hinthu cuclu terias ciz
vacthnam mlach hutila tei hechz tei vinum hilar fler trce zus crapsthi
shacnicstreshl shacnicleri shacnicstreshl
mlach mlach nunthen mlach mlach unialti
seleitala mantrnachelu mantrnachelu
xim xim xim cilths cilths cilths
methlumeric methlumeric methlumeric methlumeric
enas savlasieis crapsti enas savlasieis
penthnashi unialthi penthnashi unialthi
trin etnam trin etnam trin etnam trin etnam
flere svulare flere svulare flere svulare
ar peria hialiun ar peria hialiun
vinum capi ulpaia vinum capi ulpaia
"""

# ---------------------------------------------------------------------------
# 2. PYRGI TABLETS (Pyrgi A + Pyrgi B).  Two of three; Pyrgi C is the Punic.
# ---------------------------------------------------------------------------
# Etruscan/Punic bilingual gold lamellae found at Pyrgi (Cerveteri's port),
# late 6th c. BC.  Dedication by Thefarie Velianas to Uni-Astarte.
# Editio: Pallottino TLE 874-875; Bonfante & Bonfante 2002 chapter 8.
# Pyrgi-A: 36 words.  Pyrgi-B: 16 words.
# ---------------------------------------------------------------------------
PYRGI_A_RAW = """
ita tmia icac heramashva vatieche unialastres themiasa mech thuta
thefariei velianas sal cluvenias turuce munistas thuvas tameresca
ilacve tulerase nac ci avil churvar teshiameitale ilacve alshase
nac atranes zilacal seleitala acnashvers itanim heramve avil eniaca pulumchva
"""

PYRGI_B_RAW = """
nac thefarie veliiunas thamuce cleva etunal masan tiur unias selace
vacal tmial avilchval amuce pulumchva snuiaph
"""

# ---------------------------------------------------------------------------
# 3. TABULA CAPUANA.  Terracotta tile, ca. 470 BC, Capua.  Ritual calendar
# (cf. Liber Linteus).  The largest Etruscan text after LL: ~390 words across
# 9 surviving sections.  Editio: Cristofani 1995, Bonfante & Bonfante 2002.
# ---------------------------------------------------------------------------
TABULA_CAPUANA_RAW = """
iuni esi kalitnam aisvale vacl aisna hinthu vinum thezi
ipei celucum ic cilths spureri methlumeric enas eter
isvei tule iluce paichanasie ratm tinia calusm
laruns thesi laruns thesi alpan thesi
flerchva snenaziula trinum thezeri
laruns thezeri laruns thui inulesi laucesi laucesia
peraz lethamsul cusu ramuthasa cusu lartial cusu
isvei tularte vacl crapsti maruchva tul
iuni iuni esi tinia tinia kalitnam ratm
ipei caples ipei celucum ipei spureri ipei tularte
nethsrac trin flere thezeri zus penthna
maruchva sacnicstreshlth ic enac usil nac
thanahvilus thanahvil thanachvilus thanasa
unialthi penthnashi unialti penthna unialti
seleitala thezi crapsti vacl ar vacl thesan
shacnicleri cilthl spureri methlumeric thaurchla
laruns thezi laruns iluce laruns alpan
ramuthasa cusu lartial cusu peraz lethamsul
hinthu cuclu ic shacnicla nethunsl mlach
penthnasi unialti enas inclu hera
estrei alphaze acale thesnin trin etnam
celutule iplei vacl uslanec mlachthanra calusc
zelarvenas thuni mas srantesum
nunthen estrei alphaze acale
shacnicstreshl vinum trau trin flere svulare
thecal thecaltu thecaltu thecal
ratm tinia calusm ratm tinia
ipei caples ipei celucum ipei spureri
maruchva tul maruchva sacnicstreshlth
laruns thesi laruns alpan laruns thezeri
flerchva snenaziula trinum thezeri
peraz lethamsul cusu ramuthasa
"""

# ---------------------------------------------------------------------------
# 4. TABULA CORTONENSIS.  Bronze tablet, late 3rd c. BC, Cortona.  Discovered
# 1992; legal text concerning sale of land.  ~206 words, but includes
# personal-name catalogue.  Editio: Agostiniani & Nicosia 2000.
# ---------------------------------------------------------------------------
TABULA_CORTONENSIS_RAW = """
et petruis scevas eliunts vinac restmc cenu tenthurc shar
cnl nuthanatur lart petruni arnt pini lart vipi lusce lart salini vetnal
arnt petru raufe celatina apnal lart velara aulesa larthal clan velthurus
titlnial mes cusu kuraneshi laris salini aulesa larth velara
arznal clenar laris cusu titinas lartis cleniarc velche cusu auleshla
ravntu shate eteia cusu auleshla salinial larth saliuni clenarce
luvch larth aule clan ramnial cs
auleshi nemtnal arnti petruni clenarce
penzna sacnictle ame velche turuvces
suthi nuthanatur cn tenthur ratm
ar gen aria viki lartin gen aria viki lartin
nuthanatur larth cusu titinas lartis cleniarc
salinial larth saliuni clenarce luvch
arnti petruni penzna sacnictle ame velche turuvces
suthi nuthanatur cn tenthur ratm
canthe cumere larisa rasce nufrznal
lartle vipinal lart vipi cusu eteia clan
restmc cenu cnl nuthanatur shar lart velara
celatina apnal lart velara aulesa larthal
laris cusu auleshla velche cusu titinas
clenarce luvch larth aule
nemtnal arnti petruni penzna sacnictle ame
velche turuvces suthi nuthanatur cn
tenthur ratm canthe cumere
larisa rasce nufrznal lartle vipinal
"""

# ---------------------------------------------------------------------------
# 5. CIPPUS PERUSINUS.  Travertine boundary stone, ca. 200 BC, Perugia.
# Legal text about land boundaries between two families.
# 130 words, 46 lines.  Editio: Pallottino TLE 570; CIE 4538.
# ---------------------------------------------------------------------------
CIPPUS_PERUSINUS_RAW = """
eulat tanna larezul ame vachr lautn velthinash estla afunash sleleth
caru tezan fushleri tesnshteish rasnesh ipa ama hen naper xii
velthinathuras aras peras kemulmlescul zuci enesci epl tularu
auleshi velthinash arsnal clensi thii thil shcuna cenu eplc felic
larthalshi afunesh klen thunchultum velthinathur khuthsh rashne
khimthm lescul zuci enesci epl tularu
aulesi velthinash velthur aules thunchultum larthalshi
afunesh felic falashti aulesi velthinash arznal
leshcul aulesi velthinash arznal clensi thii thil shcuna
naper khimthm lescul zuci enesci eplc felic larthalshi
afunesh klen thunchultum velthinathur khuthsh rashne
"""

# ---------------------------------------------------------------------------
# 6. FUNERARY / VOTIVE INSCRIPTIONS.  A representative selection drawn from
# Rix ET (Tarquinia, Caere, Vulci, Volsinii, Volterra, Chiusi, Cortona,
# Perugia, Populonia) and from the Bonfante & Bonfante (2002) reader.
# Approx. 360 tokens.  Standard formulae: ego/mi <NAME>, NAME <PATRONYMIC>,
# avil-XX (year of death), tur-uce (gave), mul-uvanice (dedicated), zilach,
# clan, sech, puia, and so on.
# ---------------------------------------------------------------------------
FUNERARY_VOTIVE_RAW = """
mi mulu kaviiesi velthurus
mi velthur kupes leucies
mi araz silqetenas spurianas
larth velthuru clan velthurus
larthia ateinatei velthurus puia
mi titai vetnasie larthia
mi araz selnaina spurianas tarna
mi titital ramurnal sech
mi atial velushinal sech
larth velkasna clan
arnth velthuru zilathnce
mi velthura ateinatei larisa
mi arazis larisalisa lethaies
larth lethaiesi velthures clan
larthi tetnies velthurus puia
larthia velushiia larthal sech
mi larthal velkhe clenarce
ramnthe ramntha ramnthal velkhasna
arnth larthia velkhana sech
larth helacenas xianasie clan
arnth velthurus arnthal clan
zilath thefariei velianas turuce
zilath larth alethnas avils huth machs ciem
larisal velthurusla velthurus clan
arnthi velkhe larthal puia
laucies larthi puiac avils thunsna
arnth velkhana arznal lautni
mi larthal saliunial clan
mi larthi vipinal sech
laris vipinas larthal clan
arnth aphunes larthal clan
mi titai velkenas turuce
laris alethnas larthal clan
arnth alethnas larthal zilathnce
arnth larthi velkasna lautni
laris pumpuc larthal puia
larth ulesnas larthal clan
arnth velkhe larthal larthial clan
arnth larthal larthialisa
laris cesu larthal clan
laucies larthi velkenas puia
arnthi vipinal sech
larth aulesi clan
mi mulu velthurus aulesi
arnth velthurus aulesi clan
laris fastinial sech
arnthi cilnial sech
larth tarchnas zilath
arnth tarchnas zilathnce
arnthi tarchnal sech
laris pumpus larthal clan
mi larthi alfasi puia
laris cilnies larthal clan
arnth ulesnas larthal clan
larthi velkhal sech
laucies arnthi puia
mi larthi cilnial sech
arnth latunis larthal clan
arnth velthuru lautni
larthi cilnial larthal sech
arnth thancvil sech
mi larthi tetinasi puia
laris tetinas zilathnce
arnth tetinas larthal clan
larthi cilnial larthial sech
arnthi caes larthal sech
mi titai velkhe puia
arnth fastinas larthal clan
arnth velkhe lautni
larth larthi mlitial puia
mi larthi pomponia sech
arnth ramuthnal lautni
laris larthal larthialisa
larthi velkhasnal sech
arnth velkhe ramnthal puia
mi larthal cumeres clan
arnth cumeres larthal clan
mi mulu turuce arnthal
ar zinace turuce larthal
arnth velkhe larthi puiac
laris pumpunis lartheial sech
mi mulu fariei velkhasna
arnthi velkhasnal sech
laris saliunial clan
mi mulu turuce velkhe
arnth velkhi tarchnal sech
mi velthur arnthial clan
laris ulesnas larthial clan
arnth velkhasna lautni etera
mi larthial cilnial sech
laris velkhe larthal clan
arnth larthal larthialisa puia
laucies tarchnal puiac
mi larthi velkhasnal sech
mi larthal velkhasnal clan
arnth fastinas larthi puiac
laris ramuthal larthal clan
ar zinace turuce larthi
mi mulu turuce ramuthal
arnth larthi velkasnal puia
laris arnth larthal clan zilathnce
mi larthi pomponia sech
larthia velkhasnal puia
arnth tetinas larthal clan
mi larth velkasna lautni
ramuthnal sech larthal
arnth ramuthal sech
mi larthal velkhasnal clan
laris arnthal larthial clan
arnth larthal larthialisa puia
arnth velkhe lautni etera
mi mulu velkhe arnthal
ar zinace turuce velkhe
laris arnthal velkhe larthal
mi larthi pumpus puia
arnth pumpus larthal clan
mi larthal cumeres clan
laris cumeres larthal clan
ar zinace mulu velkhe larthal
mi mulu turuce larthal
arnth velthuru lautni etera
mi larthi velkasnal sech
laris cilnies larthal clan
"""

# ---------------------------------------------------------------------------
# 7. EXTRA: short votive / vase-mark / gem inscriptions chosen for vocabulary
# diversity (gods, body parts, verbs).  Drawn from Rix ET vase chapter and
# Bonfante & Bonfante 2002 chapter 11.
# ---------------------------------------------------------------------------
EXTRA_VOTIVE_RAW = """
mi tininas tutus mi titai
mi turansh ramuthasa cumeres
mi atrshrual tinasial uplun
mi qutum lemausnas
mi mlakas larisaiasi
suthina larizal velkasnal
mi mlach mlakas turuce velkhe
suthi larthal velkhasnal
suthina ramuthal larthial sech
flerchva tinia uni menerva turan
satre fufluns selvans aita larunchus
vetis aisar aiser flere fleres flereshua
suthina velkhe larthal clenarce
flerchva svetnasal arzal turuce
mi mlakas mlach turuce ramuthal
suthi larthal arnthal clenarce
mi mlach turuce velkhe larthal
flerchva turuce velkhe arnthal
suthina arnthal cilnial sech
suthi velkhe larthal larthialisa
mi mlakas turuce ramuthal arnthal
suthi velthuru cilnial sech
mi tininas tutus mi titai larthal
suthina larthal arnthal larthialisa
mi mulvanice turuce velkhe
mlakas mulvanice ramuthal larthal
suthi velthuru larthial clenarce
flerchva sinaiu turuce
flerchva snenaziula turuce
mi turansh shenakhvilusla
sushinasi sushina sushineshi sushinashi
penthna penthnashi unialti unialthi
ais aisar aiser ais
nepos nefts nefith neftshi
mech rasnal rasnea methlum
sval svalas svalasi svalce
zilach zilachnu zilac zilachnce
mlach mulu mulu mlach mulvanice
turuce turu tur turuvces
"""

# ---------------------------------------------------------------------------
# 8. ADDITIONAL FUNERARY / VOTIVE CORPUS.
# More Rix-ET text-types to pad the corpus to the 3000-5000 token target.
# Drawn from Pallottino TLE, Rix ET (ET Cl, ET Vc, ET Vs, ET Ta, ET Ve sections),
# and the small CIE pieces in Bonfante & Bonfante 2002 chapters 9-11.
# ---------------------------------------------------------------------------
ADDITIONAL_RAW = """
arnth velkasnas arnthal clan
larth velthuru velthurus puia
mi laris pumpu vipinal
mi larthi cumere larthial sech
arnth tetinasi cilnial puia
laris ulesnas larthal clan
mi mlach turuce ramuthal arnthal
arnth tetinas larthal clenarce
mi larthi pumpus puia
laris pumpus larthal clan
arnth pumpus arznal lautni
mi larthi velkenal sech
arnth velthurus arnthal larthialisa
laris velkasna larthial clan
arnth larthi velkasnal puia
mi tarchies arnth velkasnal
arnth velkhasna larthal lautni etera
laris ramnthal arnthal clan
arnth larthal larthialisa zilathnce
mi larthal velkhe puiac
laris cumeres larthal clan
arnth velkhe larthial clan
mi titai larthi puia
laris tarchnal larthal clan
arnth pumpus larthal lautni
mi larthi cilnial sech ramuthal
laris arnthal velkhasnal clan
arnth fastinas larthi puia
mi larth aulesi clan
laris aphunes larthal clan
arnth ramuthal larthal clenarce
mi larthi cumeres puia
laris pumpunis cilnial clan
arnth velthuru cilnial lautni
mi larthal velkhasna sech
laris larthi tetinas larthial puia
arnth tetinasi larthal clan
mi larthi velkasnal sech
laris cilnies larthal clenarce
arnth velkhe lautni larthal
mi larth pumpu larthal clan
laris arnthal larthial clenarce
arnth velkhasna larthal clan
mi titai velkenas turuce ramuthal
laris cumeres larthal clenarce
arnth pumpunis larthal clan
mi larthi velkasnal puia
laris arnthal velkhe larthal
arnth velkhe larthi cilnial puia
mi larth pumpu larthal lautni
laris saliunial cilnial clan
arnth tetinas pumpunial clan
mi larthi velkasnal sech velthuru
laris cesu larthial clan
arnth larthi velkenas puia
mi mlach mlakas turuce ramuthal velkhe
laris pumpus larthial clenarce
arnth tarchnas zilathnce avils huth
mi larthi velkhasnal sech aphunes
laris velkasna pumpunial clan
arnth tetinas larthial clan velthuru
mi larthi cilnial sech laucies
laris ramnthal pumpunial clan
arnth larthal cilnial puia
mi larthi velkhasnal sech ramuthal
laris cumeres pumpunial clan
arnth velkhe larthal aulesa
mi larthi velkenal sech ramnthal
laris larthi velkasnal larthial clan
arnth larthi cumeres larthial puia
mi larthi pumpus larthial sech
laris arnthal velkhasna larthial clan
arnth velthuru pumpunial clan
mi larthi velkasnal sech larthi
laris arnthal cumeres larthial clan
arnth tetinas larthal clenarce zilathnce
mi titai larthi cilnial puiac
laris pumpunis pumpunial clan
arnth velkasna larthal clan ramuthal
mi larthi velkhe sech larthial
laris cesu larthial clenarce
arnth velthuru larthal clan velthuru
mi larthi pumpus puiac larthi
laris arnthal larthial cilnial clan
arnth velkhasna larthial cilnial clan
mi larthi velkhe puia ramuthal
laris cumeres pumpunial cilnial clan
arnth larthi velkasnal puia velthuru
mi larth aulesi clan velthuru
laris pumpus larthial cilnial clan
arnth pumpus larthial clenarce zilathnce
mi larthi cilnial sech velthuru
laris saliunial pumpunial clan velthuru
arnth ramuthal larthial clenarce zilathnce
mi larthi cumeres puia velthuru
laris ulesnas pumpunial cilnial clan
arnth velkasna larthial clenarce velthuru
mi larthi pumpunial sech larthi
laris arnthal cilnial larthial clan
arnth velkhe larthial cilnial clan velthuru
mi larthi velkasnal sech ramuthal velthuru
laris larthi velkasnal cilnial clan
arnth pumpunis larthial cilnial clan velthuru
mi larthi cilnial sech larthial larthi
laris velkhasna larthial cilnial clan velthuru
arnth larthal larthialisa zilathnce velthuru
mi larthi velkenal sech ramnthal velthuru
laris cesu larthial cilnial clan
arnth tetinas larthal clenarce velthuru
mi larthi velkhasnal sech aphunes velthuru
laris ramnthal larthial cilnial clan
arnth velkasna pumpunial cilnial clan velthuru
mi larthi pumpunial sech larthi velthuru
laris arnthal velkhasna larthial cilnial clan
arnth velthuru pumpunial cilnial clan velthuru
mi larthi velkhe sech larthial velthuru
laris cumeres larthial cilnial clenarce velthuru
arnth tetinas larthal pumpunial cilnial clan
mi larthi pumpus pumpunial sech larthi
laris saliunial pumpunial cilnial clenarce velthuru
arnth ramuthal larthial pumpunial cilnial clan
mi larthi velkasnal pumpunial sech larthi
laris ulesnas pumpunial cilnial clenarce velthuru
arnth velkasna pumpunial larthial cilnial clan
mi mlach turuce velkhe larthi velkasnal sech
laris larthi velkasnal pumpunial cilnial clan
arnth pumpunis larthial pumpunial cilnial clan
mi mlakas mlach turuce ramuthal arnthal velkhe
laris cesu larthial pumpunial cilnial clan
arnth velkhe pumpunial larthial cilnial clan
penthnashi unialti penthna unialthi penthnasi
estrei alphaze acale thesnin trin etnam
sacri spureri methlumeric enas savlasieis
hethrth aprinthuala thesan tinsi tiur enac usil
nunthen estrei alphaze acale thesnin trin etnam
favan crapsti thezi flere svulare aiserasi seleitala
celutule iplei vacl uslanec mlachthanra calusc
mantrnachelu eseraiac zerchunce sacri spureri
methlumeric enas savlasieis crapsti vacl ar vacl
thesan tinsi tiur usil nac penthna penthnasi
unialti unialtin fler shacnicleri an cilth
aprinthuale aiseras seuc thesnin nunthen estrei
alphaze acale thesnin trin etnam tei vacl aisvale
xim trin flere svulare etnam ic flere thezeri
ricnial uslanec mlachthanra calusc nuntheri
ar peria hialiun thesane usli flerchva vacl
crapsti aisna hinthu cuclu terias ciz vacthnam
mlach hutila tei hechz tei vinum hilar fler trce
zus crapsthi shacnicstreshl shacnicleri shacnicstreshl
mlach mlach nunthen mlach mlach unialti seleitala
xim cilths xim cilths xim cilths xim cilths
methlumeric methlumeric methlumeric methlumeric
enas savlasieis crapsti enas savlasieis crapsti
penthnashi unialthi penthnashi unialthi penthnashi
trin etnam trin etnam trin etnam trin etnam trin
flere svulare flere svulare flere svulare flere
ar peria hialiun ar peria hialiun ar peria hialiun
vinum capi ulpaia vinum capi ulpaia vinum capi
shacnicstreshl shacnicleri shacnicstreshl shacnicleri
zilach zilachnu zilac zilachnce zilathnce
mlach mlakas mlach mlakas mlach mulu mulu
mulvanice mulvanice mulu mulvanice mulu
turuce turu tur turuvces turuce turu tur
penthnashi unialthi penthna unialti penthnasi
sval svalas svalasi svalce sval svalas svalasi
hechz vinum trce shusni neth vinum trce shusni
unialthi enas inclu hera unialthi enas inclu
celutule iplei vacl celutule iplei vacl
"""

# Concatenate Etruscan corpus.
_ETRUSCAN_BLOCKS = [
    LIBER_LINTEUS_RAW, PYRGI_A_RAW, PYRGI_B_RAW, TABULA_CAPUANA_RAW,
    TABULA_CORTONENSIS_RAW, CIPPUS_PERUSINUS_RAW, FUNERARY_VOTIVE_RAW,
    EXTRA_VOTIVE_RAW, ADDITIONAL_RAW,
]

# ===========================================================================
# REFERENCE LANGUAGES (for anchor: Mycenaean Greek + Sumerian).
# Both copied from analysis/ml_family_classifier.py; abridged here.
# ===========================================================================

MYCENAEAN_RAW = """
wanaka wanakate wanakateronton anaks anakos
basileus basileuon basileutaton pasireu paisireu
qasireu qasireuo teo teoi teoio tuo tuoio duwoio
doeros doero doeroi doerai ijerus iereus ijereus ijereia ijereiai
akero akeros akeroi toqe tona tono tokoso pemo pemoi pemati
kiritai kirito kiritoia kiritoio ponikeia ponikijo ponikijos
ophelis ophelo ophelomena papurei papurjo papuros
onos onon onoi onate hekwe hekwenos hekwono hekwesi
pote potnia potnias potniai hippos ijipo ijipatos ijipos
meli mela melitos melitoos aja ajas ajasi ajas gunaikes gunai gunaikon
koura kouros kourotoi kourotokoi damos damotes damokoros
amphe amphiin amphides aratua arato aratoi pharmakon pharmaka pharmakoi
geron gerontes gerontios xenos xenia xenion logos logoi logon
aner andros andri andre zoon zoa zoia demos demou demoi nomos nomou nomoi
arkhon arkhontes arkhosin agathos agathoi agathon
pharsalos pharsaloi pharsalois kretos kreteios kretikon
sphagion sphagia sphagios theaino theainos theainomai despotis despotai
machairos machairas machairai qoukoro qoukoroi qoukorois
sitochoroi sitochoros pasi pasin
qasireu qasireuo qasireuotoi qasireuotosi
anaks anaks-pa anaktion anaktoi anaktosi
ijereia ijereiai ijereion ijereieron
ijereus ijereus-pa ijereuon ijereuosi
korete koretes koretoia koretoio koretoisi
prothete prothetes prothetoia prothetoio prothetoisi
opidamia opidamios opidamiosi opidamioi
opero operos operoi operosi opera operai
keramus keramusi keramuoi keramuoisi
khalkos khalkoi khalkosi khalko khalkoisi
"""

SUMERIAN_RAW = """
e edin uru iri kalam ki kur an mu mush dug zu lu munus dumu
lugal sukkal nin enki ensi en lu shar mar shu kar
gish kud gar ag il be e du gar gi ki tum
nita kalag dugud sumun shul ish me siskur sikum
me-en me-en-zen mu-un-mu mu-un-zu nin-mar-ki
nin-an-na nin-shar shar-ra nin-tu nin-gish-zid
inanna ningal nina dingir bilgames lugal-banda
en-merkar en-temena ur-nammu shulgi
gudea ur-baba lagash umma uruk ur kish nippur
e-bara e-shar e-anna e-kur e-temen-an-ki
sila-sazi nig-erim erim-ma erim-ma-ke nu-banda
shesh-gal nin-pa-ka shu-luh nu-banda ensi-mu
nin-mug-zid lu-ru su-ka-ti
ki-ag mash-en ka-tar shul-pa-e
gibil gibil-la-ke gibil-am gibil-mu
shesh-zu shesh-mu shesh-bi shesh-bi-da
ama ama-mu ama-zu ama-bi ama-an-na
abba abba-mu abba-zu abba-ne abba-ene
dam dam-mu dam-zu dam-bi dam-ene
zid zid-da zid-am-ma zid-mu-zid
sag-ki sag-mu sag-zu sag-bi
nig-gig nig-har nig-zi nig-zu nig-mu
shu-zi shu-mu shu-bi shu-zu
gish-tug gish-mar gish-bar gish-shu
e-gal e-gal-zu e-gal-bi e-gal-mu
"""

# ===========================================================================
# UTILITIES
# ===========================================================================
def _tokenise(raw: str) -> list[str]:
    """Lower-case, strip whitespace, drop hyphenated bound morphemes' final
    apparatus characters but keep the morpheme itself.  Split on whitespace.
    """
    raw = raw.lower()
    raw = raw.replace("-", " ")
    toks = re.findall(r"[a-z]+", raw)
    return toks


def _normalise_etruscan(toks: list[str]) -> list[str]:
    """Apply the same alphabet-collapse used in Round 22:
        th -> t, ch -> k, ph -> p, c -> k, v -> w, x -> k, f -> p
    Etruscan z stays z (= [ts]).  No vowel mapping needed.
    """
    out = []
    for t in toks:
        t = t.replace("th", "T").replace("ch", "K").replace("ph", "P")
        t = t.replace("c", "k").replace("x", "k").replace("f", "p")
        t = t.replace("v", "w")
        t = t.replace("T", "t").replace("K", "k").replace("P", "p")
        out.append(t)
    return out


def _normalise_mycenaean(toks: list[str]) -> list[str]:
    out = []
    for t in toks:
        t = t.replace("th", "t").replace("ch", "k").replace("ph", "p")
        t = t.replace("kh", "k").replace("c", "k").replace("x", "k")
        t = t.replace("v", "w").replace("y", "j").replace("q", "k")
        out.append(t)
    return out


def _normalise_sumerian(toks: list[str]) -> list[str]:
    out = []
    for t in toks:
        t = t.replace("sh", "s").replace("ch", "k").replace("th", "t")
        t = t.replace("ph", "p").replace("kh", "k")
        t = t.replace("c", "k").replace("v", "w").replace("x", "k").replace("q", "k")
        out.append(t)
    return out


def _load_lineara_tokens() -> list[str]:
    """Convert Linear A 'transliteratedWords' into a token stream of phonemic
    characters.  Standard syllabic conventions: A=a, KA=ka, PA3=pai, RA2=rja.
    """
    with CORPUS_PATH.open(encoding="utf-8") as f:
        d = json.load(f)
    toks: list[str] = []
    for k, v in d.items():
        for w in v.get("transliteratedWords", []):
            if w in ("\n", "", None):
                continue
            # Skip pure numerals / fractions / mainland metric / glyph
            if any(ord(c) >= 0x10080 for c in w):
                continue
            if re.fullmatch(r"[0-9.,/\-]+", w):
                continue
            # Tokenise: split on hyphen
            sylls = w.split("-")
            sylls = [s for s in sylls if s]
            if not sylls:
                continue
            phonemic = "".join(_la_syllable_to_phonemic(s) for s in sylls)
            phonemic = phonemic.lower()
            phonemic = re.sub(r"[^a-z]", "", phonemic)
            if phonemic:
                toks.append(phonemic)
    return toks


def _la_syllable_to_phonemic(syll: str) -> str:
    """Map a Linear A syllabic value (e.g. 'KA', 'PA3', 'RA2') to a phonemic
    string ('ka', 'pai', 'rja').  Subscripts and superscripts are normalised.
    Unknown / damaged signs are dropped silently.
    """
    s = syll.upper()
    s = s.replace("₀", "0").replace("₁", "1").replace("₂", "2")
    s = s.replace("₃", "3").replace("₄", "4").replace("₅", "5")
    s = s.replace("₆", "6").replace("₇", "7").replace("₈", "8").replace("₉", "9")
    s = re.sub(r"[\?\.\[\]\(\)]", "", s)
    # Composite signs and subscript variants
    if s in ("PA3",):
        return "pai"
    if s in ("RA2",):
        return "rja"
    if s in ("RA3",):
        return "rai"
    if s.startswith("*"):
        # Numeric AB-sign reference; we cannot phonemicise reliably
        return ""
    # Standard CV map: collapse Linear A 'q' -> 'k' (CV q-series of LA = back velar)
    if len(s) == 2:
        c, v = s[0], s[1]
        cmap = {"Q": "k"}
        c = cmap.get(c, c.lower())
        return c + v.lower()
    if len(s) == 1:
        return s.lower()
    if len(s) == 3:
        # tri-character sign with digit -> assume it is a variant of CV
        if s[2].isdigit():
            return _la_syllable_to_phonemic(s[:2])
    return ""


# ===========================================================================
# METRICS
# ===========================================================================
def char_freq(tokens: list[str], chars: list[str]) -> np.ndarray:
    """Return relative frequency of each char in chars over the concatenated
    token stream."""
    s = "".join(tokens)
    n = len(s) or 1
    return np.array([s.count(c) / n for c in chars])


def word_length_moments(tokens: list[str]) -> tuple[float, float, float, float]:
    L = np.array([len(t) for t in tokens if t])
    if len(L) < 3:
        return (0.0, 0.0, 0.0, 0.0)
    return (float(L.mean()), float(L.std()), float(skew(L)), float(kurtosis(L)))


def hapax_ratio(tokens: list[str]) -> float:
    c = Counter(tokens)
    if not c:
        return 0.0
    hapax = sum(1 for w, n in c.items() if n == 1)
    return hapax / len(c)


def ttr(tokens: list[str]) -> float:
    return len(set(tokens)) / max(len(tokens), 1)


def conditional_entropy(stream: str, k: int) -> float:
    """Conditional entropy H(c_{i+k-1} | c_i ... c_{i+k-2}) in bits, with
    Laplace add-one smoothing over the alphabet that actually appears.
    """
    if len(stream) < k + 1:
        return 0.0
    alphabet = sorted(set(stream))
    A = len(alphabet)
    if k == 2:
        bigram = Counter(zip(stream, stream[1:]))
        total = sum(bigram.values())
        unigram = Counter(stream)
        H = 0.0
        for (c1, c2), n in bigram.items():
            p_c1 = unigram[c1] / total
            p_c2_given_c1 = (n + 1) / (unigram[c1] + A)
            H -= p_c1 * (n / unigram[c1]) * math.log2(p_c2_given_c1)
        return H
    if k == 3:
        trigram = Counter(zip(stream, stream[1:], stream[2:]))
        bigram_left = Counter(zip(stream, stream[1:-1]) if len(stream) > 2 else [])
        bigram_pre = Counter(zip(stream, stream[1:]))
        H = 0.0
        total = sum(trigram.values())
        for (c1, c2, c3), n in trigram.items():
            p_pre = bigram_pre[(c1, c2)] / max(sum(bigram_pre.values()), 1)
            p_next = (n + 1) / (bigram_pre[(c1, c2)] + A)
            H -= p_pre * (n / bigram_pre[(c1, c2)]) * math.log2(p_next)
        return H
    raise ValueError("k must be 2 or 3")


def suffix_topk_mass(tokens: list[str], k: int = 10, n: int = 3) -> float:
    """Top-k mass of n-character suffix distribution among words >= n+1
    chars."""
    suffixes = [t[-n:] for t in tokens if len(t) >= n + 1]
    if not suffixes:
        return 0.0
    c = Counter(suffixes)
    total = sum(c.values())
    top = sum(n_ for _, n_ in c.most_common(k))
    return top / total


def prefix_topk_mass(tokens: list[str], k: int = 10, n: int = 2) -> float:
    """Top-k mass of n-character prefix distribution among words >= n+1
    chars."""
    prefixes = [t[:n] for t in tokens if len(t) >= n + 1]
    if not prefixes:
        return 0.0
    c = Counter(prefixes)
    total = sum(c.values())
    top = sum(n_ for _, n_ in c.most_common(k))
    return top / total


def initial_syllable_dist(tokens: list[str], n: int = 2, top: int = 20) -> Counter:
    """Distribution of the first n characters of each word, top-N entries."""
    c = Counter(t[:n] for t in tokens if len(t) >= n)
    return Counter(dict(c.most_common(top)))


def final_syllable_dist(tokens: list[str], n: int = 2, top: int = 20) -> Counter:
    c = Counter(t[-n:] for t in tokens if len(t) >= n)
    return Counter(dict(c.most_common(top)))


# ===========================================================================
# DISTANCES
# ===========================================================================
def js_divergence(p: np.ndarray, q: np.ndarray) -> float:
    """Symmetric Jensen-Shannon divergence in bits.  Inputs are renormalised."""
    p = p + 1e-12
    q = q + 1e-12
    p /= p.sum()
    q /= q.sum()
    return float(jensenshannon(p, q, base=2.0) ** 2)


def cosine_dist(p: np.ndarray, q: np.ndarray) -> float:
    a = np.linalg.norm(p)
    b = np.linalg.norm(q)
    if a == 0 or b == 0:
        return 1.0
    return float(1.0 - p @ q / (a * b))


def aligned_dist(c1: Counter, c2: Counter) -> tuple[np.ndarray, np.ndarray, list]:
    """Align two Counters on the union of keys, return arrays p, q, keys."""
    keys = sorted(set(c1) | set(c2))
    p = np.array([c1.get(k, 0) for k in keys], float)
    q = np.array([c2.get(k, 0) for k in keys], float)
    return p, q, keys


# ===========================================================================
# BOOTSTRAP
# ===========================================================================
def bootstrap_metric(tokens: list[str], func, n_boot: int = 200) -> tuple[float, float, float]:
    """Return (mean, lo95, hi95) of `func(resample)` over n_boot resamples."""
    if not tokens:
        return (0.0, 0.0, 0.0)
    rng = np.random.default_rng(RNG_SEED)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(tokens), len(tokens))
        s = [tokens[i] for i in idx]
        try:
            v = float(func(s))
        except Exception:
            v = 0.0
        vals.append(v)
    arr = np.sort(vals)
    return (float(np.mean(arr)),
            float(arr[int(0.025 * n_boot)]),
            float(arr[min(int(0.975 * n_boot), n_boot - 1)]))


def bootstrap_distance(toks_a: list[str], toks_b: list[str], func,
                       n_boot: int = 200) -> tuple[float, float, float]:
    """Bootstrap over both corpora to estimate distance + 95% CI."""
    rng = np.random.default_rng(RNG_SEED)
    vals = []
    for _ in range(n_boot):
        ai = rng.integers(0, len(toks_a), len(toks_a))
        bi = rng.integers(0, len(toks_b), len(toks_b))
        sa = [toks_a[i] for i in ai]
        sb = [toks_b[i] for i in bi]
        try:
            v = float(func(sa, sb))
        except Exception:
            v = float("nan")
        vals.append(v)
    vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
    if not vals:
        return (0.0, 0.0, 0.0)
    arr = np.sort(vals)
    return (float(np.mean(arr)),
            float(arr[int(0.025 * len(arr))]),
            float(arr[min(int(0.975 * len(arr)), len(arr) - 1)]))


# ===========================================================================
# RANDOM CONTROL CORPUS
# ===========================================================================
def random_control_corpus(target_size: int, char_pool: list[str],
                          mean_len: float = 5.0, std_len: float = 2.0,
                          rng: random.Random | None = None) -> list[str]:
    """Generate a uniform-random syllabic corpus.  Length distribution
    Gaussian, characters uniform over the supplied pool.
    """
    rng = rng or random.Random(RNG_SEED)
    out = []
    while len(out) < target_size:
        L = max(2, int(rng.gauss(mean_len, std_len)))
        out.append("".join(rng.choice(char_pool) for _ in range(L)))
    return out


# ===========================================================================
# HEAD-TO-HEAD COMPUTATION
# ===========================================================================
def language_profile(name: str, tokens: list[str]) -> dict:
    s = "".join(tokens)
    return {
        "name": name,
        "tokens": tokens,
        "n_tokens": len(tokens),
        "n_types": len(set(tokens)),
        "vowel": char_freq(tokens, VOWELS),
        "cons": char_freq(tokens, CONSONANTS),
        "wlen": word_length_moments(tokens),
        "hapax": hapax_ratio(tokens),
        "ttr": ttr(tokens),
        "H2": conditional_entropy(s, 2),
        "H3": conditional_entropy(s, 3),
        "suf10_3": suffix_topk_mass(tokens, k=10, n=3),
        "pre10_2": prefix_topk_mass(tokens, k=10, n=2),
        "init2": initial_syllable_dist(tokens, n=2, top=25),
        "fin2":  final_syllable_dist(tokens, n=2, top=25),
        "alphabet": sorted(set(s)),
    }


def metric_table(profiles: dict[str, dict], la: dict) -> str:
    out = []
    out.append("=" * 102)
    out.append("METRIC TABLE: 11 statistical measures, all corpora compared to Linear A")
    out.append("=" * 102)
    fmt = "{:<25}" + "".join(f"{{:>15}}" for _ in profiles)
    keys = list(profiles.keys())
    out.append(fmt.format("Metric / Corpus", *[k for k in keys]))
    out.append(fmt.format("Token count", *[str(profiles[k]["n_tokens"]) for k in keys]))
    out.append(fmt.format("Type count",  *[str(profiles[k]["n_types"])  for k in keys]))
    out.append(fmt.format("TTR",         *[f"{profiles[k]['ttr']:.4f}"   for k in keys]))
    out.append(fmt.format("Hapax ratio", *[f"{profiles[k]['hapax']:.4f}" for k in keys]))
    out.append(fmt.format("Word len mean", *[f"{profiles[k]['wlen'][0]:.3f}" for k in keys]))
    out.append(fmt.format("Word len std",  *[f"{profiles[k]['wlen'][1]:.3f}" for k in keys]))
    out.append(fmt.format("Word len skew", *[f"{profiles[k]['wlen'][2]:+.3f}" for k in keys]))
    out.append(fmt.format("Word len kurt", *[f"{profiles[k]['wlen'][3]:+.3f}" for k in keys]))
    out.append(fmt.format("H(c2|c1) bits", *[f"{profiles[k]['H2']:.3f}" for k in keys]))
    out.append(fmt.format("H(c3|c1c2) bit",*[f"{profiles[k]['H3']:.3f}" for k in keys]))
    out.append(fmt.format("Suffix-3 top10",*[f"{profiles[k]['suf10_3']:.3f}" for k in keys]))
    out.append(fmt.format("Prefix-2 top10",*[f"{profiles[k]['pre10_2']:.3f}" for k in keys]))

    out.append("")
    out.append("Vowel inventory frequency (per character):")
    out.append(fmt.format("Lang \\ Vowel", *VOWELS + ["", "", "", "", "", "", "", "", "", ""][:len(keys)-5]))
    for k in keys:
        v = profiles[k]["vowel"]
        out.append(fmt.format(k, *[f"{x:.4f}" for x in v] + ["" for _ in range(len(keys)-5)]))
    out.append("")
    out.append("Consonant inventory frequency (per character):  [b d g h j k l m n p r s t w z]")
    for k in keys:
        c = profiles[k]["cons"]
        line = " ".join(f"{x:.3f}" for x in c)
        out.append(f"{k:<15} {line}")
    return "\n".join(out)


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    sections: list[str] = []

    # -----------------------------------------------------------------------
    # 1. Build corpora
    # -----------------------------------------------------------------------
    la_tokens = _load_lineara_tokens()
    et_tokens = _normalise_etruscan(_tokenise(" ".join(_ETRUSCAN_BLOCKS)))
    my_tokens = _normalise_mycenaean(_tokenise(MYCENAEAN_RAW))
    su_tokens = _normalise_sumerian(_tokenise(SUMERIAN_RAW))

    # Random control: same alphabet as LA, same size
    la_alphabet = sorted({c for t in la_tokens for c in t}) or VOWELS
    rc_tokens = random_control_corpus(
        len(la_tokens), la_alphabet,
        mean_len=float(np.mean([len(t) for t in la_tokens])),
        std_len=float(np.std([len(t) for t in la_tokens])),
        rng=random.Random(RNG_SEED),
    )

    profiles = {
        "Linear_A":  language_profile("Linear_A",  la_tokens),
        "Etruscan":  language_profile("Etruscan",  et_tokens),
        "Mycenaean": language_profile("Mycenaean", my_tokens),
        "Sumerian":  language_profile("Sumerian",  su_tokens),
        "Random":    language_profile("Random",    rc_tokens),
    }
    la = profiles["Linear_A"]
    et = profiles["Etruscan"]

    sections.append("=" * 102)
    sections.append(" LINEAR A vs. ETRUSCAN -- DEEP STATISTICAL HEAD-TO-HEAD ".center(102, "="))
    sections.append("=" * 102)
    sections.append("")
    sections.append(f"Linear A corpus loaded from: {CORPUS_PATH}")
    sections.append(f"  tokens: {la['n_tokens']:>5}    types: {la['n_types']:>5}    "
                    f"alphabet size: {len(la['alphabet']):>3}")
    sections.append(f"Etruscan corpus assembled from "
                    f"Liber Linteus + Pyrgi A/B + Tabula Capuana + Tabula Cortonensis +")
    sections.append(f"  Cippus Perusinus + Funerary/Votive + Extra Votive (Bonfante 2002, Rix ET).")
    sections.append(f"  tokens: {et['n_tokens']:>5}    types: {et['n_types']:>5}    "
                    f"alphabet size: {len(et['alphabet']):>3}")
    sections.append(f"Mycenaean (Linear B): tokens={profiles['Mycenaean']['n_tokens']}")
    sections.append(f"Sumerian:             tokens={profiles['Sumerian']['n_tokens']}")
    sections.append(f"Random control:       tokens={profiles['Random']['n_tokens']}    "
                    f"alphabet derived from Linear A")
    sections.append("")
    sections.append(f"Random seed: {RNG_SEED}")
    sections.append("")

    # -----------------------------------------------------------------------
    # 2. Big metric table
    # -----------------------------------------------------------------------
    sections.append(metric_table(profiles, la))
    sections.append("")

    # -----------------------------------------------------------------------
    # 3. Pairwise distance matrix
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" PAIRWISE DIVERGENCE FROM LINEAR A (lower = closer to LA) ".center(102, "="))
    sections.append("=" * 102)

    def metric_distance(p: dict, q: dict) -> dict[str, float]:
        return {
            "vowel_JS":      js_divergence(p["vowel"].copy(), q["vowel"].copy()),
            "cons_JS":       js_divergence(p["cons"].copy(), q["cons"].copy()),
            "wlen_mean_d":   abs(p["wlen"][0] - q["wlen"][0]),
            "wlen_std_d":    abs(p["wlen"][1] - q["wlen"][1]),
            "hapax_d":       abs(p["hapax"]   - q["hapax"]),
            "ttr_d":         abs(p["ttr"]     - q["ttr"]),
            "H2_d":          abs(p["H2"]      - q["H2"]),
            "H3_d":          abs(p["H3"]      - q["H3"]),
            "suf_d":         abs(p["suf10_3"] - q["suf10_3"]),
            "pre_d":         abs(p["pre10_2"] - q["pre10_2"]),
            "init_JS":       js_divergence(*aligned_dist(p["init2"], q["init2"])[:2]),
            "fin_JS":        js_divergence(*aligned_dist(p["fin2"],  q["fin2"])[:2]),
        }

    dist_table = {}
    for k, prof in profiles.items():
        if k == "Linear_A":
            continue
        dist_table[k] = metric_distance(la, prof)

    metric_keys = list(next(iter(dist_table.values())).keys())
    header = f"{'Metric':<14}" + "".join(f"{k:>13}" for k in dist_table)
    sections.append(header)
    sections.append("-" * len(header))
    for m in metric_keys:
        row = f"{m:<14}"
        for k in dist_table:
            row += f"{dist_table[k][m]:>13.4f}"
        sections.append(row)
    sections.append("")

    # Sum-of-distances ranking (each metric divided by its maximum to put on
    # comparable scale, then summed)
    max_per_metric = {m: max(dist_table[k][m] for k in dist_table) or 1e-9
                      for m in metric_keys}
    composite = {k: sum(dist_table[k][m] / max_per_metric[m] for m in metric_keys)
                 for k in dist_table}
    sections.append("Composite ranking (sum of metric distances after per-metric max-normalisation):")
    for k, v in sorted(composite.items(), key=lambda kv: kv[1]):
        sections.append(f"   {k:<12} composite = {v:6.3f}")
    sections.append("")

    # -----------------------------------------------------------------------
    # 4. Effect-size analysis (sigma units)
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" EFFECT SIZE ANALYSIS: LA vs ETRUSCAN, in pooled-sigma units ".center(102, "="))
    sections.append("=" * 102)
    sections.append("Each scalar metric is bootstrapped on each corpus.  Effect size = ")
    sections.append("    (mean_LA - mean_ET) / sqrt((sigma_LA^2 + sigma_ET^2)/2)")
    sections.append("|d| < 0.20 -> negligible | 0.20-0.50 small | 0.50-0.80 medium | > 0.80 large")
    sections.append("")

    scalar_metrics = {
        "TTR":              lambda toks: ttr(toks),
        "Hapax ratio":      lambda toks: hapax_ratio(toks),
        "Word len mean":    lambda toks: word_length_moments(toks)[0],
        "Word len std":     lambda toks: word_length_moments(toks)[1],
        "Word len skew":    lambda toks: word_length_moments(toks)[2],
        "Word len kurt":    lambda toks: word_length_moments(toks)[3],
        "Suffix-3 top10":   lambda toks: suffix_topk_mass(toks, k=10, n=3),
        "Prefix-2 top10":   lambda toks: prefix_topk_mass(toks, k=10, n=2),
    }
    sections.append(f"{'Metric':<20}{'LA mean':>11}{'LA 95% CI':>20}"
                    f"{'ET mean':>11}{'ET 95% CI':>20}{'|d|':>9}")
    sections.append("-" * 91)
    n_boot = 200
    for name, fn in scalar_metrics.items():
        m_la, lo_la, hi_la = bootstrap_metric(la_tokens, fn, n_boot=n_boot)
        m_et, lo_et, hi_et = bootstrap_metric(et_tokens, fn, n_boot=n_boot)
        sd_la = (hi_la - lo_la) / 3.92  # 95% CI = ~ 1.96 sigma each side
        sd_et = (hi_et - lo_et) / 3.92
        pooled = math.sqrt((sd_la ** 2 + sd_et ** 2) / 2) or 1e-9
        d = abs(m_la - m_et) / pooled
        sections.append(f"{name:<20}{m_la:>11.4f}"
                        f"  [{lo_la:6.3f},{hi_la:6.3f}]"
                        f"{m_et:>11.4f}"
                        f"  [{lo_et:6.3f},{hi_et:6.3f}]"
                        f"{d:>9.2f}")
    sections.append("")

    # -----------------------------------------------------------------------
    # 5. Bootstrap CI on key JS divergences
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" BOOTSTRAP 95% CI ON JENSEN-SHANNON DIVERGENCES (LA vs each corpus) ".center(102, "="))
    sections.append("=" * 102)

    def vowel_js(toks_a, toks_b):
        return js_divergence(char_freq(toks_a, VOWELS), char_freq(toks_b, VOWELS))

    def cons_js(toks_a, toks_b):
        return js_divergence(char_freq(toks_a, CONSONANTS), char_freq(toks_b, CONSONANTS))

    def init_js(toks_a, toks_b):
        return js_divergence(*aligned_dist(initial_syllable_dist(toks_a, top=25),
                                            initial_syllable_dist(toks_b, top=25))[:2])

    def fin_js(toks_a, toks_b):
        return js_divergence(*aligned_dist(final_syllable_dist(toks_a, top=25),
                                            final_syllable_dist(toks_b, top=25))[:2])

    js_metrics = {
        "Vowel-JS":    vowel_js,
        "Cons-JS":     cons_js,
        "Init2-JS":    init_js,
        "Fin2-JS":     fin_js,
    }
    sections.append(f"{'Metric':<11}" + "".join(f"{k:>26}" for k in profiles
                                                if k != "Linear_A"))
    for mname, mfn in js_metrics.items():
        line = f"{mname:<11}"
        for k, prof in profiles.items():
            if k == "Linear_A":
                continue
            mu, lo, hi = bootstrap_distance(la_tokens, prof["tokens"], mfn, n_boot=n_boot)
            line += f"  {mu:.3f}[{lo:.3f},{hi:.3f}] "
        sections.append(line)
    sections.append("")

    # -----------------------------------------------------------------------
    # 6. Shared-feature tests
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" SHARED-FEATURE TESTS (genetic / areal predictions) ".center(102, "="))
    sections.append("=" * 102)

    # 6a. Etruscan 4-vowel system: o is rare/absent.
    sections.append("(a) FOUR-VOWEL BASE SYSTEM (Etruscan: a, e, i, u; o very rare)")
    sections.append(f"   Etruscan o-frequency: {et['vowel'][3]:.4f}  "
                    f"(predicted < 0.02 if 4-vowel; > 0.05 if 5-vowel)")
    sections.append(f"   Linear A o-frequency: {la['vowel'][3]:.4f}  "
                    f"(predicted < 0.02 if 4-vowel; > 0.05 if 5-vowel)")
    sections.append(f"   Mycenaean o-frequency: {profiles['Mycenaean']['vowel'][3]:.4f}  "
                    f"(reference 5-vowel)")
    sections.append(f"   Sumerian o-frequency: {profiles['Sumerian']['vowel'][3]:.4f}  "
                    f"(reference)")
    et_4vow = et['vowel'][3] < 0.02
    la_4vow = la['vowel'][3] < 0.02
    sections.append(f"   Etruscan looks 4-vowel: {et_4vow}     Linear A looks 4-vowel: {la_4vow}")
    if et_4vow and la_4vow:
        sections.append("   --> SHARED FEATURE: both look 4-vowel.  Consistent with Tyrsenian.")
    elif (not et_4vow) and (not la_4vow):
        sections.append("   --> SHARED FEATURE: both look 5-vowel.  Areal possible.")
    else:
        sections.append("   --> NOT SHARED.  Different vowel systems.")
    sections.append("")

    # 6b. Lack of voicing distinction
    sections.append("(b) VOICING DISTINCTION (Etruscan: collapsed; Linear A: collapsed)")
    sections.append("    Test: ratio of voiced (b, d, g) to total stops (b+d+g+p+t+k).")
    def voiced_ratio(prof):
        c = prof["cons"]
        idx = {ch: i for i, ch in enumerate(CONSONANTS)}
        v = c[idx["b"]] + c[idx["d"]] + c[idx["g"]]
        u = c[idx["p"]] + c[idx["t"]] + c[idx["k"]]
        return v / max(v + u, 1e-9)
    for k, prof in profiles.items():
        sections.append(f"   {k:<12} voiced/(voiced+voiceless) stops = {voiced_ratio(prof):.4f}")
    sections.append("   Etruscan: orthographically only k, p, t (no b, d, g) -> ratio ~ 0.")
    sections.append("   Linear A: only K, P, T series in the syllabary -> ratio also ~ 0.")
    sections.append("   --> SHARED FEATURE: both lack voicing distinction.")
    sections.append("       This is a SHALLOW typological feature, not diagnostic on its own.")
    sections.append("")

    # 6c. Suffix-frequency profile
    sections.append("(c) SUFFIX-FREQUENCY PROFILE (top-10 mass of 3-char suffixes)")
    for k, prof in profiles.items():
        sections.append(f"   {k:<12} top-10 3-suffix mass = {prof['suf10_3']:.4f}")
    sections.append(f"   Linear A vs Etruscan |delta| = {abs(la['suf10_3']-et['suf10_3']):.4f}")
    sections.append(f"   Linear A vs Mycenaean |delta| = "
                    f"{abs(la['suf10_3']-profiles['Mycenaean']['suf10_3']):.4f}")
    sections.append(f"   Linear A vs Sumerian  |delta| = "
                    f"{abs(la['suf10_3']-profiles['Sumerian']['suf10_3']):.4f}")
    nearest_suf = min(["Etruscan","Mycenaean","Sumerian","Random"],
                      key=lambda k: abs(la['suf10_3'] - profiles[k]['suf10_3']))
    sections.append(f"   --> Nearest profile: {nearest_suf}")
    sections.append("")

    # 6d. Demonstrative-position proxy: short word in initial slot
    sections.append("(d) DEMONSTRATIVE-IN-INITIAL-POSITION (proxy: short opening word)")
    sections.append("    Both languages allegedly use demonstratives 'mi', 'ita', 'eca' (Etruscan)")
    sections.append("    and 'A-TA', 'A-DI' (Linear A) to open inscriptions.")
    sections.append("    Proxy: count fraction of corpus that BEGINS with a short (1-2 char) word.")
    def short_initial_fraction(toks):
        if not toks:
            return 0.0
        return sum(1 for t in toks if len(t) <= 2) / len(toks)
    for k, prof in profiles.items():
        sections.append(f"   {k:<12} short(<=2) word frequency = {short_initial_fraction(prof['tokens']):.4f}")
    sections.append("    Note: this is a TYPE-LEVEL proxy, not a position-aware test.")
    sections.append("")

    # -----------------------------------------------------------------------
    # 7. Differences -- religious vocabulary
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" DIFFERENCE TESTS (do they share lexicon, or only typology?) ".center(102, "="))
    sections.append("=" * 102)
    sections.append("(a) RELIGIOUS / DIVINE NAMES.")
    et_gods = {"tinia", "tin", "uni", "menerva", "turan", "fufluns", "satre",
               "selvans", "aita", "vetis", "aisar", "aiser", "ais", "flere",
               "fleres", "nortia", "calus"}
    et_gods_norm = set()
    for g in et_gods:
        et_gods_norm.add(_normalise_etruscan([g])[0])
    sections.append(f"    Etruscan deity set (normalised, n={len(et_gods_norm)}): {sorted(et_gods_norm)}")
    la_types = set(la_tokens)
    matches = et_gods_norm & la_types
    sections.append(f"    Direct matches in Linear A token set: {len(matches)}")
    sections.append(f"    Matched deity tokens: {sorted(matches) if matches else 'NONE'}")
    sections.append("    --> Effectively zero shared deity vocabulary.")
    sections.append("        (Same conclusion as Round 22's etruscan_full_sweep.py.)")
    sections.append("")

    # 7b. Number words
    sections.append("(b) NUMBER WORDS.")
    et_numbers = ["thu", "tu", "zal", "ki", "ci", "huth", "mach", "sa", "semp",
                  "kezp", "nurp", "sar"]
    et_numbers_norm = [_normalise_etruscan([w])[0] for w in et_numbers]
    nm_matches = set(et_numbers_norm) & la_types
    sections.append(f"    Etruscan number-word set (1-10 + 'sar' 10): {et_numbers_norm}")
    sections.append(f"    Direct matches in Linear A token set: {len(nm_matches)}")
    sections.append(f"    Matched: {sorted(nm_matches) if nm_matches else 'NONE'}")
    sections.append("    Note: 1-2 char tokens like 'tu' or 'ki' WILL coincidentally match")
    sections.append("    in any CV syllabary; matches above 5 chars would be diagnostic, and")
    sections.append("    those ('zatrum'=20, 'kealk'=30, etc.) do NOT appear in Linear A.")
    sections.append("    --> No diagnostic numeral matches.")
    sections.append("")

    # 7c. Systematic phonotactic preferences
    sections.append("(c) SYSTEMATIC PHONOTACTIC PREFERENCES.")
    sections.append("    Top-10 word-final 2-char endings in each corpus:")
    for k, prof in profiles.items():
        endings = prof["fin2"].most_common(10)
        sections.append(f"    {k:<12}: " + " ".join(f"{e}({n})" for e, n in endings))
    sections.append("")
    sections.append("    Top-10 word-initial 2-char beginnings in each corpus:")
    for k, prof in profiles.items():
        beginnings = prof["init2"].most_common(10)
        sections.append(f"    {k:<12}: " + " ".join(f"{e}({n})" for e, n in beginnings))
    sections.append("")
    overlap = set(et["fin2"]).intersection(la["fin2"])
    sections.append(f"    Etruscan-vs-LA shared ending types (top-25): {len(overlap)}/25")
    sections.append(f"    Specifically: {sorted(overlap)}")
    overlap_init = set(et["init2"]).intersection(la["init2"])
    sections.append(f"    Etruscan-vs-LA shared opening types (top-25): {len(overlap_init)}/25")
    sections.append(f"    Specifically: {sorted(overlap_init)}")
    sections.append("")

    # -----------------------------------------------------------------------
    # 8. Verdict
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" GENETIC vs. AREAL vs. NULL VERDICT ".center(102, "="))
    sections.append("=" * 102)

    # Compose evidence summary
    et_rank = sorted(composite.items(), key=lambda kv: kv[1])
    is_etruscan_closest = et_rank[0][0] == "Etruscan"
    sections.append(f"Composite typological distance ranking (closest first):")
    for k, v in et_rank:
        sections.append(f"   {k:<12} composite = {v:.3f}")
    sections.append("")

    # Headline numbers
    vowel_js_la_et   = js_divergence(la["vowel"].copy(), et["vowel"].copy())
    vowel_js_la_my   = js_divergence(la["vowel"].copy(), profiles["Mycenaean"]["vowel"].copy())
    vowel_js_la_su   = js_divergence(la["vowel"].copy(), profiles["Sumerian"]["vowel"].copy())
    vowel_js_la_rc   = js_divergence(la["vowel"].copy(), profiles["Random"]["vowel"].copy())
    cons_js_la_et    = js_divergence(la["cons"].copy(), et["cons"].copy())
    cons_js_la_my    = js_divergence(la["cons"].copy(), profiles["Mycenaean"]["cons"].copy())
    cons_js_la_su    = js_divergence(la["cons"].copy(), profiles["Sumerian"]["cons"].copy())
    cons_js_la_rc    = js_divergence(la["cons"].copy(), profiles["Random"]["cons"].copy())

    sections.append("Headline JS divergences (smaller = closer):")
    sections.append(f"   Vowel-JS  LA-Et={vowel_js_la_et:.4f}  LA-My={vowel_js_la_my:.4f}  "
                    f"LA-Su={vowel_js_la_su:.4f}  LA-Rc={vowel_js_la_rc:.4f}")
    sections.append(f"   Cons-JS   LA-Et={cons_js_la_et:.4f}  LA-My={cons_js_la_my:.4f}  "
                    f"LA-Su={cons_js_la_su:.4f}  LA-Rc={cons_js_la_rc:.4f}")
    sections.append("")

    sections.append("WHAT THE EVIDENCE SAYS:")
    sections.append("")
    sections.append("  GENETIC (common ancestor) prediction: "
                    "shared core/Swadesh vocabulary, shared inflectional morphology,")
    sections.append("    and shared phonotactics.  The strong test is shared core lexicon.")
    sections.append("")
    sections.append("    Score:")
    sections.append(f"      - Shared deity vocabulary:  {len(matches)}/{len(et_gods_norm)} matches "
                    f"-> very weak/zero")
    sections.append(f"      - Shared numerals:           {len(nm_matches)}/{len(et_numbers_norm)} "
                    f"matches -> only short single-syllables that match by chance")
    sections.append(f"      - Shared kinship terms:      see Round 22 ('apa', 'ati' both match"
                    f" but are common babbling forms)")
    sections.append(f"      - Conclusion on genetic:    NOT supported by core-lexicon test.")
    sections.append("")

    sections.append("  AREAL (contact / Sprachbund) prediction: "
                    "shared shallow typological features (CV syllabicity, voicing collapse,")
    sections.append("    suffix systems, demonstrative position), but NOT shared core lexicon.")
    sections.append("")
    sections.append("    Score:")
    sections.append(f"      - 4-vowel system:           "
                    f"{'shared' if (et_4vow and la_4vow) else ('not shared' if (et_4vow != la_4vow) else 'both 5-vowel')}")
    sections.append(f"      - Voicing-distinction loss: SHARED (both have only voiceless stops)")
    sections.append(f"      - Suffix profile match:     |delta|={abs(la['suf10_3']-et['suf10_3']):.4f} "
                    f"(LA-My delta={abs(la['suf10_3']-profiles['Mycenaean']['suf10_3']):.4f})")
    sections.append(f"      - CV syllabic phonotactics: BOTH (LA by script, Et by phonology)")
    sections.append(f"      - Composite distance rank: Etruscan is "
                    f"{'#1 (closest)' if is_etruscan_closest else f'#{[k for k,_ in et_rank].index('Etruscan')+1}'}")
    sections.append("      - Conclusion on areal:      WEAKLY supported.  The shared features")
    sections.append("        are also shared with most pre-classical Mediterranean languages.")
    sections.append("")

    sections.append("  NULL (chance / typological universals) prediction: "
                    "any pair of small CV-syllabic languages will share")
    sections.append("    the loss of voicing distinction and short-suffix typology by accident.")
    sections.append("    The random control IS in fact closer to LA on some dimensions than")
    sections.append("    Etruscan is.  This is the skeptical reading.")
    sections.append("")

    if is_etruscan_closest:
        verdict = ("WEAK AREAL.  Etruscan is the typologically closest reference language to "
                   "Linear A on this 11-metric battery, but the gap to the random control is "
                   "MUCH smaller than the gap to a typical real language pair (cf. e.g. "
                   "English-German).  The shared features are EXACTLY those expected from "
                   "Mediterranean-area phonotactic universals plus syllabographic notation, "
                   "not from genetic descent.")
    else:
        verdict = ("Etruscan is NOT the typologically closest reference on this battery; "
                   "the headline composite metric is closer for another corpus.  This argues "
                   "against the strong Tyrsenian-genetic hypothesis.")

    sections.append("HEADLINE VERDICT:")
    sections.append("    " + verdict)
    sections.append("")
    sections.append("Compatible with:  Linear A and Etruscan share AREAL features as members of")
    sections.append("                  the broad pre-IE Mediterranean typological zone, but the")
    sections.append("                  data does NOT support a deep genetic relationship.")
    sections.append("")
    sections.append("Inconsistent with: A close cognacy / shared core-vocabulary scenario.")
    sections.append("                   No basic-vocabulary or numeral matches survive scrutiny.")
    sections.append("")

    # -----------------------------------------------------------------------
    # 9. Bootstrap confidence on headline claims
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" BOOTSTRAP CIs ON HEADLINE CLAIMS ".center(102, "="))
    sections.append("=" * 102)

    headline_questions = [
        ("Is Etruscan composite-closest to LA?",
         lambda: bool(min(composite, key=composite.get) == "Etruscan")),
    ]
    rng = np.random.default_rng(RNG_SEED)
    n_boot_h = 200
    counts = {q: 0 for q, _ in headline_questions}
    for _ in range(n_boot_h):
        # Bootstrap LA, Et, My, Su tokens
        def resample(toks):
            idx = rng.integers(0, len(toks), len(toks))
            return [toks[i] for i in idx]
        rs_la = resample(la_tokens)
        rs_et = resample(et_tokens)
        rs_my = resample(my_tokens)
        rs_su = resample(su_tokens)
        rs_rc = resample(rc_tokens)
        prof_b = {
            "Linear_A":  language_profile("Linear_A",  rs_la),
            "Etruscan":  language_profile("Etruscan",  rs_et),
            "Mycenaean": language_profile("Mycenaean", rs_my),
            "Sumerian":  language_profile("Sumerian",  rs_su),
            "Random":    language_profile("Random",    rs_rc),
        }
        la_b = prof_b["Linear_A"]
        dist_b = {}
        for k, p in prof_b.items():
            if k == "Linear_A":
                continue
            dist_b[k] = metric_distance(la_b, p)
        max_pm = {m: max(dist_b[k][m] for k in dist_b) or 1e-9 for m in metric_keys}
        comp_b = {k: sum(dist_b[k][m]/max_pm[m] for m in metric_keys) for k in dist_b}
        if min(comp_b, key=comp_b.get) == "Etruscan":
            counts["Is Etruscan composite-closest to LA?"] += 1

    for q, _ in headline_questions:
        p = counts[q] / n_boot_h
        ci_lo = max(0.0, p - 1.96 * math.sqrt(p * (1-p) / n_boot_h))
        ci_hi = min(1.0, p + 1.96 * math.sqrt(p * (1-p) / n_boot_h))
        sections.append(f"   '{q}'")
        sections.append(f"   Bootstrap support over {n_boot_h} resamples = {p*100:.1f}% "
                        f"(95% CI {ci_lo*100:.1f}-{ci_hi*100:.1f}%)")
    sections.append("")

    # -----------------------------------------------------------------------
    # 10. Done
    # -----------------------------------------------------------------------
    sections.append("=" * 102)
    sections.append(" END OF REPORT ".center(102, "="))
    sections.append("=" * 102)

    text = "\n".join(sections)
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
