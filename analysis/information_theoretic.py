"""
INFORMATION-THEORETIC VALIDATION OF LINEAR A LANGUAGE-FAMILY CLASSIFICATION
==========================================================================

Round 22 (analysis/ml_family_classifier.py) compared Linear A to ten
reference languages on a 28-dimensional phonotactic feature vector and
reported the top-3 cosine neighbours as

    1) Eteocretan    2) Mycenaean_Greek    3) Etruscan      [scaled-Euclidean]
    1) Eteocretan    2) Mycenaean_Greek    3) Sumerian      [cosine]

The bootstrap rank-1 winner was Lemnian (cos) / Eteocretan (euc).

This script provides an INDEPENDENT, vocabulary-free, information-theoretic
re-test that does not rely on hand-picked feature engineering.  Instead,
each corpus is treated as a stream of phonemic characters and we compute
divergences directly between the empirical distributions of:

    1)  bigram        (P(c_i, c_{i+1}))
    2)  trigram       (P(c_i, c_{i+1}, c_{i+2}))
    3)  word-length   (P(L=k))
    4)  initial-syllable / initial-CV  (P(first 2 chars))

Distance / divergence measures used (all symmetric where stated):

    A) KL divergence            -- non-symmetric: D_KL(LinA || X)
    B) Jensen-Shannon divergence -- symmetric, bounded in [0,1] when log2
    C) Mutual information        -- I(c_i ; c_{i+1}) inside each corpus,
                                    then |I_LinA - I_X| as the comparison
    D) Lempel-Ziv complexity     -- compression-similarity:
                                       NCD(A,B) = (LZ(AB) - min(LZ(A),LZ(B)))
                                                  / max(LZ(A),LZ(B))
    E) Trigram cross-entropy     -- H_X(LinA) = -1/N sum log2 P_X(c_i|c_{i-2}c_{i-1})
                                    with Laplace smoothing.

Cross-validation: we then compare the ranking each method produces against
the Round-22 top-3.  Where the rankings AGREE the Round-22 result is robust;
where they disagree, the disagreement is itself a finding.

Output: information_theoretic_results.txt

Reference for the methods (consulted via WebSearch):
    -- Cilibrasi & Vitanyi, 'Clustering by Compression' (2005)  [NCD]
    -- Lempel & Ziv, IEEE Trans Inf Th 22(1), 1976              [LZ]
    -- Lin, IEEE Trans Inf Th 37(1), 1991                       [JSD]
    -- Cover & Thomas, 'Elements of Information Theory' (2006)  [KL, MI]
"""

from __future__ import annotations

import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial.distance import jensenshannon
from scipy.stats import entropy as scipy_entropy

# ---------------------------------------------------------------------------
# Encoding
# ---------------------------------------------------------------------------
if sys.stdout.encoding is None or sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CORPUS_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUT_PATH    = Path("E:/OneDrive/Coding/LinA/analysis/information_theoretic_results.txt")

RNG_SEED = 20260427
np.random.seed(RNG_SEED)

# ---------------------------------------------------------------------------
# Reference corpora -- copied verbatim from analysis/ml_family_classifier.py
# so that every corpus this script processes is the SAME corpus that Round 22
# saw, modulo the normalisation step (which is also identical).  Comments
# from the original are retained for citation provenance.
# ---------------------------------------------------------------------------

ETRUSCAN_RAW = """
mi velthur mini muluvanice laris turce larthia spurieis eca sren
tinia uni menerva turan satre fufluns selvans aita larunchus vetis
aisar aiser flere fleres flereshua cepen netsvis
apa ati clan clenar sec seci puia ruva nefts nepos papa teta lautun lautni
zilath zilachnu zilac marunuch purth camthi maru eisnevc parnich
tular tularu spur spural avil tiu tiur cel cela celu athre zusleva
mutana muthsi pruchum culichna thur olpe thefariei vetisl calusna
caresri huslne zichunce zichu zichri zichri
tur turce turu muluc mulvanice mulu muluvanece
lup lupu lupuce lupuce lupche
zal ci thu huth mach sa semph cezp nurph sar sealchls cealchl huthsar
sranve ciem zathrum alpan faunish faunu faunius
nac nacnva nanumus naper nefts
heche hechsce hudzce
spural mechl spurana thezince thezinsce thezinthas
suthi suthith suthina suthinas
hathrial lautni lautnita luthcva lautcva
velus larthal thurasal larisal cneusinasi titasi fuluniasi puiasi clensi
penthna penthnas penthnasi aulesi aulesal larcesi aulesl
acnzna acnanas acnanasa acnanasa suthinasi tesis tesinas
sunai sunisva sunisnal
tirisal tirisal tinusal tinstuial
cathsc cathsi cath cehen cenu cehenu
velthurus velthuri velthure velthuresi velus velusi
larthias larthial larthiala uchsi uchsia uchtavesi
nemce nemce nemnisce nemtinisce
pavatarchies perpri puinachr cena ceialc
vinum vina vinac pulumchva pulumcva
sansl thesan thansinas thesanch
trutnuth trutn trutnvt trutnan trutnvs trutnachr
alpan alpnu alpanu alpananc purth purtsva
eisnev eisnevc eisnevce eisnevci eisnevcve
aulexima aukeles aukelus aukelusi
zichri zichu zichri zichuche
celu celun celuth celucchia celuntas
alnzna hetrnu hetran hetrne
arze arzia arzias arcasa arcetiase arntas
svalce svalasi svalas svalasi
canve canvese canvesanu
sacni sacnicn sacnisa sacniva sacnital sacnitla sacnisle
hathrthi hathrthisa hathrisa
thui thuve thu thuvesa
mulvanike mulvenake mulvenake vatieche vatiechesi
nortia nortial nortiale nortiales
menrva menrvas menrvasi menerval menervalne
luvce luvcene luvcenes lauchme lauchmes lauchum
acnaina acnanasa acnanasia apana apanas apiana apiar
clenar clenaras clenarasi clenarasie clensi clensla
etera eteras eterau eterve eterisa eteri
sval sveleri svalasi svalas svalen svalthas
tenine tenve tenu tensa tensu tenuve tenusa tenvis tenve
velthi velthite velthina velthinas velthinal velthinas
"""

LEMNIAN_RAW = """
holaies naphoth ziazi maras mav sialchvis sivai aviz evisho
seronaith sivai aker tavarzio sialchvis zeronai morinail akerwis
holaiesi phokiasiale zeronaith evisthu sialchvei sivai
aviz evis marasi maras tauarzio holaie
hulaieseronaith zeronaith vanalasial
tavarzi morinail siales siales
phukiasiale phukiasiale phokiasiale phokiasial
sivai sivai sialchvis evis evis
ker kerithe akerthe akerihe
marasial marasialis zonthia
aviz evis avis avisos sivas
aker wavis evis evishu evistho
seronai ziazi sialchveis
evistho evisto evistos evistu
naphoth naphothe naphothith nepis nepets
kar karth kartha sialchveiz sivaiz
pokiasial puiasial pokiasiale pokiasiali
mav maf zimath zimai zimaith
velanit velanial velaniasial velanai
"""

HITTITE_RAW = """
labarna tabarna tawananna hassu hassus hassusra hantezziyas hassawas
utne utnes utneshi utneshas antuhsas antuhsasha pedan pedasha
estu estun estas estuen essir issir epta eppir eppun
pai pier pais piskatta pihhun pahhun peter peskatta
halzai halzais halzatta halzais halzawan halziya
tekri tekrin tekrus tekrus tekrusha
ishas ishassha ishasha ishassari ishashas
antuhsa antuhses antuhsan antuhsas antuhsashi
siunas siunashi siunit siunit siuni siunis
halhaltumari halhaltumaris halpatta halpatar halugatalla
nu natta namma nasma nasmata
kuit kuitka kuis kuissa kuissi kuis kuin
nepish nepes nepesha tekan taknash taknashi dagan dagans
purusha perunan peran peranna perna parna parnassi
sipanti sipantes sipanteshu sipant sipantun
tuppi tuppiya tuppiyas tuppiyashu tuppiyazi
nu-mu nu-kan nu-shi nu-smash
sallas sallaes sallaesh ura uras uras walwi walwin
piran appan awan katti katta
zik zikka ziggahha zikkan zikkas
kinun kinuna kinun-a kinun-pat
ehu ehu eshi eshur eshutta eshu-wan
parkui parkuis parkuinun parkuyadu
iyakka iyakkan iyannes iyannanni
lala lalas lalaesh lalaeshu
dannatta dannattahha dannattatar
annash annasha annashsha annashshi
tarhun tarhunnas tarhunnashi tarhunni tarhu
wash washta washtais washtes washtatten washtant
salli sallis sallin sallis
inna innashi innashi innazi
walh walhta walhhir walheskez walhanna walhuwar
ishiul ishiulan ishiuli ishiulanna
"""

HURRIAN_RAW = """
suwale nirb nirbni nirbnin nirbnsh nirbnshe nirbnsha
ewri ewrni ewrnish ewrnishe ewrnnne
omini ominni ominnish ominnishe ominashi
endan endani endanne endannesh
attai attainish attaine attainne
nera nerash neranne neranna
tapsa tapshanne tapshanna tapshuh tapshushi
fuira fuirni fuirnishe fuirne fuirneshe
ashshe ashshi ashshe ashshaniwe ashshannu
karuwer karuwere karuweranni karuwerannin karuwerannesh
tan tanta tanukne tanukneshe tanushkatta
keldi keldesha keldinne keldinneshe
uwena uwenne uwenninne uwenninnesh
purli purlinne purlinnene purlinnnsh
shulmi shulmin shulmine shulminne shulmil
shullu shullun shulluhh shulluhhi shulluhhe
huras huraszza huraszaye hurashaya
firadi firadinne firadinneshe firadishshin
tadu tadugi tadugina tadugina tadugan
tiwe tiweshe tiweshunna tiwenne tiwennna
shittai shittaine shittainnesh shittainne
puhuhna puhuhnsh puhuhnshe puhuhna-shshe
ag agushshe agushshenne agushshennunne
tush tushshe tushshenne tushshennae
ashti ashtinne ashtinneshe ashtinneshshin
sin sineshi sineshna sinerr sinerre
irnuhushi irnuhushinne irnuhushinneshe
tarmana tarmanne tarmanneshe tarmanneshshin
shinha shinhaanne shinhaannesh
firi firinne firinnene firinneshe
alai alashshe alashshenne alashshennne
ebri ebrni ebrnish ebrnishe ebrne
pashshi pashsini pashsinni pashsinnishin
tahe tahaneshi tahaneshe tahaneshshin
muzi muzine muzinesh muzineshshin
ardi ardine ardinesh ardineshshin
fuma fumazh fumazhene fumazhenesh
nunishi nunishishe nunishne nunishnne
pashsha pashshanne pashshannesh pashshannaneshsh
"""

MYCENAEAN_RAW = """
wanaka wanakate wanakateronton anaks anakos
basileus basileuon basileutaton pasireu paisireu
qasireu qasireuo
teo teoi teoio tuo tuoio duwoio
doeros doero doeroi doerai
ijerus iereus ijereus ijereia ijereiai
akero akeros akeroi
toqe tona tono tokoso
pemo pemoi pemati
kiritai kirito kiritoia kiritoio
ponikeia ponikijo ponikijos
ophelis ophelo ophelomena
papurei papurjo papuros
onos onon onoi onate
hekwe hekwenos hekwono hekwesi
pote potnia potnias potniai
hippos ijipo ijipatos ijipos
meli mela melitos melitoos
aja ajas ajasi ajas
gunaikes gunai gunaikon
koura kouros kourotoi kourotokoi
damos damotes damokoros
amphe amphiin amphides
aratua arato aratoi
pharmakon pharmaka pharmakoi
geron gerontes gerontios
xenos xenia xenion
logos logoi logon
aner andros andri andre
zoon zoa zoia
demos demou demoi
nomos nomou nomoi
arkhon arkhontes arkhosin
agathos agathoi agathon
pharsalos pharsaloi pharsalois
kretos kreteios kretikon
sphagion sphagia sphagios
theaino theainos theainomai
despotis despotai
machairos machairas machairai
qoukoro qoukoroi qoukorois
sitochoroi sitochoros
phylakes phylakai phylakois
"""

SUMERIAN_RAW = """
lugal lugalanna lugalla lugalra lugale lugalene
en ensi ensigal ensikengi ensikiengi
dumu dumuna dumumes dumuni dumumu
ud uda udam udaka udane udanesh
sukkal sukkalmah sukkalla sukkalra
dingir dingirre dingirene dingirgal
ama amamu amane amaugu amaugula
kur kurkur kurkurra kurkurre kurkuranna
kalam kalame kalamta kalaman kalamakam
uru urugal uruda urukug urugal
e edub eduba edubba edubbak edubbakam
kug kugga kugta kugsig kugmesh
gar garra garmes gargari gargara
gir-gal girra girre girta
ki kikur kikia kiginir kigim
nu nudima nudimud nutuku nutukunu
zi zida zigal zigalle
an anki anedin anebar anubdanki
ninda nindaba nindabi nindabbe
bur burta burta-na burru
tug tugga tugge tugmes
gal galgala galla gallu gallam
me mek men mena menene
sa samen sagu sagaanna
siki sikimu sikin sikiana
kunga kungamesh kungamesh
bal bala balatim balta balasug
dun dundun dundunna
pad padda paddane padre
sha sha3 sha3mu sha3an sha3ane
ensim ensimi ensimah ensimada
ninib ninib-anna ninib-eshe
udu uduhi udutum uduuba udushi
amar amara amarra amarku amargi
ninrugu ninrugula ninrugun
igigi igigige igigigene
zulzul zulzulsigi zuluzul
erin erinmu erini erinana
kenag kenaga kenagna
saggin saggina sagginku
im imma immana immari
gish gishri gishbar gishban
gan ganba gankud ganma gangar gankur
udug udugga udugge udughul
enim enima enim-mu enim-mah
"""

# ---------------------------------------------------------------------------
# Linear A conversion -- IDENTICAL to ml_family_classifier.py
# ---------------------------------------------------------------------------
SYLLABLE_MAP = {
    "A": "a",  "E": "e",  "I": "i",  "O": "o",  "U": "u",
    "DA": "da","DE": "de","DI": "di","DO": "do","DU": "du",
    "JA": "ya","JE": "ye","JO": "yo",
    "KA": "ka","KE": "ke","KI": "ki","KO": "ko","KU": "ku",
    "MA": "ma","ME": "me","MI": "mi","MO": "mo","MU": "mu",
    "NA": "na","NE": "ne","NI": "ni","NO": "no","NU": "nu",
    "PA": "pa","PE": "pe","PI": "pi","PO": "po","PU": "pu",
    "QA": "ka","QE": "ke","QI": "ki","QO": "ko",
    "RA": "ra","RE": "re","RI": "ri","RO": "ro","RU": "ru",
    "SA": "sa","SE": "se","SI": "si","SO": "so","SU": "su",
    "TA": "ta","TE": "te","TI": "ti","TO": "to","TU": "tu",
    "WA": "wa","WE": "we","WI": "wi","WO": "wo",
    "ZA": "za","ZE": "ze","ZO": "zo",
    "AU": "au",
    "NWA": "nwa","TWE": "twe","TWO": "two","DWO": "dwo",
    "PA2": "pa","PA3": "pa","PU2": "pu","RA2": "ra","RA3": "ra","TA2": "ta",
    "PA₂": "pa","PA₃": "pa","PU₂": "pu",
    "RA₂": "ra","RA₃": "ra","TA₂": "ta",
}
LOGOGRAMS = {
    "GRA","OLE","VIN","CYP","OLIV","VIR","OVIS","CAP","BOS","SUS","TELA",
    "GAL","AROM","HIDE","VAS","FIC","LANA","AES","AUR","ARG","COR","HORD",
    "LUNA","SOL","EQU","PYC","L","NI",
}
NUMBER_RE = re.compile(r"^[0-9./]+$")
STAR_RE   = re.compile(r"^\*\d+")


def syllable_to_phonemic(syl: str):
    if not syl:
        return None
    s = syl.strip().upper()
    if s in LOGOGRAMS:
        return None
    if STAR_RE.match(s):
        return None
    if s in SYLLABLE_MAP:
        return SYLLABLE_MAP[s]
    for sub, repl in [("₂","2"), ("₃","3"), ("₄","4"),
                      ("₅","5"), ("₀","0"), ("₁","1"),
                      ("₆","6"), ("₇","7"), ("₈","8"), ("₉","9")]:
        s = s.replace(sub, repl)
    if s in SYLLABLE_MAP:
        return SYLLABLE_MAP[s]
    return None


def linear_a_word_to_phonemic(token: str):
    if not token:
        return None
    t = token.strip()
    if t in ("\n", "|", ""):
        return None
    if NUMBER_RE.match(t):
        return None
    parts = t.split("-")
    out_parts = []
    for p in parts:
        phon = syllable_to_phonemic(p)
        if phon is not None:
            out_parts.append(phon)
    if not out_parts:
        return None
    word = "".join(out_parts).lower()
    if len(word) < 2:
        return None
    return word


def load_linear_a_phonemic():
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    words = []
    for _name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            phon = linear_a_word_to_phonemic(w)
            if phon is not None:
                words.append(phon)
    return words


# ---------------------------------------------------------------------------
# Reference-corpus normalisation -- IDENTICAL to ml_family_classifier.py
# ---------------------------------------------------------------------------
DIGRAPH_PATTERNS = [
    (re.compile(r"sh"),  "s"),
    (re.compile(r"kh"),  "k"),
    (re.compile(r"ch"),  "k"),
    (re.compile(r"th"),  "t"),
    (re.compile(r"dh"),  "t"),
    (re.compile(r"ph"),  "p"),
    (re.compile(r"bh"),  "p"),
    (re.compile(r"ts"),  "z"),
    (re.compile(r"tz"),  "z"),
    (re.compile(r"dj"),  "z"),
    (re.compile(r"dz"),  "z"),
]
SINGLE_CHAR_MAP = {
    "c": "k", "q": "k", "x": "k", "v": "w", "f": "p", "j": "y",
}


def normalize_word(word: str) -> str:
    w = word.lower().strip()
    w = re.sub(r"[^a-z]+", "", w)
    for rx, repl in DIGRAPH_PATTERNS:
        w = rx.sub(repl, w)
    w = "".join(SINGLE_CHAR_MAP.get(ch, ch) for ch in w)
    return w


def parse_raw_corpus(raw: str) -> list:
    out = []
    for tok in raw.split():
        nw = normalize_word(tok)
        if len(nw) < 2:
            continue
        out.append(nw)
    return out


# ---------------------------------------------------------------------------
# Distribution extractors
# ---------------------------------------------------------------------------
ALPHA = "abcdefghijklmnopqrstuvwxyz"
ALPHA_SET = set(ALPHA)


def char_stream(words):
    """Concatenate words, separated by a single space ' ' so that bigrams
    don't span word boundaries unless the joiner is also tracked.  We use
    'word_start' and 'word_end' as boundary markers ('^', '$') so the
    distribution captures word-edge structure as well as internal."""
    return [w for w in words if w]


def bigram_dist(words, with_boundaries=True):
    """Return a dict mapping (c1,c2) -> count for all character bigrams."""
    counts = Counter()
    for w in words:
        if with_boundaries:
            seq = "^" + w + "$"
        else:
            seq = w
        for i in range(len(seq) - 1):
            counts[(seq[i], seq[i+1])] += 1
    return counts


def trigram_dist(words, with_boundaries=True):
    counts = Counter()
    for w in words:
        if with_boundaries:
            seq = "^^" + w + "$$"
        else:
            seq = w
        for i in range(len(seq) - 2):
            counts[(seq[i], seq[i+1], seq[i+2])] += 1
    return counts


def length_dist(words, max_len=15):
    counts = Counter()
    for w in words:
        L = min(len(w), max_len)
        counts[L] += 1
    return counts


def initial_syllable_dist(words):
    """First two characters of each word (CV initial position)."""
    counts = Counter()
    for w in words:
        if len(w) >= 2:
            counts[w[:2]] += 1
        elif len(w) == 1:
            counts[w + "_"] += 1
    return counts


def to_aligned_probs(counts_a, counts_b, smoothing=1e-9):
    """Take two Counters and return numpy arrays p, q over the union of
    keys, with Laplace-style smoothing so that no entry is zero (KL/JSD
    require strict positivity)."""
    keys = sorted(set(counts_a.keys()) | set(counts_b.keys()))
    pa = np.array([counts_a.get(k, 0) for k in keys], dtype=float)
    pb = np.array([counts_b.get(k, 0) for k in keys], dtype=float)
    pa = pa + smoothing
    pb = pb + smoothing
    pa = pa / pa.sum()
    pb = pb / pb.sum()
    return pa, pb, keys


# ---------------------------------------------------------------------------
# (1) KL divergence ; (2) Jensen-Shannon divergence
# ---------------------------------------------------------------------------
def kl_divergence(p, q):
    """D_KL(p || q) in bits."""
    return float(scipy_entropy(p, q, base=2))


def js_divergence(p, q):
    """Jensen-Shannon divergence in bits, symmetric, in [0,1].
       scipy returns sqrt(JSD), so square to recover the divergence value."""
    d = jensenshannon(p, q, base=2)
    return float(d * d)


# ---------------------------------------------------------------------------
# (3) Mutual information of adjacent characters
# ---------------------------------------------------------------------------
def mutual_information_adjacent(words):
    """I(X_i ; X_{i+1}) for adjacent characters within words."""
    bg = bigram_dist(words, with_boundaries=False)
    if not bg:
        return 0.0
    total = sum(bg.values())
    px = Counter()
    py = Counter()
    for (a, b), n in bg.items():
        px[a] += n
        py[b] += n
    I = 0.0
    for (a, b), n in bg.items():
        p_ab = n / total
        p_a  = px[a] / total
        p_b  = py[b] / total
        if p_ab > 0 and p_a > 0 and p_b > 0:
            I += p_ab * math.log2(p_ab / (p_a * p_b))
    return I


# ---------------------------------------------------------------------------
# (4) Lempel-Ziv complexity / NCD
# ---------------------------------------------------------------------------
def lempel_ziv_complexity(s: str) -> int:
    """LZ76 production complexity: the number of phrases produced by the
    Lempel-Ziv 1976 'production complexity' parsing.

    Parsing rule (Lempel & Ziv 1976; Kaspar & Schuster 1987): start with
    phrase #1 = s[0].  At each step the next phrase is the shortest
    prefix of the remaining suffix that does NOT appear as a substring
    of the already-parsed portion (i.e. of s[0 : pos] PLUS the phrase
    being built up to but not including its last symbol).

    Equivalently: at position pos with current phrase length L, look for
    s[pos : pos+L] inside s[0 : pos+L-1].  If found, extend (L += 1).
    If not, emit a phrase of length L and advance pos by L."""
    n = len(s)
    if n == 0:
        return 0
    if n == 1:
        return 1
    c = 1          # we always emit s[0] as the first phrase
    pos = 1        # next-phrase start
    L = 1          # current candidate phrase length
    while pos + L <= n:
        candidate = s[pos : pos + L]
        # Search for the candidate in the parsed prefix (overlapping the
        # candidate by at most L-1 characters is allowed because LZ76
        # productions may overlap their reproductions).
        if candidate in s[0 : pos + L - 1]:
            L += 1
        else:
            # No match - emit a phrase of length L
            c += 1
            pos += L
            L = 1
    if pos < n:
        # tail symbols form one final phrase even if matched
        c += 1
    return c


def lz_corpus_string(words, sep="|") -> str:
    """Concatenate words with a non-alphabet separator so that LZ doesn't
    collapse word boundaries into spurious patterns."""
    return sep.join(words)


def ncd_lz(s_a: str, s_b: str) -> float:
    """Normalised Compression Distance using LZ76 complexity:
       NCD(A,B) = (LZ(AB) - min(LZ(A), LZ(B))) / max(LZ(A), LZ(B))
       Lower = more shared structure = more similar."""
    lz_a  = lempel_ziv_complexity(s_a)
    lz_b  = lempel_ziv_complexity(s_b)
    lz_ab = lempel_ziv_complexity(s_a + "#" + s_b)
    if max(lz_a, lz_b) == 0:
        return 0.0
    return (lz_ab - min(lz_a, lz_b)) / max(lz_a, lz_b)


# ---------------------------------------------------------------------------
# (5) Trigram cross-entropy
# ---------------------------------------------------------------------------
def build_trigram_model(words, vocab):
    """Return a dict (c1,c2) -> dict c3 -> P(c3 | c1,c2) with add-1 smoothing
    over the supplied character vocab.  Boundaries are ^ and $."""
    bigram_counts = defaultdict(Counter)
    for w in words:
        seq = "^^" + w + "$$"
        for i in range(len(seq) - 2):
            bigram_counts[(seq[i], seq[i+1])][seq[i+2]] += 1
    V = len(vocab)
    model = {}
    for ctx, ctr in bigram_counts.items():
        total = sum(ctr.values()) + V
        model[ctx] = {c: (ctr.get(c, 0) + 1) / total for c in vocab}
    return model, V


def cross_entropy_under(model, V, target_words):
    """Average bits per character of target_words under the supplied trigram
    model.  Unseen contexts get a uniform 1/V back-off."""
    total_logp = 0.0
    total_n = 0
    for w in target_words:
        seq = "^^" + w + "$$"
        for i in range(len(seq) - 2):
            ctx = (seq[i], seq[i+1])
            c3  = seq[i+2]
            if ctx in model:
                p = model[ctx].get(c3, 1.0 / V)
            else:
                p = 1.0 / V
            total_logp += -math.log2(p)
            total_n += 1
    return total_logp / max(1, total_n)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------
def rank_table(label, scores_dict, ascending=True, fmt="{:.4f}"):
    """Return a list of formatted lines describing ranks."""
    items = sorted(scores_dict.items(), key=lambda kv: kv[1], reverse=not ascending)
    lines = [f"  Rank Language          {label}"]
    lines.append("  ---- ----------------  ---------")
    for i, (lang, val) in enumerate(items, 1):
        lines.append(f"  {i:>4} {lang:<16}  " + fmt.format(val))
    return lines


def kendall_tau(rank_a, rank_b):
    """Kendall's tau-b correlation between two rankings (lists of language
    names in rank order).  +1 = identical, -1 = reversed, 0 = independent."""
    keys = sorted(set(rank_a) & set(rank_b))
    if len(keys) < 2:
        return 0.0
    pos_a = {k: rank_a.index(k) for k in keys}
    pos_b = {k: rank_b.index(k) for k in keys}
    concordant = 0
    discordant = 0
    for i in range(len(keys)):
        for j in range(i+1, len(keys)):
            ki, kj = keys[i], keys[j]
            sa = np.sign(pos_a[ki] - pos_a[kj])
            sb = np.sign(pos_b[ki] - pos_b[kj])
            if sa == sb:
                concordant += 1
            elif sa == -sb:
                discordant += 1
    n = concordant + discordant
    if n == 0:
        return 0.0
    return (concordant - discordant) / n


def main():
    out_lines = []
    def w(line=""):
        out_lines.append(line)

    w("=" * 80)
    w("INFORMATION-THEORETIC VALIDATION OF LINEAR A LANGUAGE-FAMILY HYPOTHESES")
    w("=" * 80)
    w("")
    w("Independent re-test of Round 22 (ml_family_classifier.py).")
    w("Methods: KL divergence, Jensen-Shannon divergence, mutual information,")
    w("Lempel-Ziv normalised compression distance, trigram cross-entropy.")
    w("Every method operates on the same normalised phonemic corpora that")
    w("Round 22 used, so any disagreement is due to the SCORING METRIC,")
    w("not the input data.")
    w("")

    # --- Load corpora -----------------------------------------------------
    lin_a = load_linear_a_phonemic()
    refs = {
        "Etruscan":         parse_raw_corpus(ETRUSCAN_RAW),
        "Lemnian":          parse_raw_corpus(LEMNIAN_RAW),
        "Hittite":          parse_raw_corpus(HITTITE_RAW),
        "Hurrian":          parse_raw_corpus(HURRIAN_RAW),
        "Mycenaean_Greek":  parse_raw_corpus(MYCENAEAN_RAW),
        "Sumerian":         parse_raw_corpus(SUMERIAN_RAW),
    }
    lang_order = list(refs.keys())

    w(f"Corpus sizes (words / characters):")
    w(f"  {'Language':<16}  {'#Words':>7}  {'#Chars':>7}")
    w(f"  {'-'*16}  {'-'*7}  {'-'*7}")
    w(f"  {'Linear_A':<16}  {len(lin_a):>7}  {sum(len(w) for w in lin_a):>7}")
    for lg in lang_order:
        ws_ = refs[lg]
        w(f"  {lg:<16}  {len(ws_):>7}  {sum(len(x) for x in ws_):>7}")
    w("")

    # --- (1, 2) KL & JSD on four distributions ---------------------------
    distributions = [
        ("Bigram",            lambda ws_: bigram_dist(ws_, with_boundaries=True)),
        ("Trigram",           lambda ws_: trigram_dist(ws_, with_boundaries=True)),
        ("WordLength",        lambda ws_: length_dist(ws_)),
        ("InitialSyllable",   lambda ws_: initial_syllable_dist(ws_)),
    ]

    kl_summary = {dname: {} for dname, _ in distributions}
    js_summary = {dname: {} for dname, _ in distributions}

    for dname, dfn in distributions:
        w("=" * 80)
        w(f"DISTRIBUTION: {dname}")
        w("=" * 80)
        w("")
        d_a = dfn(lin_a)
        for lg in lang_order:
            d_b = dfn(refs[lg])
            p, q, _ = to_aligned_probs(d_a, d_b)
            kl = kl_divergence(p, q)
            js = js_divergence(p, q)
            kl_summary[dname][lg] = kl
            js_summary[dname][lg] = js

        w("  KL divergence  D(LinearA || X)  in bits  (lower = LinearA is")
        w("  better explained as a sample of X):")
        for line in rank_table("D_KL", kl_summary[dname], ascending=True,
                               fmt="{:8.4f}"):
            w(line)
        w("")
        w("  Jensen-Shannon divergence (symmetric, in [0,1]):")
        for line in rank_table("JSD ", js_summary[dname], ascending=True,
                               fmt="{:8.4f}"):
            w(line)
        w("")

    # --- (3) Mutual information ------------------------------------------
    w("=" * 80)
    w("MUTUAL INFORMATION I(c_i ; c_{i+1}) within each corpus")
    w("=" * 80)
    w("")
    w("Higher MI = stronger phonotactic constraints on adjacent characters.")
    w("Comparison metric: |MI_LinA - MI_X|.  Languages with similar")
    w("phonotactic constraint strength get a low score.")
    w("")
    mi_lin = mutual_information_adjacent(lin_a)
    mi_diffs = {}
    mi_self = {"Linear_A": mi_lin}
    for lg in lang_order:
        mi_lg = mutual_information_adjacent(refs[lg])
        mi_self[lg] = mi_lg
        mi_diffs[lg] = abs(mi_lin - mi_lg)

    w(f"  Mutual-information per language (bits):")
    w(f"  {'Language':<16}  {'I (bits)':>10}")
    w(f"  {'-'*16}  {'-'*10}")
    for lg, v in sorted(mi_self.items(), key=lambda kv: -kv[1]):
        w(f"  {lg:<16}  {v:>10.4f}")
    w("")
    w("  |MI_LinA - MI_X| ranking (lower = more similar phonotactic strength):")
    for line in rank_table("|delta_I|", mi_diffs, ascending=True, fmt="{:8.4f}"):
        w(line)
    w("")

    # --- (4) Lempel-Ziv NCD ----------------------------------------------
    w("=" * 80)
    w("LEMPEL-ZIV NORMALISED COMPRESSION DISTANCE")
    w("=" * 80)
    w("")
    w("NCD(A,B) = (LZ(AB) - min(LZ(A), LZ(B))) / max(LZ(A), LZ(B))")
    w("Lower NCD = more shared substrings = closer relation.")
    w("")
    s_lin = lz_corpus_string(lin_a)
    ncd_scores = {}
    for lg in lang_order:
        s_lg = lz_corpus_string(refs[lg])
        ncd_scores[lg] = ncd_lz(s_lin, s_lg)

    for line in rank_table("NCD", ncd_scores, ascending=True, fmt="{:8.4f}"):
        w(line)
    w("")
    w(f"  Diagnostic LZ complexities:")
    w(f"  Linear_A LZ-complexity = {lempel_ziv_complexity(s_lin):>6}")
    for lg in lang_order:
        s_lg = lz_corpus_string(refs[lg])
        w(f"  {lg:<16} LZ-complexity = {lempel_ziv_complexity(s_lg):>6}")
    w("")

    # --- (5) Trigram cross-entropy ---------------------------------------
    w("=" * 80)
    w("TRIGRAM CROSS-ENTROPY  H_X(LinearA)  (bits/char, lower = better fit)")
    w("=" * 80)
    w("")
    w("For each comparison language X, train a trigram model on X (with")
    w("Laplace add-1 smoothing) and score Linear A under it.  The model")
    w("with the LOWEST cross-entropy is the language whose phonotactics")
    w("best PREDICT Linear A's character sequences.")
    w("")

    # Vocabulary: union of all observed letters across all corpora plus
    # the boundary tokens.
    vocab_chars = set()
    for ws_ in [lin_a] + list(refs.values()):
        for word in ws_:
            for ch in word:
                vocab_chars.add(ch)
    vocab_chars |= {"^", "$"}
    vocab_list = sorted(vocab_chars)

    ce_scores = {}
    for lg in lang_order:
        model, V = build_trigram_model(refs[lg], vocab_list)
        ce_scores[lg] = cross_entropy_under(model, V, lin_a)

    for line in rank_table("H_X(LinA)", ce_scores, ascending=True, fmt="{:8.4f}"):
        w(line)
    w("")

    # Self-cross-entropy of LinA gives a baseline (irreducible noise floor).
    self_model, V_self = build_trigram_model(lin_a, vocab_list)
    self_ce = cross_entropy_under(self_model, V_self, lin_a)
    w(f"  Self cross-entropy of Linear A (training on itself): {self_ce:.4f} bits/char")
    w(f"  -- the gap between H_self and H_X is the price the X model pays")
    w(f"     to describe Linear A.")
    w("")

    # --- (6) Aggregate / consensus ranking -------------------------------
    w("=" * 80)
    w("CONSENSUS RANKING ACROSS ALL INFORMATION-THEORETIC METRICS")
    w("=" * 80)
    w("")

    metric_rankings = {
        "KL_Bigram":      sorted(kl_summary["Bigram"].items(), key=lambda kv: kv[1]),
        "KL_Trigram":     sorted(kl_summary["Trigram"].items(), key=lambda kv: kv[1]),
        "KL_WordLength":  sorted(kl_summary["WordLength"].items(), key=lambda kv: kv[1]),
        "KL_InitSyll":    sorted(kl_summary["InitialSyllable"].items(), key=lambda kv: kv[1]),
        "JSD_Bigram":     sorted(js_summary["Bigram"].items(), key=lambda kv: kv[1]),
        "JSD_Trigram":    sorted(js_summary["Trigram"].items(), key=lambda kv: kv[1]),
        "JSD_WordLength": sorted(js_summary["WordLength"].items(), key=lambda kv: kv[1]),
        "JSD_InitSyll":   sorted(js_summary["InitialSyllable"].items(), key=lambda kv: kv[1]),
        "MI_diff":        sorted(mi_diffs.items(), key=lambda kv: kv[1]),
        "LZ_NCD":         sorted(ncd_scores.items(), key=lambda kv: kv[1]),
        "Trigram_CE":     sorted(ce_scores.items(), key=lambda kv: kv[1]),
    }

    # Borda-style mean rank
    rank_sums = defaultdict(list)
    for mname, ranking in metric_rankings.items():
        for pos, (lg, _v) in enumerate(ranking, 1):
            rank_sums[lg].append(pos)
    mean_rank = {lg: float(np.mean(positions)) for lg, positions in rank_sums.items()}

    w("  Per-metric top-3 nearest-neighbour to Linear A:")
    w("  ----------------------------------------------------------------")
    w(f"  {'Metric':<16}  {'#1':<16}  {'#2':<16}  {'#3':<16}")
    w(f"  {'-'*16}  {'-'*16}  {'-'*16}  {'-'*16}")
    for mname, ranking in metric_rankings.items():
        top3 = [lg for lg, _ in ranking[:3]]
        while len(top3) < 3:
            top3.append("-")
        w(f"  {mname:<16}  {top3[0]:<16}  {top3[1]:<16}  {top3[2]:<16}")
    w("")

    w("  Consensus mean rank (lower = more consistently close to Linear A):")
    for lg, mr in sorted(mean_rank.items(), key=lambda kv: kv[1]):
        positions = sorted(rank_sums[lg])
        w(f"  {lg:<16}  mean_rank = {mr:5.2f}   "
          f"positions = {positions}")
    w("")

    # --- (7) Cross-validation against Round 22 ---------------------------
    w("=" * 80)
    w("CROSS-VALIDATION AGAINST ROUND 22 (ML CLASSIFIER)")
    w("=" * 80)
    w("")
    # Round 22 reference rankings (derived from
    #   analysis/ml_family_classifier_results.txt , TABLE 2 & TABLE 6).
    # We restrict to languages this script also evaluated.
    round22_cos_full = [
        "Eteocretan", "Mycenaean_Greek", "Sumerian", "Lemnian", "Ugaritic",
        "Egyptian", "Etruscan", "Luwian", "Hittite", "Hurrian",
    ]
    round22_euc_full = [
        "Eteocretan", "Mycenaean_Greek", "Etruscan", "Sumerian", "Lemnian",
        "Ugaritic", "Egyptian", "Hittite", "Luwian", "Hurrian",
    ]
    round22_cos = [lg for lg in round22_cos_full if lg in lang_order]
    round22_euc = [lg for lg in round22_euc_full if lg in lang_order]

    w("  Round 22 cosine ranking (restricted to languages tested here):")
    w("    " + " > ".join(round22_cos))
    w("")
    w("  Round 22 scaled-Euclidean ranking (same restriction):")
    w("    " + " > ".join(round22_euc))
    w("")

    info_consensus = sorted(mean_rank.items(), key=lambda kv: kv[1])
    info_consensus_order = [lg for lg, _ in info_consensus]
    w("  Information-theoretic consensus ranking:")
    w("    " + " > ".join(info_consensus_order))
    w("")

    # Kendall tau against each Round 22 ranking
    tau_cos = kendall_tau(info_consensus_order, round22_cos)
    tau_euc = kendall_tau(info_consensus_order, round22_euc)
    w(f"  Kendall's tau vs Round-22 cosine    : {tau_cos:+.3f}")
    w(f"  Kendall's tau vs Round-22 Euclidean : {tau_euc:+.3f}")
    w("    (+1 = identical ranking, 0 = independent, -1 = reversed)")
    w("")

    # Per-metric tau against Round 22 cosine
    w("  Per-metric Kendall's tau vs Round-22 cosine ranking:")
    for mname, ranking in metric_rankings.items():
        order = [lg for lg, _ in ranking]
        t = kendall_tau(order, round22_cos)
        w(f"    {mname:<16}  tau = {t:+.3f}")
    w("")
    w("  Per-metric Kendall's tau vs Round-22 Euclidean ranking:")
    for mname, ranking in metric_rankings.items():
        order = [lg for lg, _ in ranking]
        t = kendall_tau(order, round22_euc)
        w(f"    {mname:<16}  tau = {t:+.3f}")
    w("")

    # Top-3 overlap across methods (information-theoretic vs Round 22)
    w("  Top-3 overlap analysis:")
    info_top3 = set(info_consensus_order[:3])
    r22cos_top3 = set(round22_cos[:3])
    r22euc_top3 = set(round22_euc[:3])
    w(f"    Info-theory top-3   : {sorted(info_top3)}")
    w(f"    Round-22 cos top-3  : {sorted(r22cos_top3)}")
    w(f"    Round-22 euc top-3  : {sorted(r22euc_top3)}")
    w(f"    Info & R22-cos overlap : "
      f"{sorted(info_top3 & r22cos_top3)}  "
      f"(|cap| = {len(info_top3 & r22cos_top3)})")
    w(f"    Info & R22-euc overlap : "
      f"{sorted(info_top3 & r22euc_top3)}  "
      f"(|cap| = {len(info_top3 & r22euc_top3)})")
    w("")

    # --- (7b) Disagreement diagnosis -------------------------------------
    w("=" * 80)
    w("DISAGREEMENT DIAGNOSIS")
    w("=" * 80)
    w("")
    if tau_cos > 0.5 and tau_euc > 0.5:
        w("  Strong agreement (tau > 0.5 vs both Round-22 metrics).  The")
        w("  Round-22 ranking is robust under information-theoretic")
        w("  re-scoring.")
    elif tau_cos > 0.0 or tau_euc > 0.0:
        w("  Partial agreement.  Information-theoretic methods broadly")
        w("  endorse the Round-22 ordering but disagree on specific ranks.")
    else:
        w("  Weak / negative agreement.  Information-theoretic methods")
        w("  produce a ranking inconsistent with Round 22; treat the")
        w("  Round-22 result with caution and look for confounding")
        w("  features (corpus size, character frequency, etc.).")
    w("")

    # Identify the worst-disagreement language (largest rank shift)
    worst = None
    worst_shift = -1
    for lg in lang_order:
        if lg in round22_cos and lg in info_consensus_order:
            shift = abs(round22_cos.index(lg) - info_consensus_order.index(lg))
            if shift > worst_shift:
                worst_shift = shift
                worst = lg
    if worst is not None:
        w(f"  Largest single-language disagreement: {worst} shifts {worst_shift}")
        w(f"  positions between Round-22 cosine and info-theoretic consensus.")
    w("")

    # --- Final write-out --------------------------------------------------
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(out_lines), encoding="utf-8")
    print("\n".join(out_lines))
    print(f"\nWrote {OUT_PATH}")


if __name__ == "__main__":
    main()
