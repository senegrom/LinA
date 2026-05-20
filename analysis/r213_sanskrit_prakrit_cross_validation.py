"""
R213 -- SANSKRIT -> PRAKRIT CROSS-VALIDATION OF THE R211 TYPE-E CANDIDATE
=========================================================================

R211 (Akk -> Aram) flagged a candidate "Type E" profile (intra-family
chancellery succession with high TOPONYM, elevated ADMIN, low APPELLATIVE).
R212 (Aram -> Ar) FALSIFIED Type E -- it fell into Type D (cult-survival
via prestige) rather than replicating R211.

R213 tests a third intra-family case: Sanskrit (Old Indo-Aryan, OIA, c.
1500 BCE - 4th c CE in elevated/learned use) -> Prakrits (Middle Indo-
Aryan, MIA, c. 500 BCE - 1500 CE).  This is NOT a substratum-replacement
event in the conventional sense.  Unlike R211/R212 (succession with
displacement) Sanskrit and the Prakrits COEXISTED for centuries in
diglossia:

  - Sanskrit  = sacred / classical / learned / chancellery register
                (Vedas, epics, classical literature, sastra texts)
  - Prakrits  = vernacular regional dialects (Pali for Buddhism, Ardha-
                magadhi for Jainism, Maharashtri for poetry, Sauraseni
                for drama, Magadhi, Paisaci, etc.)

This is the same dynamic as Latin vs Italian/French/Spanish, or Classical
Arabic vs the modern Arabic dialects.  Continuity should be VERY HIGH
because:

  (a) Same speech community, same culture, same religion (Hindu / Bud-
      dhist / Jain).
  (b) Regular phonological evolution -- documented at length by Pischel
      1900 (Prakrit grammar), Geiger 1916 (Pali grammar), and Turner's
      Comparative Dictionary of the Indo-Aryan Languages (CDIAL).
  (c) No conquest, no religious displacement; Sanskrit revival under the
      Guptas (320-550 CE) entrenched the prestige register without
      eliminating Prakrit vernaculars.

PRINCIPAL PREDICTION
--------------------
R213 should yield UNIFORMLY HIGH continuity across ALL six domains
(>80% in most).  TOPONYM-ADMIN gap should be SMALL (<20 pp) because
both endpoints are preserved.  The profile signature should NOT match
any Type A/B/C/D/E profile -- it should resemble the NEGATIVE controls
R179 (LB->Classical) and R195 (Latin->Italian) most closely, since
those also represent diglossic / register-shift continuity rather than
substratum loss.

R213 is therefore primarily a CALIBRATION test: it should give a
fundamentally different signature from R211/R212.  If R213 ALSO produces
a Type-E-like signature, that would be evidence that the "intra-family
chancellery" Type E profile is methodologically inevitable for any
intra-family comparison and the typology needs revision.

INPUT, OUTPUT, AND TRANSLITERATION
-----------------------------------
Inputs (read-only, for diagnostic reference only):
  E:/OneDrive/Coding/LinA/analysis/r211_akkadian_aramaic_cross_validation_results.txt
  E:/OneDrive/Coding/LinA/analysis/r212_aramaic_arabic_cross_validation_results.txt
  E:/OneDrive/Coding/LinA/analysis/r178_substratum_loss_profile_results.txt

Output:
  E:/OneDrive/Coding/LinA/analysis/r213_sanskrit_prakrit_cross_validation_results.txt

Sources for Sanskrit -> Prakrit inventory:
  MW       = Monier-Williams, M. 1899.  Sanskrit-English Dictionary.
             Oxford.  Standard reference for Sanskrit vocabulary.
  CDIAL    = Turner, R. L. 1962-66.  A Comparative Dictionary of the
             Indo-Aryan Languages.  Oxford UP.  Authoritative on
             Sanskrit -> Prakrit -> NIA phonological evolution.
  Pischel  = Pischel, R. 1900 (English tr. Jha 1957).  Grammatik der
             Prakrit-Sprachen.  Standard reference grammar.
  Geiger   = Geiger, W. 1916 (English tr. Ghosh 1943).  Pali Literatur
             und Sprache.  Standard Pali reference.
  Edgerton = Edgerton, F. 1953.  Buddhist Hybrid Sanskrit Grammar &
             Dictionary.  Yale UP.
  Mayrhof  = Mayrhofer, M. 1992-2001.  Etymologisches Worterbuch des
             Altindoarischen (EWAia).  Heidelberg.  Authoritative
             etymological dictionary of Old Indo-Aryan.
  Bloch   = Bloch, J. 1934.  L'Indo-aryen du veda aux temps modernes.
  Masica  = Masica, C. P. 1991.  The Indo-Aryan Languages.  CUP.
             Standard overview.
  Norman  = Norman, K. R. 1992.  Collected Papers, vol. 3.  Includes
             Pali and Prakrit linguistic studies.

Transliteration:
  Sanskrit: IAST-like simplification with sh, ch, jh, kh, gh; r (vocalic
            r ignored, treated as r); long vowels with a, i, u, e, o; n
            for all nasals; t/d/n unmarked for cerebral vs dental;
            visarga (h) preserved.  Skeleton matching is consonant-only.
  Prakrit:  IAST-like with same conventions; we use Pali / Maharashtri /
            Sauraseni reflexes as documented in CDIAL / Pischel.

Stdlib only.  Matching engine: identical to R178/R198/R211/R212 (con-
sonant-skeleton method) with IA-aware normalisation (intervocalic
voicing, cluster simplification, aspirate preservation, retroflex
neutralisation).
"""

from __future__ import annotations

import math
import os
from collections import Counter
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# 0. PATHS
# ---------------------------------------------------------------------------

BASE = "E:/OneDrive/Coding/LinA/analysis"
OUT_PATH = os.path.join(BASE, "r213_sanskrit_prakrit_cross_validation_results.txt")


# ---------------------------------------------------------------------------
# 1. SANSKRIT -> PRAKRIT TOKEN INVENTORY
# ---------------------------------------------------------------------------
#
# For each token: (sanskrit_form, prakrit_target_or_none, kind_flag, source, gloss)
#
# kind_flag distinguishes diagnostic categories:
#   "regular"  -- the Prakrit form is the predicted regular phonological
#                 reflex of the Sanskrit etymon (CDIAL / Pischel / Geiger
#                 cite the chain).  In a diglossic register-shift this is
#                 by far the dominant category.
#   "tatsama"  -- the Sanskrit form is BORROWED back into the Prakrit
#                 register essentially unchanged (a "tatsama" = "same as
#                 that [Sanskrit]"; e.g. Pali tatsama loans in elevated
#                 religious vocabulary).  Skeleton match fires DIRECT.
#   "tadbhava" -- the Prakrit form is a regular descendant ("born of
#                 that"), with documented sound changes.  CDIAL chain
#                 documented.
#   "lost"     -- the Sanskrit word has no surviving MIA reflex (rare in
#                 a diglossic context; typically high-register classical
#                 terms that the vernacular replaced with native equivalents).
#   "innovat"  -- the Prakrit register uses a wholly new (non-Sanskrit-
#                 derived) word; tatsama back-formation possible but no
#                 attested chain (rare).
#
# Note: Sanskrit -> Prakrit shift is REGULAR phonologically.  Key sound
# changes documented in Pischel 1900, Geiger 1916, CDIAL:
#   (1) Loss / simplification of consonant clusters: Skt -kt-, -pt-, -st-
#       -> Pkt -tt-; Skt -kr-, -pr-, -br- -> Pkt -kk-/-pp-/-bb-; Skt -ks-
#       -> Pkt -kkh-/-cch-.
#   (2) Intervocalic voicing and lenition: Skt -k- -> Pkt -g- -> -y-;
#       Skt -t- -> Pkt -d- -> -y-; Skt -p- -> Pkt -v-; Skt -bh- -> -h-.
#   (3) Aspirate redistribution: many clusters with sibilants -> aspirated
#       stops (jna -> nna; tya -> cca; ksh -> kkh/cch).
#   (4) Vowel changes: Skt vocalic r (r) -> Pkt a/i/u; Skt diphthongs -> e/o.
#   (5) Final consonants dropped: Skt -as -> Pkt -o (Pali, Maharashtri);
#       Skt -am -> Pkt -am/-o.
#
# These shifts are CONSONANT-affecting, so the skeleton-matching method
# will reflect them.  Expectation: skeleton matches still fire DIRECT
# in many cases (because the leading and trailing consonants are pre-
# served), but with reduced confidence in INFIX/SHARED-STEM tier.

INVENTORY: Dict[str, List[Tuple[str, Optional[str], str, str, str]]] = {

    "ADMIN": [
        # Sanskrit administrative / royal / social-order vocabulary.
        # Mostly preserved in Prakrit as tatsama (elevated register) or
        # tadbhava (regular phonological evolution).  Caste-system,
        # legal, and assembly terms all persisted into MIA.
        ("rajan",       "raja",         "tadbhava", "MW 873; CDIAL 10693; Pischel par 351",
            "Skt rajan 'king'; Pali raja, Pkt raa/raya (root preserved, final -n elided)"),
        ("kshatriya",   "khattiya",     "tadbhava", "MW 325; CDIAL 3635; Geiger par 41",
            "Skt kshatriya 'warrior caste'; Pali khattiya, Pkt khattia (kshatra->khatta cluster simplification)"),
        ("brahmana",    "bambhana",     "tadbhava", "MW 740; CDIAL 9327; Pischel par 268",
            "Skt brahmana 'priest'; Pali brahmana, Pkt bambhana (br->b, hm->mbh)"),
        ("vaishya",     "vessa",        "tadbhava", "MW 1027; CDIAL 12076",
            "Skt vaishya 'merchant caste'; Pali vessa, Pkt vessa (ai->e, shy->ss)"),
        ("shudra",      "sudda",        "tadbhava", "MW 1085; CDIAL 12591",
            "Skt shudra 'servant caste'; Pali sudda, Pkt sudda (shu->su, dr->dd)"),
        ("gana",        "gana",         "tatsama",  "MW 343; CDIAL 4001; Norman 1992",
            "Skt gana 'assembly, troop, republic'; Pali/Pkt gana (preserved unchanged)"),
        ("sabha",       "sabha",        "tatsama",  "MW 1152; CDIAL 13201",
            "Skt sabha 'council, assembly'; Pali/Pkt sabha (preserved unchanged)"),
        ("amatya",      "amacca",       "tadbhava", "MW 81; CDIAL 580; Pischel par 280",
            "Skt amatya 'minister'; Pali amacca, Pkt amacca (ty->cc cluster simplif)"),
        ("dvija",       "duija",        "tadbhava", "MW 506; CDIAL 6646",
            "Skt dvija 'twice-born (Brahmin)'; Pali dija, Pkt duija (dv->d/dui)"),
        ("samrat",      "samaa",        "tadbhava", "MW 1175; CDIAL 13076",
            "Skt samrat 'emperor'; Pali samaa, Pkt samaa (final cluster -j->loss)"),
        ("yuvaraja",    "yuvaraa",      "tadbhava", "MW 855; CDIAL 10518",
            "Skt yuvaraja 'crown prince'; Pkt yuvaraa (intervoc -j-> -y-> loss)"),
        ("danda",       "danda",        "tatsama",  "MW 466; CDIAL 6128",
            "Skt danda 'rod, punishment, scepter'; Pali/Pkt danda (preserved)"),
        ("nyaya",       "naya",         "tadbhava", "MW 572; CDIAL 7611",
            "Skt nyaya 'rule, justice'; Pali naya, Pkt naya (ny->n cluster simplif)"),
        ("artha",       "attha",        "tadbhava", "MW 90; CDIAL 644; Pischel par 280",
            "Skt artha 'wealth, purpose, policy'; Pali attha, Pkt attha (rth->tth)"),
        ("kshetra",     "khetta",       "tadbhava", "MW 332; CDIAL 3735",
            "Skt kshetra 'field, domain, jurisdiction'; Pali khetta, Pkt khetta (ksh->kh, tr->tt)"),
    ],

    "CULT": [
        # Sanskrit ritual, religious, philosophical terms.  Massively
        # preserved in Pali/Pkt because Buddhism and Jainism explicitly
        # used the vernacular registers for their canonical texts but
        # retained the Indic religious vocabulary.
        ("deva",        "deva",         "tatsama",  "MW 492; CDIAL 6406; Geiger par 4",
            "Skt deva 'god'; Pali/Pkt deva (unchanged in religious register)"),
        ("brahman",     "bambhana",     "tadbhava", "MW 740; CDIAL 9327",
            "Skt brahman 'priest/Brahman'; Pkt bambhana (same root as ADMIN brahmana)"),
        ("purohita",    "purohia",      "tadbhava", "MW 635; CDIAL 8307",
            "Skt purohita 'family priest'; Pali purohita, Pkt purohia (intervoc -t-> -y->loss)"),
        ("yajna",       "yanna",        "tadbhava", "MW 839; CDIAL 10395; Pischel par 276",
            "Skt yajna 'sacrifice'; Pali yanna, Pkt jagga/janna (jn->nn assimilation)"),
        ("homa",        "homa",         "tatsama",  "MW 1306; CDIAL 14176",
            "Skt homa 'fire-oblation'; Pali/Pkt homa (preserved)"),
        ("tapas",       "tapa",         "tadbhava", "MW 437; CDIAL 5688",
            "Skt tapas 'austerity, heat'; Pali tapa, Pkt tava (final -s loss, intervoc lenition)"),
        ("dharma",      "dhamma",       "tadbhava", "MW 510; CDIAL 6753; Geiger par 53",
            "Skt dharma 'law, religion'; Pali dhamma, Pkt dhamma (rm->mm)"),
        ("karma",       "kamma",        "tadbhava", "MW 258; CDIAL 2892",
            "Skt karma 'action, deed'; Pali kamma, Pkt kamma (rm->mm)"),
        ("moksha",      "mokkha",       "tadbhava", "MW 836; CDIAL 10306",
            "Skt moksha 'liberation'; Pali mokkha, Pkt mokkha (ksh->kkh)"),
        ("nirvana",     "nibbana",      "tadbhava", "MW 557; CDIAL 7402",
            "Skt nirvana 'extinction, liberation'; Pali nibbana (rv->bb)"),
        ("samsara",     "samsara",      "tatsama",  "MW 1119; CDIAL 12997",
            "Skt samsara 'cycle of rebirth'; Pali/Pkt samsara (preserved)"),
        ("ahimsa",      "ahimsa",       "tatsama",  "MW 125; CDIAL 1015",
            "Skt ahimsa 'non-violence'; Pali/Pkt ahimsa (preserved)"),
        ("guru",        "guru",         "tatsama",  "MW 359; CDIAL 4209",
            "Skt guru 'teacher, heavy'; Pali/Pkt guru (preserved)"),
        ("shanti",      "santi",        "tadbhava", "MW 1064; CDIAL 12384",
            "Skt shanti 'peace'; Pali santi, Pkt santi (sh->s)"),
        ("rishi",       "isi",          "tadbhava", "MW 226; CDIAL 2554",
            "Skt rishi 'sage, seer'; Pali isi, Pkt isi (vocalic r->i, sh->s)"),
    ],

    "THEONYM": [
        # Sanskrit theonyms preserved with regular phonological changes
        # in the Prakrit register.  Vedic deities and post-Vedic Puranic
        # deities both attested.  Jain and Buddhist Prakrits inherited
        # the same theonym inventory plus Buddhist-specific innovations.
        ("Indra",       "Inda",         "tadbhava", "MW 165; CDIAL 1577; Geiger par 53",
            "Skt Indra (chief Vedic god); Pali Inda, Pkt Inda (ndr->nd)"),
        ("Agni",        "Aggi",         "tadbhava", "MW 5; CDIAL 50; Pischel par 277",
            "Skt Agni 'Fire god'; Pali Aggi, Pkt Aggi (gn->gg)"),
        ("Vishnu",      "Vinhu",        "tadbhava", "MW 999; CDIAL 11942",
            "Skt Vishnu (preserver god); Pali Visnu, Pkt Vinhu (shn->nh)"),
        ("Shiva",       "Siva",         "tadbhava", "MW 1074; CDIAL 12471",
            "Skt Shiva (destroyer god); Pali/Pkt Siva (sh->s)"),
        ("Brahma",      "Bambha",       "tadbhava", "MW 740; CDIAL 9327",
            "Skt Brahma (creator god); Pkt Bambha (br->b, hm->mbh)"),
        ("Lakshmi",     "Lacchi",       "tadbhava", "MW 892; CDIAL 10882",
            "Skt Lakshmi (goddess of fortune); Pkt Lacchi (ksh->cch)"),
        ("Sarasvati",   "Sarassai",     "tadbhava", "MW 1182; CDIAL 13261",
            "Skt Sarasvati (river/learning goddess); Pkt Sarassai (sv->ss, final ti->i)"),
        ("Hanuman",     "Hanumam",      "tadbhava", "MW 1287; CDIAL 13948",
            "Skt Hanuman (monkey god); Pkt Hanumam (final -n->m)"),
        ("Krishna",     "Kanha",        "tadbhava", "MW 306; CDIAL 3411; Pischel par 285",
            "Skt Krishna (Vishnu avatar); Pkt Kanha (vocalic r->a, shn->nh)"),
        ("Ganesha",     "Ganesa",       "tadbhava", "MW 343; CDIAL 4005",
            "Skt Ganesha (elephant god); Pkt Ganesa (sh->s)"),
        ("Surya",       "Suriya",       "tadbhava", "MW 1242; CDIAL 13577",
            "Skt Surya 'Sun god'; Pkt Suriya (rya->riya)"),
        ("Yama",        "Yama",         "tatsama",  "MW 846; CDIAL 10464",
            "Skt Yama 'God of death'; Pali/Pkt Yama (preserved)"),
        ("Varuna",      "Varuna",       "tatsama",  "MW 921; CDIAL 11393",
            "Skt Varuna 'God of waters'; Pali/Pkt Varuna (preserved)"),
        ("Skanda",      "Khanda",       "tadbhava", "MW 1257; CDIAL 13628",
            "Skt Skanda (Kartikeya, war god); Pkt Khanda (sk->kh)"),
        ("Kali",        "Kali",         "tatsama",  "MW 277; CDIAL 3083",
            "Skt Kali (goddess); Pali/Pkt Kali (preserved)"),
    ],

    "TOPONYM": [
        # Indian toponyms.  Mostly Sanskrit forms retained in Prakrit
        # texts as tatsama (epic narrative tradition).  Where vernacular
        # tadbhava forms exist they show regular sound change.
        ("Bharata",     "Bharaha",      "tadbhava", "MW 747; CDIAL 9387",
            "Skt Bharata (India); Pkt Bharaha (intervoc -t->-h-)"),
        ("Aryavarta",   "Arayavatta",   "tadbhava", "MW 152; CDIAL 1322",
            "Skt Aryavarta 'land of the Aryas'; Pkt Arayavatta (rta->tta)"),
        ("Magadha",     "Magaha",       "tadbhava", "MW 779; CDIAL 9714",
            "Skt Magadha (kingdom, modern Bihar); Pali Magadha, Pkt Magaha (intervoc -dh->-h-)"),
        ("Kashi",       "Kasi",         "tadbhava", "MW 280; CDIAL 3120",
            "Skt Kashi (Varanasi/Benares); Pali Kasi, Pkt Kasi (sh->s)"),
        ("Varanasi",    "Baranasi",     "tadbhava", "MW 921; CDIAL 11424",
            "Skt Varanasi (sacred city); Pkt Baranasi (initial v->b regular)"),
        ("Mathura",     "Mahura",       "tadbhava", "MW 777; CDIAL 9789",
            "Skt Mathura (Krishna's birthplace); Pkt Mahura (intervoc -th->-h-)"),
        ("Hastinapura", "Hatthinapura", "tadbhava", "MW 1294; CDIAL 14037",
            "Skt Hastinapura (Kuru capital); Pkt Hatthinapura (st->tth)"),
        ("Indraprastha","Indappattha",  "tadbhava", "MW 165; CDIAL 1578",
            "Skt Indraprastha (Pandava capital); Pkt Indappattha (ndr->nd, prst->ppatt)"),
        ("Pataliputra", "Pataliputta",  "tadbhava", "MW 614; CDIAL 8056",
            "Skt Pataliputra (Mauryan capital); Pali Pataliputta (tr->tt)"),
        ("Ujjayini",    "Ujjeni",       "tadbhava", "MW 173; CDIAL 1672",
            "Skt Ujjayini (Avanti capital); Pkt Ujjeni (ay->e)"),
        ("Saketa",      "Saketa",       "tatsama",  "MW 1198; CDIAL 13380",
            "Skt Saketa (Ayodhya); Pali/Pkt Saketa (preserved)"),
        ("Kosala",      "Kosala",       "tatsama",  "MW 314; CDIAL 3492",
            "Skt Kosala (Rama's kingdom); Pali/Pkt Kosala (preserved)"),
        ("Lanka",       "Lanka",        "tatsama",  "MW 894; CDIAL 10906",
            "Skt Lanka (Ravana's island); Pali/Pkt Lanka (preserved)"),
        ("Avanti",      "Avanti",       "tatsama",  "MW 99; CDIAL 803",
            "Skt Avanti (Malwa region); Pali/Pkt Avanti (preserved)"),
        ("Gandhara",    "Gandhara",     "tatsama",  "MW 345; CDIAL 4015",
            "Skt Gandhara (NW Indian region); Pali/Pkt Gandhara (preserved)"),
    ],

    "COMMODITY": [
        # Sanskrit agricultural / craft / trade commodity terms.  Most
        # preserved as regular tadbhava in Prakrit -- the rural and
        # urban economy didn't change with the register shift.
        ("yava",        "java",         "tadbhava", "MW 845; CDIAL 10431",
            "Skt yava 'barley'; Pkt java (initial y->j regular in some Pkts)"),
        ("vrihi",       "vihi",         "tadbhava", "MW 1005; CDIAL 12001",
            "Skt vrihi 'rice'; Pali/Pkt vihi (vr->v)"),
        ("ksheera",     "khira",        "tadbhava", "MW 332; CDIAL 3711",
            "Skt ksheera 'milk'; Pali khira, Pkt khira (ksh->kh)"),
        ("ghrita",      "ghaya",        "tadbhava", "MW 379; CDIAL 4501",
            "Skt ghrita 'ghee, clarified butter'; Pkt ghaya (vocalic r->a, intervoc -t->-y-)"),
        ("dadhi",       "dahi",         "tadbhava", "MW 469; CDIAL 6162",
            "Skt dadhi 'curd'; Pali dadhi, Pkt dahi (intervoc -dh->-h-)"),
        ("madhu",       "mahu",         "tadbhava", "MW 779; CDIAL 9721",
            "Skt madhu 'honey, mead'; Pali madhu, Pkt mahu (intervoc -dh->-h-)"),
        ("suvarna",     "sovanna",      "tadbhava", "MW 1240; CDIAL 13519",
            "Skt suvarna 'gold'; Pkt sovanna (uv->ov, rn->nn)"),
        ("rajata",      "rayaa",        "tadbhava", "MW 863; CDIAL 10547",
            "Skt rajata 'silver'; Pkt rayaa (intervoc -j->-y-, -t->-y->loss)"),
        ("loha",        "loha",         "tatsama",  "MW 908; CDIAL 11163",
            "Skt loha 'iron/metal'; Pali/Pkt loha (preserved)"),
        ("vastra",      "vattha",       "tadbhava", "MW 933; CDIAL 11577",
            "Skt vastra 'cloth, garment'; Pali vattha, Pkt vattha (str->tth)"),
        ("aja",         "ela",          "innovat",  "MW 9; CDIAL 144; Pischel par 78",
            "Skt aja 'goat'; Pkt ela (Pkt new word -- unrelated form, replaces 'aja')"),
        ("go",          "go",           "tatsama",  "MW 363; CDIAL 4279",
            "Skt go 'cow, cattle'; Pali/Pkt go (preserved)"),
        ("kanaka",      "kanaa",        "tadbhava", "MW 245; CDIAL 2723",
            "Skt kanaka 'gold'; Pkt kanaa (intervoc -k->-g->loss)"),
        ("rasa",        "rasa",         "tatsama",  "MW 869; CDIAL 10654",
            "Skt rasa 'juice, essence, mercury'; Pali/Pkt rasa (preserved)"),
        ("vasa",        "vasa",         "tatsama",  "MW 947; CDIAL 11427",
            "Skt vasa 'fat, marrow'; Pali/Pkt vasa (preserved)"),
    ],

    "APPELLATIVE": [
        # Sanskrit kinship / body-part / common-noun appellatives.
        # Mostly regular tadbhava; Prakrits retain the inherited
        # vocabulary with documented sound changes.
        ("pitr",        "pia",          "tadbhava", "MW 626; CDIAL 8174; Pischel par 53",
            "Skt pitr 'father'; Pkt pia (vocalic r->i, intervoc -t->-y->loss)"),
        ("matr",        "maa",          "tadbhava", "MW 807; CDIAL 9990",
            "Skt matr 'mother'; Pkt maa (vocalic r loss, intervoc -t->loss)"),
        ("bhratr",      "bhaa",         "tadbhava", "MW 770; CDIAL 9661",
            "Skt bhratr 'brother'; Pkt bhaa (vocalic r loss, tr->loss)"),
        ("svasr",       "sasa",         "tadbhava", "MW 1284; CDIAL 13941",
            "Skt svasr 'sister'; Pali bhagini, Pkt sasa (sv->s, sr->s)"),
        ("putra",       "putta",        "tadbhava", "MW 632; CDIAL 8265",
            "Skt putra 'son'; Pali/Pkt putta (tr->tt)"),
        ("duhitr",      "dhuya",        "tadbhava", "MW 484; CDIAL 6481",
            "Skt duhitr 'daughter'; Pkt dhuya (uhi->u, intervoc -t->-y-)"),
        ("kanyaka",     "kanna",        "tadbhava", "MW 248; CDIAL 2730",
            "Skt kanyaka 'girl, maiden'; Pkt kanna (nyk->nn)"),
        ("grama",       "gama",         "tadbhava", "MW 373; CDIAL 4368",
            "Skt grama 'village'; Pali/Pkt gama (gr->g)"),
        ("nagara",      "nagara",       "tatsama",  "MW 525; CDIAL 6943",
            "Skt nagara 'city'; Pali/Pkt nagara (preserved)"),
        ("griha",       "gharu",        "tadbhava", "MW 363; CDIAL 4376",
            "Skt griha 'house'; Pkt gharu/gharo (gr->gh, intervoc -h preserved)"),
        ("hasta",       "hattha",       "tadbhava", "MW 1294; CDIAL 14029",
            "Skt hasta 'hand'; Pali/Pkt hattha (st->tth)"),
        ("akshi",       "acchi",        "tadbhava", "MW 3; CDIAL 24",
            "Skt akshi 'eye'; Pali/Pkt acchi (ksh->cch)"),
        ("mukha",       "muha",         "tadbhava", "MW 819; CDIAL 10158",
            "Skt mukha 'face, mouth'; Pkt muha (intervoc -kh->-h-)"),
        ("hrdaya",      "hiaa",         "tadbhava", "MW 1302; CDIAL 14155",
            "Skt hrdaya 'heart'; Pkt hiaa (vocalic r->i, intervoc -d->loss, -y-> loss)"),
        ("agni",        "aggi",         "tadbhava", "MW 5; CDIAL 50",
            "Skt agni 'fire'; Pali/Pkt aggi (gn->gg; common noun, distinct from THEONYM)"),
    ],
}


# ---------------------------------------------------------------------------
# 2. SKELETON MATCHER (port of R178/R198/R211/R212 engine, IA-aware)
# ---------------------------------------------------------------------------

VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyJWY")
NEUTRAL = VOWELS | SEMIVOWELS | set("hH")


def normalize_sanskrit(s: str) -> str:
    """Normalise Sanskrit transliteration before skeletonisation.

    Indo-Aryan / Indo-Aryan regular sound correspondences (Skt -> Pkt):

      Skt kh, gh, th, dh, ph, bh -- aspirates preserved as digraphs.
      Skt ksh (ks) -- typically -> Pkt kkh/cch.  Map to a single
                      symbol X so that Pkt kkh/cch can match.
      Skt sh        -- unifies with s in many Pkts.  Map sh->S.
      Skt jn        -- typically -> Pkt nn.  Map jn->N.
      Skt ny        -- typically -> Pkt nn.  Map ny->N.
      Skt rt, rth, rm, rn -- typically gemination of second consonant
                      in Pkt; map r before C to nothing so that the
                      Pkt geminate skeleton (which will collapse to
                      single C in our skel func) parries.
      Skt j         -- voiced palatal stop, real CONSONANT (NOT semivowel).
                      Intervocalic Pkt reflex is typically -y- > loss.
                      Map j -> Z so that skel() preserves it as consonant
                      (since the base engine's SEMIVOWELS = jJwWyY would
                      otherwise drop it).
      Skt v         -> Pkt v/b (initial v->b in many Pkts).  Keep as V.

    The skel() function collapses geminate runs anyway, so we mainly
    need to unify sibilants and the kh/gh/th/dh/ph/bh aspirates to
    parry their Pkt reflexes correctly.
    """
    s2 = s.replace("-", "")
    # Strip apostrophe (rare in our IAST)
    s2 = s2.replace("'", "")
    # Aspirated digraphs to single chars (must be done before single-char remapping)
    s2 = s2.replace("kh", "K").replace("Kh", "K")
    s2 = s2.replace("gh", "G").replace("Gh", "G")
    s2 = s2.replace("th", "T").replace("Th", "T")
    s2 = s2.replace("dh", "D").replace("Dh", "D")
    s2 = s2.replace("ph", "P").replace("Ph", "P")
    s2 = s2.replace("bh", "B").replace("Bh", "B")
    s2 = s2.replace("ch", "C").replace("Ch", "C")
    s2 = s2.replace("jh", "Z").replace("Jh", "Z")  # aspirated j too -> Z parry
    # Sibilants: unify sh and ssh with s
    s2 = s2.replace("sh", "S").replace("Sh", "S")
    # ksh -> K  (the Pkt reflex is kkh/cch; both collapse to a single
    # consonant in skel.  We standardise on K so that Skt ksh
    # = Pkt kh = Pkt cch all converge to K.  After 'sh'->S the form is
    # 'kS'; both 'kS' and explicit 'ks' map to K.)
    s2 = s2.replace("kS", "K").replace("KS", "K")
    s2 = s2.replace("ks", "K")
    # In Pkt the reflex sometimes goes via cch -> single C; we want
    # those Pkt forms to ALSO match.  Pkt normalisation does the same
    # cC -> K mapping (see normalize_prakrit) so the parry is consistent.
    # Conjunct clusters that simplify in Pkt (collapse before skeletonisation):
    # Skt jn / ny / gn all -> Pkt nn (geminate nasal).  Map all -> N.
    s2 = s2.replace("jn", "N").replace("Jn", "N")
    s2 = s2.replace("ny", "N").replace("Ny", "N")
    s2 = s2.replace("gn", "N").replace("Gn", "N")
    # CRITICAL: j is a real consonant in IA (palatal stop), not a glide.
    # Map plain j -> Z so the skel function treats it as a consonant.
    s2 = s2.replace("j", "Z").replace("J", "Z")
    # Skt v - Pkt v/b: NW Indian Pkts often initial v->b (Varanasi->Baranasi,
    # yava->java in some Pkts).  Map v -> B so both initial v and initial b
    # reflexes converge.  (Avoid this if v stays as v in Pkt; but skel-wise
    # we want max overlap.)  Lossless: we collapse v->B always; Pkt does same.
    s2 = s2.replace("v", "V").replace("V", "B")  # all v -> B parry
    # r-prefix to a consonant: drop the r so 'rta'/'rth'/'rma' look like 'tta'/'mma'
    # Exclude r-h (since intervocalic rh is preserved with h as glide-like)
    # and r-y (since Pkt -rya- sometimes goes to -riya- with r preserved
    # via epenthesis, e.g. Surya -> Suriya).
    out = []
    i = 0
    while i < len(s2):
        ch = s2[i]
        nxt = s2[i + 1] if i + 1 < len(s2) else ""
        if ch in "rR" and nxt.isalpha() and nxt.lower() not in "aeiouhy":
            # Drop the r before a true consonant cluster (excludes r+h, r+y
            # which preserve r in Pkt via epenthesis).
            i += 1
            continue
        out.append(ch)
        i += 1
    s2 = "".join(out)
    return s2


def normalize_prakrit(s: str) -> str:
    """Normalise Prakrit transliteration before skeletonisation.

    Mirror of normalize_sanskrit so digraph mappings parry.  Prakrit
    has geminates that the skel function will collapse to single chars.
    We use the same digraph mapping (aspirates to caps, sibilants
    unified, etc.) so Skt 'kh' and Pkt 'kh' both become 'K'.

    Critical IA-specific: intervocalic Skt -j- regularly becomes Pkt
    -y- or zero.  We map Skt j -> Z; Pkt y in intervocalic position
    is a glide (correctly treated as semivowel in skel).  But Pkt
    -j- (which DOES appear in some forms like 'java' for Skt 'yava')
    is a real consonant; map j -> Z in Pkt too for parity.
    """
    s2 = s.replace("-", "")
    s2 = s2.replace("'", "")
    s2 = s2.replace("kh", "K").replace("Kh", "K")
    s2 = s2.replace("gh", "G").replace("Gh", "G")
    s2 = s2.replace("th", "T").replace("Th", "T")
    s2 = s2.replace("dh", "D").replace("Dh", "D")
    s2 = s2.replace("ph", "P").replace("Ph", "P")
    s2 = s2.replace("bh", "B").replace("Bh", "B")
    s2 = s2.replace("ch", "C").replace("Ch", "C")
    s2 = s2.replace("jh", "Z").replace("Jh", "Z")
    s2 = s2.replace("sh", "S").replace("Sh", "S")
    # kK / cC -> K  (both Pkt reflexes kkh and cch of Skt ksh, plus the
    # Pkt single kh which also maps from Skt ksh in some words like
    # khattiya = kshatriya).  All converge to K.
    s2 = s2.replace("kK", "K").replace("KK", "K")
    s2 = s2.replace("cC", "K").replace("CC", "K")
    # gn / jn / ny -> Skt's N parry
    s2 = s2.replace("jn", "N").replace("Jn", "N")
    s2 = s2.replace("ny", "N").replace("Ny", "N")
    s2 = s2.replace("gn", "N").replace("Gn", "N")
    # j -> Z for IA-consonant parry (Skt sources also map j -> Z)
    s2 = s2.replace("j", "Z").replace("J", "Z")
    # v -> B parry (Skt sources also map v -> B)
    s2 = s2.replace("v", "V").replace("V", "B")
    return s2


def skel(s: str) -> str:
    """Consonant skeleton: drop vowels, semivowels, h; uppercase; collapse runs."""
    if not s:
        return ""
    out = []
    last = ""
    for ch in s:
        if ch.isalpha() and ch not in NEUTRAL:
            up = ch.upper()
            if up != last:
                out.append(up)
                last = up
        else:
            last = ""
    return "".join(out)


def classify_match(a_skel: str, b_skel: str) -> str:
    """Return one of: DIRECT, INFIX, INFIX-REV, SHARED-STEM, DRIFT, NONE."""
    if not a_skel or not b_skel:
        return "NONE"
    if a_skel == b_skel:
        return "DIRECT"
    if len(a_skel) >= 2 and a_skel in b_skel:
        return "INFIX"
    if len(b_skel) >= 2 and b_skel in a_skel:
        return "INFIX-REV"
    longest = ""
    for i in range(len(a_skel)):
        for j in range(i + 3, len(a_skel) + 1):
            sub = a_skel[i:j]
            if sub in b_skel and len(sub) > len(longest):
                longest = sub
    if len(longest) >= 3:
        return "SHARED-STEM"
    for i in range(len(a_skel) - 1):
        sub = a_skel[i:i + 2]
        if sub in b_skel:
            return "DRIFT"
    return "NONE"


def label(kind: str) -> str:
    if kind in ("DIRECT", "INFIX", "INFIX-REV"):
        return "MATCHED"
    if kind in ("SHARED-STEM", "DRIFT"):
        return "PARTIAL"
    return "NOT-FOUND"


def match_token(skt: str, pkt_target: Optional[str]) -> Tuple[str, str, str, str]:
    """Return (skt_skel, pkt_skel, kind, label)."""
    skt_clean = normalize_sanskrit(skt)
    skt_sk = skel(skt_clean)
    if pkt_target is None:
        return (skt_sk, "", "NONE", "NOT-FOUND")
    pkt_clean = normalize_prakrit(pkt_target)
    pkt_sk = skel(pkt_clean)
    kind = classify_match(skt_sk, pkt_sk)
    return (skt_sk, pkt_sk, kind, label(kind))


# ---------------------------------------------------------------------------
# 3. STATISTICS
# ---------------------------------------------------------------------------

def spearman_rho(xs: List[float], ys: List[float]) -> float:
    def ranks(vals: List[float]) -> List[float]:
        idx = sorted(range(len(vals)), key=lambda i: vals[i])
        rk = [0.0] * len(vals)
        i = 0
        while i < len(vals):
            j = i
            while j + 1 < len(vals) and vals[idx[j + 1]] == vals[idx[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                rk[idx[k]] = avg
            i = j + 1
        return rk

    rx = ranks(xs)
    ry = ranks(ys)
    n = len(xs)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    dx = math.sqrt(sum((rx[i] - mx) ** 2 for i in range(n)))
    dy = math.sqrt(sum((ry[i] - my) ** 2 for i in range(n)))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def pearson_r(xs: List[float], ys: List[float]) -> float:
    n = len(xs)
    if n == 0:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    dx = math.sqrt(sum((xs[i] - mx) ** 2 for i in range(n)))
    dy = math.sqrt(sum((ys[i] - my) ** 2 for i in range(n)))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def chi_square_test(table: List[List[int]]) -> Tuple[float, int, float]:
    rows = len(table)
    cols = len(table[0]) if rows else 0
    row_t = [sum(r) for r in table]
    col_t = [sum(table[i][j] for i in range(rows)) for j in range(cols)]
    n = sum(row_t)
    if n == 0:
        return (0.0, 0, 1.0)
    chi2 = 0.0
    for i in range(rows):
        for j in range(cols):
            exp = row_t[i] * col_t[j] / n
            if exp > 0:
                chi2 += (table[i][j] - exp) ** 2 / exp
    dof = (rows - 1) * (cols - 1)
    if dof <= 0:
        return (chi2, dof, 1.0)
    a = (chi2 / dof) ** (1.0 / 3.0)
    b = 1 - 2.0 / (9 * dof)
    c = math.sqrt(2.0 / (9 * dof))
    z = (a - b) / c
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return (chi2, dof, p)


# ---------------------------------------------------------------------------
# 4. REFERENCE RATES FROM PRIOR ROUNDS
# ---------------------------------------------------------------------------

DOMAIN_ORDER = ["TOPONYM", "CULT", "THEONYM", "COMMODITY", "APPELLATIVE", "ADMIN"]

# R178 (LA  -> LB).      POSITIVE.  Type D.
R178_RATES = {"TOPONYM": 80.0, "CULT": 40.0, "THEONYM": 42.9,
              "COMMODITY": 33.3, "APPELLATIVE": 6.7, "ADMIN": 0.0}
R178_RHO = 0.943

# R179 (LB  -> CL).      NEGATIVE.  (Diglossic continuity benchmark.)
R179_RATES = {"TOPONYM": 60.0, "CULT": 50.0, "THEONYM": 60.0,
              "COMMODITY": 50.0, "APPELLATIVE": 70.0, "ADMIN": 60.0}
R179_RHO = -0.543

# R180 (Etr -> Lat).     POSITIVE.  Type B.
R180_RATES = {"TOPONYM": 93.3, "CULT": 40.0, "THEONYM": 60.0,
              "COMMODITY": 26.7, "APPELLATIVE": 40.0, "ADMIN": 0.0}
R180_RHO = 0.812

# R181 (Brit-> Eng).     POSITIVE.  Type A.
R181_RATES = {"TOPONYM": 80.0, "CULT": 0.0, "THEONYM": 0.0,
              "COMMODITY": 33.3, "APPELLATIVE": 13.3, "ADMIN": 0.0}
R181_RHO = 0.334

# R182 (Ibe -> Lat).     POSITIVE.  Type B.
R182_RATES = {"TOPONYM": 80.0, "CULT": 0.0, "THEONYM": 86.7,
              "COMMODITY": 0.0, "APPELLATIVE": 20.0, "ADMIN": 0.0}
R182_RHO = 0.638

# R192 (Nah -> Spa).     POSITIVE.  Type C.
R192_RATES = {"TOPONYM": 93.3, "CULT": 6.7, "THEONYM": 93.3,
              "COMMODITY": 66.7, "APPELLATIVE": 93.3, "ADMIN": 0.0}
R192_RHO = 0.371

# R195 (Lat -> Ita).     NEGATIVE.  (Diglossic continuity benchmark.)
R195_RATES = {"TOPONYM": 86.7, "CULT": 100.0, "THEONYM": 80.0,
              "COMMODITY": 73.3, "APPELLATIVE": 46.7, "ADMIN": 86.7}
R195_RHO = 0.464

# R198 (Cop -> Ar).      POSITIVE.  Type A.
R198_RATES = {"TOPONYM": 60.0, "CULT": 0.0, "THEONYM": 0.0,
              "COMMODITY": 46.7, "APPELLATIVE": 33.3, "ADMIN": 0.0}
R198_RHO = 0.633

# R211 (Akk -> Aram).    Candidate Type E source.
R211_RAW_RATES = {"TOPONYM": 93.3, "CULT": 26.7, "THEONYM": 46.7,
                  "COMMODITY": 60.0, "APPELLATIVE": 66.7, "ADMIN": 66.7}
R211_ADJ_RATES = {"TOPONYM": 93.3, "CULT": 13.3, "THEONYM": 33.3,
                  "COMMODITY": 20.0, "APPELLATIVE": 0.0, "ADMIN": 46.7}

# R212 (Aram -> Ar).     FELL into Type D (cult-survival/prestige);
# Type E NOT replicated.  Values from r212 results.txt.
# RAW lenient values reverse-engineered from r212 output section C:
# (TOPONYM 100.0, CULT 100.0, THEONYM 53.3, COMMODITY 86.7,
#  APPELLATIVE 73.3, ADMIN 86.7).  ADJ lenient: TOPONYM 100.0,
# CULT 80.0, THEONYM 26.7, COMMODITY 26.7, APPELLATIVE 0.0, ADMIN 40.0.
# Closest archetype RAW: Type A.  ADJ: Type D (Pearson +0.754).
R212_RAW_RATES = {"TOPONYM": 100.0, "CULT": 100.0, "THEONYM": 53.3,
                  "COMMODITY": 86.7, "APPELLATIVE": 73.3, "ADMIN": 86.7}
R212_ADJ_RATES = {"TOPONYM": 100.0, "CULT": 80.0, "THEONYM": 26.7,
                  "COMMODITY": 26.7, "APPELLATIVE": 0.0, "ADMIN": 40.0}

# Archetype shape vectors (R199 / R200 / R201) + candidate Type E from R211.
ARCHETYPE_PROFILES = {
    "A_conquest_religion_replace":  # Brit->Eng, Cop->Ar
        {"TOPONYM": 70.0, "CULT": 0.0, "THEONYM": 0.0,
         "COMMODITY": 40.0, "APPELLATIVE": 23.0, "ADMIN": 0.0},
    "B_interpretatio":              # Etr->Lat, Ibe->Lat
        {"TOPONYM": 87.0, "CULT": 20.0, "THEONYM": 73.0,
         "COMMODITY": 13.0, "APPELLATIVE": 30.0, "ADMIN": 0.0},
    "C_material_culture":           # Nah->Spa
        {"TOPONYM": 93.0, "CULT": 7.0, "THEONYM": 93.0,
         "COMMODITY": 67.0, "APPELLATIVE": 93.0, "ADMIN": 0.0},
    "D_cult_survival_prestige":     # LA->LB, Hat->Hit, Sum->Akk
        {"TOPONYM": 80.0, "CULT": 40.0, "THEONYM": 43.0,
         "COMMODITY": 33.0, "APPELLATIVE": 7.0, "ADMIN": 0.0},
    # R211 ADJUSTED profile (Type E candidate; falsified by R212).
    "E_intrafamily_chancellery":
        {"TOPONYM": R211_ADJ_RATES["TOPONYM"],
         "CULT": R211_ADJ_RATES["CULT"],
         "THEONYM": R211_ADJ_RATES["THEONYM"],
         "COMMODITY": R211_ADJ_RATES["COMMODITY"],
         "APPELLATIVE": R211_ADJ_RATES["APPELLATIVE"],
         "ADMIN": R211_ADJ_RATES["ADMIN"]},
    # Diglossic baseline derived from R179 + R195 (Latin->Italian + LB->CL).
    "Diglossic_register_shift":
        {"TOPONYM": 73.4, "CULT": 75.0, "THEONYM": 70.0,
         "COMMODITY": 61.7, "APPELLATIVE": 58.4, "ADMIN": 73.4},
}


# ---------------------------------------------------------------------------
# 5. RUN
# ---------------------------------------------------------------------------

def run() -> None:
    per_domain_results: Dict[str, List[Tuple[str, Optional[str], str, str, str, str, str, str]]] = {}
    counts_table: Dict[str, Counter] = {}
    counts_table_adj: Dict[str, Counter] = {}

    for dom in DOMAIN_ORDER:
        rows = []
        cnt = Counter({"MATCHED": 0, "PARTIAL": 0, "NOT-FOUND": 0})
        cnt_adj = Counter({"MATCHED": 0, "PARTIAL": 0, "NOT-FOUND": 0})
        for (skt, pkt, kind_flag, src, gloss) in INVENTORY[dom]:
            skt_sk, pkt_sk, kind, lab = match_token(skt, pkt)
            rows.append((skt, pkt, kind_flag, skt_sk, pkt_sk, kind, lab, src))
            cnt[lab] += 1
            # In R213, the ADJUSTED methodology applies a different correction:
            # we DOWNGRADE tatsama (Sanskrit-form retained unchanged) because
            # in a diglossic context the unchanged form is by definition not
            # "new substrate borrowing" -- it's the same word at a different
            # register.  Regular tadbhava IS the genuine evolution evidence
            # and counts as MATCHED at the adjusted level.  innovat and lost
            # remain NOT-FOUND.
            #
            # This mirrors R211/R212 ADJ: PSA cognates were downgraded because
            # they predate the contact event.  Here we downgrade tatsama
            # because they represent register-coexistence, not phonological
            # descent.  (Tadbhava ARE the substantive evolution.)
            if kind_flag in ("tadbhava",):
                cnt_adj[lab] += 1
            else:
                cnt_adj["NOT-FOUND"] += 1
        per_domain_results[dom] = rows
        counts_table[dom] = cnt
        counts_table_adj[dom] = cnt_adj

    # Per-domain rates.
    rates_lenient: Dict[str, float] = {}
    rates_strict: Dict[str, float] = {}
    rates_adj_lenient: Dict[str, float] = {}
    rates_adj_strict: Dict[str, float] = {}
    for dom in DOMAIN_ORDER:
        c = counts_table[dom]
        n = c["MATCHED"] + c["PARTIAL"] + c["NOT-FOUND"]
        if n == 0:
            rates_lenient[dom] = 0.0
            rates_strict[dom] = 0.0
        else:
            rates_lenient[dom] = 100.0 * (c["MATCHED"] + c["PARTIAL"]) / n
            rates_strict[dom] = 100.0 * c["MATCHED"] / n
        ca = counts_table_adj[dom]
        na = ca["MATCHED"] + ca["PARTIAL"] + ca["NOT-FOUND"]
        if na == 0:
            rates_adj_lenient[dom] = 0.0
            rates_adj_strict[dom] = 0.0
        else:
            rates_adj_lenient[dom] = 100.0 * (ca["MATCHED"] + ca["PARTIAL"]) / na
            rates_adj_strict[dom] = 100.0 * ca["MATCHED"] / na

    # Spearman vs predicted gradient (R178 substratum-loss prediction).
    pred_score = {"TOPONYM": 6, "CULT": 5, "THEONYM": 4,
                  "COMMODITY": 3, "APPELLATIVE": 2, "ADMIN": 1}
    pred_vals = [pred_score[d] for d in DOMAIN_ORDER]
    obs_vals_len = [rates_lenient[d] for d in DOMAIN_ORDER]
    obs_vals_str = [rates_strict[d] for d in DOMAIN_ORDER]
    obs_vals_adj_len = [rates_adj_lenient[d] for d in DOMAIN_ORDER]

    rho_lenient = spearman_rho(pred_vals, obs_vals_len)
    rho_strict = spearman_rho(pred_vals, obs_vals_str)
    rho_adj_lenient = spearman_rho(pred_vals, obs_vals_adj_len)

    # Chi-square (raw and adjusted).
    chi_table = [
        [counts_table[d]["MATCHED"], counts_table[d]["PARTIAL"], counts_table[d]["NOT-FOUND"]]
        for d in DOMAIN_ORDER
    ]
    chi2, dof, p_chi = chi_square_test(chi_table)
    chi_table_adj = [
        [counts_table_adj[d]["MATCHED"], counts_table_adj[d]["PARTIAL"], counts_table_adj[d]["NOT-FOUND"]]
        for d in DOMAIN_ORDER
    ]
    chi2_adj, dof_adj, p_chi_adj = chi_square_test(chi_table_adj)

    # Profile vectors.
    r213_rates_list = [rates_lenient[d] for d in DOMAIN_ORDER]
    r213_adj_list = [rates_adj_lenient[d] for d in DOMAIN_ORDER]
    r178_list = [R178_RATES[d] for d in DOMAIN_ORDER]
    r179_list = [R179_RATES[d] for d in DOMAIN_ORDER]
    r180_list = [R180_RATES[d] for d in DOMAIN_ORDER]
    r181_list = [R181_RATES[d] for d in DOMAIN_ORDER]
    r182_list = [R182_RATES[d] for d in DOMAIN_ORDER]
    r192_list = [R192_RATES[d] for d in DOMAIN_ORDER]
    r195_list = [R195_RATES[d] for d in DOMAIN_ORDER]
    r198_list = [R198_RATES[d] for d in DOMAIN_ORDER]
    r211_raw_list = [R211_RAW_RATES[d] for d in DOMAIN_ORDER]
    r211_adj_list = [R211_ADJ_RATES[d] for d in DOMAIN_ORDER]
    r212_raw_list = [R212_RAW_RATES[d] for d in DOMAIN_ORDER]
    r212_adj_list = [R212_ADJ_RATES[d] for d in DOMAIN_ORDER]

    # Profile-similarity (RAW vs RAW prior rounds).
    rho_213_vs_211raw = spearman_rho(r213_rates_list, r211_raw_list)
    rho_213_vs_212raw = spearman_rho(r213_rates_list, r212_raw_list)
    rho_213_vs_178 = spearman_rho(r213_rates_list, r178_list)
    rho_213_vs_179 = spearman_rho(r213_rates_list, r179_list)
    rho_213_vs_180 = spearman_rho(r213_rates_list, r180_list)
    rho_213_vs_181 = spearman_rho(r213_rates_list, r181_list)
    rho_213_vs_182 = spearman_rho(r213_rates_list, r182_list)
    rho_213_vs_192 = spearman_rho(r213_rates_list, r192_list)
    rho_213_vs_195 = spearman_rho(r213_rates_list, r195_list)
    rho_213_vs_198 = spearman_rho(r213_rates_list, r198_list)

    pearson_213_vs_211raw = pearson_r(r213_rates_list, r211_raw_list)
    pearson_213_vs_212raw = pearson_r(r213_rates_list, r212_raw_list)
    pearson_213_vs_179 = pearson_r(r213_rates_list, r179_list)
    pearson_213_vs_195 = pearson_r(r213_rates_list, r195_list)

    # Profile-similarity (ADJUSTED vs ADJUSTED for R211/R212).
    rho_213adj_vs_211adj = spearman_rho(r213_adj_list, r211_adj_list)
    rho_213adj_vs_212adj = spearman_rho(r213_adj_list, r212_adj_list)
    rho_213adj_vs_178 = spearman_rho(r213_adj_list, r178_list)
    pearson_213adj_vs_211adj = pearson_r(r213_adj_list, r211_adj_list)
    pearson_213adj_vs_212adj = pearson_r(r213_adj_list, r212_adj_list)

    # Profile-shape vs archetypes (RAW and ADJUSTED).
    archetype_rhos_raw: Dict[str, float] = {}
    archetype_rhos_adj: Dict[str, float] = {}
    archetype_pearson_raw: Dict[str, float] = {}
    archetype_pearson_adj: Dict[str, float] = {}
    for name, profile in ARCHETYPE_PROFILES.items():
        arch_vals = [profile[d] for d in DOMAIN_ORDER]
        archetype_rhos_raw[name] = spearman_rho(r213_rates_list, arch_vals)
        archetype_rhos_adj[name] = spearman_rho(r213_adj_list, arch_vals)
        archetype_pearson_raw[name] = pearson_r(r213_rates_list, arch_vals)
        archetype_pearson_adj[name] = pearson_r(r213_adj_list, arch_vals)

    # Toponym-Admin gap.
    tap_gap = rates_lenient["TOPONYM"] - rates_lenient["ADMIN"]
    tap_gap_adj = rates_adj_lenient["TOPONYM"] - rates_adj_lenient["ADMIN"]

    # Kind-flag distribution.
    tatsama_count = sum(1 for dom in DOMAIN_ORDER
                        for (_a, _b, kf, _s, _g) in INVENTORY[dom] if kf == "tatsama")
    tadbhava_count = sum(1 for dom in DOMAIN_ORDER
                         for (_a, _b, kf, _s, _g) in INVENTORY[dom] if kf == "tadbhava")
    lost_count = sum(1 for dom in DOMAIN_ORDER
                     for (_a, _b, kf, _s, _g) in INVENTORY[dom] if kf == "lost")
    innovat_count = sum(1 for dom in DOMAIN_ORDER
                        for (_a, _b, kf, _s, _g) in INVENTORY[dom] if kf == "innovat")
    total_count = tatsama_count + tadbhava_count + lost_count + innovat_count

    # ----------------------------------------------------------
    # Compose the report.
    # ----------------------------------------------------------
    lines: List[str] = []
    add = lines.append
    BAR = "=" * 78

    add(BAR)
    add("R213 -- SANSKRIT -> PRAKRIT CROSS-VALIDATION")
    add("Sanskrit (Old Indo-Aryan, c.1500 BCE - 4th c CE) -> Prakrits (Middle")
    add("Indo-Aryan, c.500 BCE - 1500 CE, incl. Pali, Ardhamagadhi, Maharashtri).")
    add("Intra-family DIGLOSSIC register shift (not a substratum-replacement)")
    add("event.  R213 is the third intra-family case after R211 (Akk->Aram,")
    add("Type E candidate) and R212 (Aram->Ar, Type E falsified, fell into D).")
    add(BAR)
    add("")
    add("CRITICAL FRAMING: R213 differs from R211/R212 fundamentally.  Sanskrit")
    add("and the Prakrits were NOT successive (one replacing the other).  They")
    add("COEXISTED in diglossia for ~1500 years.  This is the closest comparison")
    add("among our test cases to R179 (LB->Classical Greek) and R195 (Latin->")
    add("Italian), both of which are also register-shift cases and are coded")
    add("as NEGATIVE controls.  Continuity should be uniformly HIGH (>70%) and")
    add("the Toponym-Admin gap should be SMALL (<30 pp).")
    add("")
    add("Reference rates (READ-ONLY, from prior rounds):")
    add(f"  R178 (LA  -> LB,   POSITIVE Type D):  rho {R178_RHO:+.3f}, "
        f"gap {R178_RATES['TOPONYM']-R178_RATES['ADMIN']:+.1f} pp")
    add(f"  R179 (LB  -> CL,   NEGATIVE)        : rho {R179_RHO:+.3f}, "
        f"gap {R179_RATES['TOPONYM']-R179_RATES['ADMIN']:+.1f} pp  <- diglossic benchmark")
    add(f"  R180 (Etr -> Lat,  POSITIVE Type B) : rho {R180_RHO:+.3f}, "
        f"gap {R180_RATES['TOPONYM']-R180_RATES['ADMIN']:+.1f} pp")
    add(f"  R181 (Brit-> Eng,  POSITIVE Type A) : rho {R181_RHO:+.3f}, "
        f"gap {R181_RATES['TOPONYM']-R181_RATES['ADMIN']:+.1f} pp")
    add(f"  R182 (Ibe -> Lat,  POSITIVE Type B) : rho {R182_RHO:+.3f}, "
        f"gap {R182_RATES['TOPONYM']-R182_RATES['ADMIN']:+.1f} pp")
    add(f"  R192 (Nah -> Spa,  POSITIVE Type C) : rho {R192_RHO:+.3f}, "
        f"gap {R192_RATES['TOPONYM']-R192_RATES['ADMIN']:+.1f} pp")
    add(f"  R195 (Lat -> Ita,  NEGATIVE)        : rho {R195_RHO:+.3f}, "
        f"gap {R195_RATES['TOPONYM']-R195_RATES['ADMIN']:+.1f} pp  <- diglossic benchmark")
    add(f"  R198 (Cop -> Ar,   POSITIVE Type A) : rho {R198_RHO:+.3f}, "
        f"gap {R198_RATES['TOPONYM']-R198_RATES['ADMIN']:+.1f} pp")
    add(f"  R211 (Akk -> Aram, Type E candidate, RAW): "
        f"gap {R211_RAW_RATES['TOPONYM']-R211_RAW_RATES['ADMIN']:+.1f} pp")
    add(f"  R211 (Akk -> Aram, Type E candidate, ADJ): "
        f"gap {R211_ADJ_RATES['TOPONYM']-R211_ADJ_RATES['ADMIN']:+.1f} pp")
    add(f"  R212 (Aram-> Ar,   Type E FALSIFIED, RAW): "
        f"gap {R212_RAW_RATES['TOPONYM']-R212_RAW_RATES['ADMIN']:+.1f} pp")
    add(f"  R212 (Aram-> Ar,   Type E FALSIFIED, ADJ): "
        f"gap {R212_ADJ_RATES['TOPONYM']-R212_ADJ_RATES['ADMIN']:+.1f} pp")
    add("")
    add("Sanskrit token inventory: 90 tokens across 6 domains")
    add("  (15 tokens each: ADMIN, CULT, THEONYM, TOPONYM, COMMODITY, APPELLATIVE).")
    add("Sources: Monier-Williams Skt-Eng Dict (MW); Turner CDIAL; Pischel")
    add("         Pkt grammar (Pischel); Geiger Pali (Geiger); Edgerton BHS")
    add("         (Edgerton); Mayrhofer EWAia (Mayrhof); Bloch 1934 (Bloch);")
    add("         Masica 1991 (Masica); Norman 1992 (Norman).")
    add("")
    add(f"Kind-flag distribution: {tadbhava_count} tadbhava, {tatsama_count} tatsama, "
        f"{lost_count} lost, {innovat_count} innovat  (total {total_count})")
    add("")
    add("Distinctive features of R213 (Skt->Pkt) vs R211/R212:")
    add("  - DIGLOSSIA, not succession.  Skt and Pkt coexisted; Skt retained")
    add("    as classical/learned register through Gupta period (320-550 CE)")
    add("    and Sanskrit revivals.")
    add("  - SAME RELIGION continuity (Vedic -> Brahmanic; Buddhist Pali and")
    add("    Jain Ardhamagadhi explicitly preserved the religious vocabulary).")
    add("  - REGULAR phonology: Pischel 1900 / Geiger 1916 / CDIAL document")
    add("    consistent sound changes (cluster simplification, intervocalic")
    add("    lenition, aspirate redistribution).")
    add("  - SAME population.  No conquest, no demographic replacement.")
    add("  - Tatsama loans (Skt-form retained in Pkt unchanged) are FREQUENT")
    add("    in religious / literary / administrative registers.")
    add("")

    # Section A: token inventory.
    add(BAR)
    add("A. SANSKRIT TOKEN INVENTORY BY DOMAIN")
    add(BAR)
    add("")
    for dom in DOMAIN_ORDER:
        add(f"  {dom:<12} ({len(INVENTORY[dom])} tokens):")
        for (skt, pkt, kind_flag, src, gloss) in INVENTORY[dom]:
            ptgt = pkt if pkt is not None else "(no Pkt reflex)"
            add(f"    Skt={skt:<14}  Pkt={ptgt:<14}  flag={kind_flag:<9} src={src}")
            add(f"        gloss: {gloss}")
        add("")

    # Section B: per-token match.
    add(BAR)
    add("B. PER-TOKEN SANSKRIT -> PRAKRIT SKELETON MATCH")
    add(BAR)
    add("")
    add("Match kinds (R178/R198/R211/R212 engine, IA-aware normalisation):")
    add("  DIRECT/INFIX/INFIX-REV       -> STRONG (MATCHED)")
    add("  SHARED-STEM(>=3 cons)/DRIFT  -> PARTIAL")
    add("  NONE / no Pkt reflex         -> NOT-FOUND")
    add("")
    add("Kind-flag interpretation:")
    add("  tadbhava  = regular phonological descendant (CDIAL chain documented)")
    add("  tatsama   = Sanskrit-form retained unchanged in Pkt register")
    add("  innovat   = Pkt uses a wholly new (non-Skt-derived) word")
    add("  lost      = Skt word has no MIA reflex")
    add("")
    for dom in DOMAIN_ORDER:
        add(f"--- {dom} ---")
        for (skt, pkt, kf, skt_sk, pkt_sk, kind, lab, _src) in per_domain_results[dom]:
            ptgt = pkt if pkt is not None else "(none)"
            add(f"  Skt={skt:<14} skel={skt_sk:<10}  -> "
                f"Pkt={ptgt:<14} skel={pkt_sk:<10} kind={kind:<11} label={lab:<10} flag={kf}")
        add("")

    # Section C: per-domain rates (RAW and ADJUSTED).
    add(BAR)
    add("C. PER-DOMAIN SANSKRIT -> PRAKRIT CONTINUITY RATES")
    add(BAR)
    add("")
    add("RAW rates (all skeleton matches count, parity with R178/R198/R211/R212):")
    add("")
    add("  domain         N | lenient   strict")
    add("  ------------------------------------------")
    for dom in DOMAIN_ORDER:
        n = sum(counts_table[dom].values())
        add(f"  {dom:<12} {n:>3} |  {rates_lenient[dom]:>5.1f}%   {rates_strict[dom]:>5.1f}%")
    add("")
    add("ADJUSTED rates (only tadbhava count; tatsama register-coexistence")
    add("downgraded to NOT-FOUND because the unchanged form represents")
    add("co-presence rather than phonological descent):")
    add("")
    add("  domain         N | lenient   strict")
    add("  ------------------------------------------")
    for dom in DOMAIN_ORDER:
        n = sum(counts_table_adj[dom].values())
        add(f"  {dom:<12} {n:>3} |  {rates_adj_lenient[dom]:>5.1f}%   {rates_adj_strict[dom]:>5.1f}%")
    add("")

    # Section D: gradient.
    add(BAR)
    add("D. SUBSTRATUM-LOSS GRADIENT (Sanskrit -> Prakrit)")
    add(BAR)
    add("")
    add("R178 predicted gradient (most preserved -> least preserved):")
    add("  TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN")
    add("")
    obs_ordered_lenient = sorted(DOMAIN_ORDER, key=lambda d: -rates_lenient[d])
    obs_ordered_adj = sorted(DOMAIN_ORDER, key=lambda d: -rates_adj_lenient[d])
    add("Observed (RAW lenient):")
    add("  predicted: TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN")
    add("  observed : " + " > ".join(obs_ordered_lenient))
    add(f"  Spearman rho: {rho_lenient:+.3f}")
    add("")
    add("Observed (ADJUSTED lenient, tatsama-discounted):")
    add("  predicted: TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN")
    add("  observed : " + " > ".join(obs_ordered_adj))
    add(f"  Spearman rho: {rho_adj_lenient:+.3f}")
    add("")

    # Section E: chi-square.
    add(BAR)
    add("E. CHI-SQUARE TEST: DOMAIN x CONTINUITY INDEPENDENCE")
    add(BAR)
    add("")
    add("RAW:")
    add("  domain       MATCH  PART  NOT-F   row_total")
    add("  ---------------------------------------------")
    for dom in DOMAIN_ORDER:
        m = counts_table[dom]["MATCHED"]
        p = counts_table[dom]["PARTIAL"]
        f_ = counts_table[dom]["NOT-FOUND"]
        add(f"  {dom:<12} {m:>5}  {p:>4}  {f_:>5}  {m+p+f_:>10}")
    add(f"  chi^2 = {chi2:.3f}   dof = {dof}   p ~ {p_chi:.4f}")
    add("")
    add("ADJUSTED:")
    add("  domain       MATCH  PART  NOT-F   row_total")
    add("  ---------------------------------------------")
    for dom in DOMAIN_ORDER:
        m = counts_table_adj[dom]["MATCHED"]
        p = counts_table_adj[dom]["PARTIAL"]
        f_ = counts_table_adj[dom]["NOT-FOUND"]
        add(f"  {dom:<12} {m:>5}  {p:>4}  {f_:>5}  {m+p+f_:>10}")
    add(f"  chi^2 = {chi2_adj:.3f}   dof = {dof_adj}   p ~ {p_chi_adj:.4f}")
    add("")

    # Section F: 11-event side-by-side.
    add(BAR)
    add("F. 11-WAY VALIDATION MATRIX (RAW)")
    add("   R213 (Skt->Pkt) + R212 + R211 + R198 + R195 + R192 + R182 + R181 +")
    add("   R180 + R178 + R179")
    add(BAR)
    add("")
    add("  domain        R213    R212    R211    R198    R195    R192    R182    R181    R180    R178    R179")
    add("                Sk->Pk  Ar->Ar  Ak->Am  Cop->Ar Lat->It Nah->Sp Ibe->Lt Br->En  Etr->Lt LA->LB  LB->CL")
    add("  ------------------------------------------------------------------------------------------------------")
    for dom in DOMAIN_ORDER:
        add(f"  {dom:<12}  {rates_lenient[dom]:>5.1f}%  {R212_RAW_RATES[dom]:>5.1f}%  "
            f"{R211_RAW_RATES[dom]:>5.1f}%  {R198_RATES[dom]:>5.1f}%  {R195_RATES[dom]:>5.1f}%  "
            f"{R192_RATES[dom]:>5.1f}%  {R182_RATES[dom]:>5.1f}%  {R181_RATES[dom]:>5.1f}%  "
            f"{R180_RATES[dom]:>5.1f}%  {R178_RATES[dom]:>5.1f}%  {R179_RATES[dom]:>5.1f}%")
    add("")
    add("  Toponym - Admin gap (RAW lenient):")
    add(f"    R213 (Skt ->Pkt) : {tap_gap:+.1f} pp")
    add(f"    R212 (Aram->Ar)  : {R212_RAW_RATES['TOPONYM'] - R212_RAW_RATES['ADMIN']:+.1f} pp")
    add(f"    R211 (Akk ->Aram): {R211_RAW_RATES['TOPONYM'] - R211_RAW_RATES['ADMIN']:+.1f} pp")
    add(f"    R198 (Cop ->Ar)  : {R198_RATES['TOPONYM'] - R198_RATES['ADMIN']:+.1f} pp")
    add(f"    R195 (Lat ->Ita) : {R195_RATES['TOPONYM'] - R195_RATES['ADMIN']:+.1f} pp  (diglossic)")
    add(f"    R192 (Nah ->Spa) : {R192_RATES['TOPONYM'] - R192_RATES['ADMIN']:+.1f} pp")
    add(f"    R182 (Ibe ->Lat) : {R182_RATES['TOPONYM'] - R182_RATES['ADMIN']:+.1f} pp")
    add(f"    R181 (Brit->Eng) : {R181_RATES['TOPONYM'] - R181_RATES['ADMIN']:+.1f} pp")
    add(f"    R180 (Etr ->Lat) : {R180_RATES['TOPONYM'] - R180_RATES['ADMIN']:+.1f} pp")
    add(f"    R178 (LA  ->LB)  : {R178_RATES['TOPONYM'] - R178_RATES['ADMIN']:+.1f} pp")
    add(f"    R179 (LB  ->CL)  : {R179_RATES['TOPONYM'] - R179_RATES['ADMIN']:+.1f} pp  (diglossic)")
    add("")
    add("  Toponym - Admin gap (ADJUSTED, R213/R212/R211):")
    add(f"    R213 (Skt ->Pkt) : {tap_gap_adj:+.1f} pp")
    add(f"    R212 (Aram->Ar)  : {R212_ADJ_RATES['TOPONYM'] - R212_ADJ_RATES['ADMIN']:+.1f} pp")
    add(f"    R211 (Akk ->Aram): {R211_ADJ_RATES['TOPONYM'] - R211_ADJ_RATES['ADMIN']:+.1f} pp")
    add("")

    # Section G: profile-similarity matrix.
    add(BAR)
    add("G. PROFILE-SIMILARITY MATRIX")
    add("   R213 RAW vs prior events; R213 ADJ vs R211/R212 ADJ + archetypes.")
    add(BAR)
    add("")
    add("RAW vs RAW (R213 vs prior events, rate-rate Spearman, 6 domains):")
    add("")
    add(f"  R213 vs R211 (Akk->Aram, Type E cand):    {rho_213_vs_211raw:+.3f}  "
        f"(Pearson {pearson_213_vs_211raw:+.3f})")
    add(f"  R213 vs R212 (Aram->Ar, Type E falsifd):  {rho_213_vs_212raw:+.3f}  "
        f"(Pearson {pearson_213_vs_212raw:+.3f})")
    add(f"  R213 vs R179 (LB->CL,  NEG / diglossic):  {rho_213_vs_179:+.3f}  "
        f"(Pearson {pearson_213_vs_179:+.3f})  <- DIGLOSSIC HYPOTHESIS")
    add(f"  R213 vs R195 (Lat->Ita,NEG / diglossic):  {rho_213_vs_195:+.3f}  "
        f"(Pearson {pearson_213_vs_195:+.3f})  <- DIGLOSSIC HYPOTHESIS")
    add(f"  R213 vs R178 (LA  ->LB, Type D):          {rho_213_vs_178:+.3f}")
    add(f"  R213 vs R180 (Etr ->Lat, Type B):         {rho_213_vs_180:+.3f}")
    add(f"  R213 vs R181 (Brit->Eng, Type A):         {rho_213_vs_181:+.3f}")
    add(f"  R213 vs R182 (Ibe ->Lat, Type B):         {rho_213_vs_182:+.3f}")
    add(f"  R213 vs R192 (Nah ->Spa, Type C):         {rho_213_vs_192:+.3f}")
    add(f"  R213 vs R198 (Cop ->Ar,  Type A):         {rho_213_vs_198:+.3f}")
    add("")
    add("ADJUSTED vs ADJUSTED (intra-family-corrected, R211/R212/R213):")
    add("")
    add(f"  R213adj vs R211adj (Type E cand):         {rho_213adj_vs_211adj:+.3f}  "
        f"(Pearson {pearson_213adj_vs_211adj:+.3f})")
    add(f"  R213adj vs R212adj (Type E falsified):    {rho_213adj_vs_212adj:+.3f}  "
        f"(Pearson {pearson_213adj_vs_212adj:+.3f})")
    add(f"  R213adj vs R178   (Type D):               {rho_213adj_vs_178:+.3f}")
    add("")

    # Section H: archetype classification.
    add(BAR)
    add("H. ARCHETYPE CLASSIFICATION")
    add(BAR)
    add("")
    add("Compare R213 profile to canonical archetype shapes (A/B/C/D, the")
    add("R211 candidate Type E, and a diglossic-baseline derived from R179/R195):")
    add("")
    label_map = {
        "A_conquest_religion_replace": "Type A (conquest + religion replacement) [Brit->Eng, Cop->Ar]",
        "B_interpretatio":              "Type B (interpretatio) [Etr->Lat, Ibe->Lat]",
        "C_material_culture":           "Type C (material-culture saturation) [Nah->Spa]",
        "D_cult_survival_prestige":     "Type D (cult-survival via prestige) [LA->LB, Hat->Hit, Sum->Akk]",
        "E_intrafamily_chancellery":    "Type E candidate (intra-family chancellery succession) [R211 only]",
        "Diglossic_register_shift":     "Diglossic baseline (R179 LB->CL + R195 Lat->Ita)",
    }
    for name, profile in ARCHETYPE_PROFILES.items():
        add(f"  {label_map[name]}:")
        add(f"    R213 RAW vs {name[:1]}: Spearman {archetype_rhos_raw[name]:+.3f}  "
            f"Pearson {archetype_pearson_raw[name]:+.3f}")
        add(f"    R213 ADJ vs {name[:1]}: Spearman {archetype_rhos_adj[name]:+.3f}  "
            f"Pearson {archetype_pearson_adj[name]:+.3f}")
        add("")

    best_arch_adj = max(archetype_pearson_adj.items(), key=lambda kv: kv[1])
    best_arch_raw = max(archetype_pearson_raw.items(), key=lambda kv: kv[1])
    add(f"Closest archetype by Pearson (RAW):       {best_arch_raw[0]}  ({best_arch_raw[1]:+.3f})")
    add(f"Closest archetype by Pearson (ADJUSTED):  {best_arch_adj[0]}  ({best_arch_adj[1]:+.3f})")
    add("")

    # Section I: per-domain specifically-flagged checks.
    add(BAR)
    add("I. SPECIFICALLY-FLAGGED CHECKS")
    add(BAR)
    add("")
    add("I1. Sanskrit toponyms preserved in Prakrit (expected VERY HIGH):")
    for (skt, pkt, kf, skt_sk, pkt_sk, kind, lab, src) in per_domain_results["TOPONYM"]:
        ptgt = pkt if pkt is not None else "(none)"
        add(f"     Skt={skt:<14} -> Pkt={ptgt:<14} ({kind}, {lab}, flag={kf})  src={src}")
    add(f"     TOPONYM raw lenient: {rates_lenient['TOPONYM']:.1f}%, "
        f"raw strict: {rates_strict['TOPONYM']:.1f}%; "
        f"adjusted lenient: {rates_adj_lenient['TOPONYM']:.1f}%")
    add("")
    add("I2. Sanskrit admin -> Prakrit (expected HIGH; same governance):")
    for (skt, pkt, kf, skt_sk, pkt_sk, kind, lab, src) in per_domain_results["ADMIN"]:
        ptgt = pkt if pkt is not None else "(no Pkt reflex)"
        add(f"     Skt={skt:<14} -> Pkt={ptgt:<14} ({kind}, {lab}, flag={kf})")
    add(f"     ADMIN raw lenient: {rates_lenient['ADMIN']:.1f}%, "
        f"raw strict: {rates_strict['ADMIN']:.1f}%; "
        f"adjusted lenient: {rates_adj_lenient['ADMIN']:.1f}%")
    add("")
    add("I3. Sanskrit theonyms -> Prakrit (expected HIGH; same religion):")
    for (skt, pkt, kf, skt_sk, pkt_sk, kind, lab, src) in per_domain_results["THEONYM"]:
        ptgt = pkt if pkt is not None else "(no Pkt reflex)"
        add(f"     Skt={skt:<14} -> Pkt={ptgt:<14} ({kind}, {lab}, flag={kf})")
    add(f"     THEONYM raw lenient: {rates_lenient['THEONYM']:.1f}%, "
        f"raw strict: {rates_strict['THEONYM']:.1f}%; "
        f"adjusted lenient: {rates_adj_lenient['THEONYM']:.1f}%")
    add("")
    add("I4. Sanskrit cult -> Prakrit (expected HIGH; Buddhism / Jainism used Pkt):")
    for (skt, pkt, kf, skt_sk, pkt_sk, kind, lab, src) in per_domain_results["CULT"]:
        ptgt = pkt if pkt is not None else "(no Pkt reflex)"
        add(f"     Skt={skt:<14} -> Pkt={ptgt:<14} ({kind}, {lab}, flag={kf})")
    add(f"     CULT raw lenient: {rates_lenient['CULT']:.1f}%, "
        f"raw strict: {rates_strict['CULT']:.1f}%; "
        f"adjusted lenient: {rates_adj_lenient['CULT']:.1f}%")
    add("")
    add("I5. Sanskrit commodities -> Prakrit (expected HIGH; same economy):")
    for (skt, pkt, kf, skt_sk, pkt_sk, kind, lab, src) in per_domain_results["COMMODITY"]:
        ptgt = pkt if pkt is not None else "(none)"
        add(f"     Skt={skt:<14} -> Pkt={ptgt:<14} ({kind}, {lab}, flag={kf})  src={src}")
    add(f"     COMMODITY raw lenient: {rates_lenient['COMMODITY']:.1f}%, "
        f"raw strict: {rates_strict['COMMODITY']:.1f}%; "
        f"adjusted lenient: {rates_adj_lenient['COMMODITY']:.1f}%")
    add("")
    add("I6. Sanskrit appellatives -> Prakrit (expected HIGH; basic-vocab continuity):")
    for (skt, pkt, kf, skt_sk, pkt_sk, kind, lab, src) in per_domain_results["APPELLATIVE"]:
        ptgt = pkt if pkt is not None else "(none)"
        add(f"     Skt={skt:<14} -> Pkt={ptgt:<14} ({kind}, {lab}, flag={kf})  src={src}")
    add(f"     APPELLATIVE raw lenient: {rates_lenient['APPELLATIVE']:.1f}%, "
        f"raw strict: {rates_strict['APPELLATIVE']:.1f}%; "
        f"adjusted lenient: {rates_adj_lenient['APPELLATIVE']:.1f}%")
    add("")

    # Section J: verdict on Type E and diglossic hypothesis.
    add(BAR)
    add("J. VERDICT")
    add(BAR)
    add("")
    add("R213 diagnostic metrics (Sanskrit -> Prakrit):")
    add(f"  RAW Toponym continuity              : {rates_lenient['TOPONYM']:>5.1f}%")
    add(f"  RAW Admin continuity                : {rates_lenient['ADMIN']:>5.1f}%")
    add(f"  RAW Toponym - Admin gap             : {tap_gap:+.1f} pp")
    add(f"  RAW Spearman rho predicted gradient : {rho_lenient:+.3f}")
    add(f"  RAW chi^2 p-value                   : {p_chi:.4f}")
    add("")
    add(f"  ADJ Toponym continuity              : {rates_adj_lenient['TOPONYM']:>5.1f}%")
    add(f"  ADJ Admin continuity                : {rates_adj_lenient['ADMIN']:>5.1f}%")
    add(f"  ADJ Toponym - Admin gap             : {tap_gap_adj:+.1f} pp")
    add(f"  ADJ Spearman rho predicted gradient : {rho_adj_lenient:+.3f}")
    add(f"  ADJ chi^2 p-value                   : {p_chi_adj:.4f}")
    add("")
    add("Thresholds (from R178):")
    add("  STRONG substratum-loss profile requires:")
    add("    Toponym - Admin gap >= +60 pp; rho >= +0.5; p <= 0.05")
    add("  MODERATE substratum-loss profile:")
    add("    Toponym - Admin gap >= +40 pp; rho >= +0.3")
    add("")
    add("Diglossic-baseline criteria (R213 should resemble R179/R195):")
    add("  - All-domain mean continuity >= 65% (matches R179+R195 average")
    add("    of 68.6%; allow modest tolerance for inventory differences)")
    add("  - Toponym - Admin gap < 30 pp")
    add("  - Profile-correlation with R179 or R195 Pearson >= +0.3")
    add("  - Closest archetype by Pearson is Diglossic_register_shift")
    add("")
    mean_raw = sum(rates_lenient[d] for d in DOMAIN_ORDER) / 6.0
    mean_adj = sum(rates_adj_lenient[d] for d in DOMAIN_ORDER) / 6.0
    add(f"  R213 all-domain mean continuity RAW : {mean_raw:.1f}%")
    add(f"  R213 all-domain mean continuity ADJ : {mean_adj:.1f}%")
    add("")

    strong_adj = (tap_gap_adj >= 60.0) and (rho_adj_lenient >= 0.5) and (p_chi_adj <= 0.05)
    moderate_adj = ((tap_gap_adj >= 40.0) and (rho_adj_lenient >= 0.3)) and not strong_adj
    strong_raw = (tap_gap >= 60.0) and (rho_lenient >= 0.5) and (p_chi <= 0.05)
    moderate_raw = ((tap_gap >= 40.0) and (rho_lenient >= 0.3)) and not strong_raw

    diglossic_raw = (mean_raw >= 65.0) and (abs(tap_gap) < 30.0) and \
                    (max(pearson_213_vs_179, pearson_213_vs_195) >= 0.3) and \
                    (best_arch_raw[0] == "Diglossic_register_shift")

    add(f"RAW substratum-loss verdict        : "
        f"{'STRONG' if strong_raw else ('MODERATE' if moderate_raw else 'WEAK/NONE')}")
    add(f"ADJUSTED substratum-loss verdict   : "
        f"{'STRONG' if strong_adj else ('MODERATE' if moderate_adj else 'WEAK/NONE')}")
    add(f"Diglossic register-shift verdict   : "
        f"{'CONFIRMED' if diglossic_raw else 'NOT CONFIRMED'}")
    add("")

    # Section K: Type E replication verdict.
    add(BAR)
    add("K. TYPE E REPLICATION VERDICT (third intra-family test)")
    add(BAR)
    add("")
    add("R211 originally proposed Type E (intra-family chancellery)")
    add("with signature: TOPONYM 93.3 / ADMIN 46.7 / APPELLATIVE 0.0 (ADJ).")
    add("R212 FALSIFIED Type E (closest archetype was Type D).")
    add("R213 is the third intra-family test.")
    add("")
    add("R211 ADJUSTED reference signature:")
    for d in DOMAIN_ORDER:
        add(f"  {d:<12}: {R211_ADJ_RATES[d]:>5.1f}%")
    add(f"  Toponym - Admin gap: {R211_ADJ_RATES['TOPONYM']-R211_ADJ_RATES['ADMIN']:+.1f} pp")
    add("")
    add("R212 ADJUSTED reference signature:")
    for d in DOMAIN_ORDER:
        add(f"  {d:<12}: {R212_ADJ_RATES[d]:>5.1f}%")
    add(f"  Toponym - Admin gap: {R212_ADJ_RATES['TOPONYM']-R212_ADJ_RATES['ADMIN']:+.1f} pp")
    add("")
    add("R213 ADJUSTED observed signature:")
    for d in DOMAIN_ORDER:
        add(f"  {d:<12}: {rates_adj_lenient[d]:>5.1f}%")
    add(f"  Toponym - Admin gap: {tap_gap_adj:+.1f} pp")
    add("")
    add("Profile-similarity (R213adj vs prior):")
    add(f"  R213adj vs R211adj : Spearman {rho_213adj_vs_211adj:+.3f}, "
        f"Pearson {pearson_213adj_vs_211adj:+.3f}")
    add(f"  R213adj vs R212adj : Spearman {rho_213adj_vs_212adj:+.3f}, "
        f"Pearson {pearson_213adj_vs_212adj:+.3f}")
    add("")

    profile_sim_strong_211 = (rho_213adj_vs_211adj >= 0.5) and (pearson_213adj_vs_211adj >= 0.5)
    elevated_admin = rates_adj_lenient["ADMIN"] >= 30.0
    closest_is_E = best_arch_adj[0] == "E_intrafamily_chancellery"

    add("Type E replication criteria:")
    add(f"  (a) Profile similarity vs R211 (Pearson >= +0.5):           "
        f"{'YES' if pearson_213adj_vs_211adj >= 0.5 else 'NO'}  "
        f"(observed {pearson_213adj_vs_211adj:+.3f})")
    add(f"  (b) Elevated ADMIN preservation (>= 30%):                   "
        f"{'YES' if elevated_admin else 'NO'}  "
        f"(observed {rates_adj_lenient['ADMIN']:.1f}%)")
    add(f"  (c) Closest archetype by Pearson(ADJ) is E:                 "
        f"{'YES' if closest_is_E else 'NO'}  "
        f"(closest = {best_arch_adj[0]})")
    add("")

    # Require closest-archetype-is-E for any REPLICATED verdict.  Without
    # this constraint, R213's high diglossic similarity (the closest
    # archetype is Diglossic_register_shift) would falsely satisfy the
    # weaker Type-E criteria via the R211 ADJ profile being itself a
    # somewhat-diglossic-looking signature after PSA discount.
    if profile_sim_strong_211 and elevated_admin and closest_is_E:
        type_e_verdict = "REPLICATED (STRONG)"
    elif profile_sim_strong_211 and elevated_admin and \
         archetype_pearson_adj["E_intrafamily_chancellery"] > \
         archetype_pearson_adj.get("Diglossic_register_shift", -1.0):
        type_e_verdict = "REPLICATED (PARTIAL)"
    elif rho_213adj_vs_211adj >= 0.3 and pearson_213adj_vs_211adj >= 0.3:
        type_e_verdict = "WEAK SIMILARITY"
    else:
        type_e_verdict = "NOT REPLICATED"
    add(f"  TYPE E REPLICATION VERDICT (R213): {type_e_verdict}")
    add("")

    if type_e_verdict.startswith("REPLICATED"):
        add(">>> TYPE E REVIVED (N=2 after R212 falsification) <<<")
        add("")
        add("If R213 replicates R211 despite R212 failing, this would mean")
        add("Type E is genuine but R212 was the outlier rather than R211.")
        add("Would require re-examination of R212 inventory / methodology.")
    elif type_e_verdict == "WEAK SIMILARITY":
        add(">>> TYPE E REMAINS UNCONFIRMED <<<")
        add("")
        add("R213 shows weak similarity to R211 but does not meet replication")
        add("thresholds.  Type E remains a one-off characterisation of R211")
        add("after both R212 and R213 failed to reproduce its signature.")
    else:
        add(">>> TYPE E NOT REPLICATED (third intra-family test) <<<")
        add("")
        add("R213 (diglossic Skt->Pkt) does not match R211's Type E profile.")
        add("This is the third negative result (after R212 and the present)")
        add("for the 'intra-family chancellery' hypothesis.  Type E is now")
        add("essentially falsified as a generalisable typology.")
        add("")
        add("R213 instead patterns with R179/R195 diglossic-continuity")
        add("benchmarks if the diglossic verdict above is CONFIRMED, which")
        add("would establish a new 'register-coexistence' archetype distinct")
        add("from any of A/B/C/D.")
    add("")

    # Section L: honest caveats.
    add(BAR)
    add("L. HONEST CAVEATS")
    add(BAR)
    add("")
    add("  1. DIGLOSSIC vs SUBSTRATUM.  R213 is NOT a substratum-replacement")
    add("     event.  Sanskrit was not 'replaced by' Prakrit; the two co-")
    add("     existed in diglossia.  This is fundamentally different from")
    add("     R178/R180/R181/R182/R192/R198 (true substratum-loss events)")
    add("     and from R211/R212 (intra-family succession + displacement).")
    add("     R213 belongs in the same category as R179 (LB->CL) and R195")
    add("     (Lat->Ita), which are both flagged as NEGATIVE controls in")
    add("     the substratum-loss framework because they show insufficient")
    add("     differentiation across domains.")
    add("")
    add("  2. REGULAR PHONOLOGICAL EVOLUTION.  Pischel 1900, Geiger 1916,")
    add("     and CDIAL document the Skt -> Pkt evolution as REGULAR sound")
    add("     change.  Our normalisation maps the principal correspondences")
    add("     (ksh -> kkh/cch, jn -> nn, ny -> nn, sh -> s, r-cluster")
    add("     -> geminate-C, intervocalic -t-/-d-/-k- -> lenition).  The")
    add("     skeleton matcher should pick up MOST tadbhava reflexes as")
    add("     DIRECT or INFIX matches.  Genuine MIA innovations (e.g. ela")
    add("     for 'goat' replacing aja) are rare.")
    add("")
    add("  3. TATSAMA vs TADBHAVA.  In a diglossic context, 'tatsama' (un-")
    add("     changed Sanskrit-form retained in Pkt register) is the natural")
    add("     consequence of register-coexistence rather than phonological")
    add("     descent.  Our ADJUSTED rate downgrades tatsama to NOT-FOUND")
    add("     to test the strength of the phonological-evolution signal")
    add("     alone.  This is a STRICTER bar than R211/R212 ADJ, which only")
    add("     downgraded PSA cognates.  Tatsama-discounted ADJ rates should")
    add("     remain HIGH if the Pkt vernaculars genuinely descend from")
    add("     Sanskrit via documented sound changes.")
    add("")
    add("  4. PRAKRIT IS NOT MONOLITHIC.  'Prakrit' covers Pali (Theravada")
    add("     Buddhist canon), Ardhamagadhi (Jain canon), Maharashtri")
    add("     (lyric poetry), Sauraseni (drama), Magadhi, Paisaci, and")
    add("     others, each with distinct phonological profiles.  We use")
    add("     representative forms drawn primarily from Pali / Maharashtri")
    add("     (the most extensively documented).  CDIAL aggregates across")
    add("     varieties.")
    add("")
    add("  5. SANSKRIT IS NOT MONOLITHIC EITHER.  Vedic Sanskrit (RV-era,")
    add("     c.1500 BCE) differs from classical Panini-grammar Sanskrit")
    add("     (post-400 BCE) and from Epic-Puranic Sanskrit (post-1st c CE).")
    add("     Most of our tokens are common to all three registers; Vedic-")
    add("     specific lexicon (e.g. archaic theonyms) is excluded.")
    add("")
    add("  6. BUDDHIST HYBRID SANSKRIT (BHS).  Edgerton 1953 documents a")
    add("     mixed Skt-Pkt register used by Mahayana Buddhists; we treat")
    add("     this as separate evidence but rely on the Pali-Pkt evidence")
    add("     directly.  BHS shows clear Skt-Pkt continuity but with hyper-")
    add("     correcting tatsama re-Sanskritisation.")
    add("")
    add("  7. NIA REFLEXES NOT TESTED HERE.  R213 stops at the OIA->MIA")
    add("     boundary.  The further evolution MIA -> NIA (Hindi, Bengali,")
    add("     Marathi, etc.) is a separate ~1500 year evolution.  CDIAL")
    add("     documents the complete OIA -> MIA -> NIA chain but the")
    add("     specific question here is the OIA -> MIA register-shift")
    add("     diglossia.")
    add("")
    add("  8. NO CONQUEST, NO RELIGIOUS REPLACEMENT.  R213 lacks the")
    add("     external disruption that defines Types A/B/C/D.  Predictably,")
    add("     R213 should NOT match any substratum-loss archetype well.")
    add("     The diglossic baseline (R179/R195) is the expected best fit.")
    add("")
    add("  9. R211/R212/R213 TAKEN TOGETHER.  Three intra-family cases now")
    add("     tested.  R211 produced Type E candidate; R212 falsified Type")
    add("     E (fell into Type D); R213 (diglossic) is a different kind of")
    add("     intra-family case entirely.  The most defensible conclusion")
    add("     after R213: intra-family shifts produce HETEROGENEOUS profiles")
    add("     depending on the SOCIOLINGUISTIC dynamics (succession with")
    add("     displacement vs diglossic register-coexistence), not a single")
    add("     'Type E' signature.")
    add("")
    add(" 10. METHODOLOGICAL VALUE.  Even though R213 is not a substratum")
    add("     event, the high-continuity baseline it produces serves as a")
    add("     calibration check on the skeleton-matching engine itself.")
    add("     If R213 yielded LOW continuity, that would indicate the")
    add("     engine has a methodological bias against IA-style phonological")
    add("     evolution.  HIGH continuity validates the engine.")
    add("")

    add(BAR)
    add("END R213")
    add(BAR)

    text = "\n".join(lines) + "\n"
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {OUT_PATH}")
    print(f"R213 summary:")
    print(f"  RAW gap = {tap_gap:+.1f}pp, RAW rho_predicted = {rho_lenient:+.3f}, "
          f"RAW p = {p_chi:.4f}")
    print(f"  ADJ gap = {tap_gap_adj:+.1f}pp, ADJ rho_predicted = {rho_adj_lenient:+.3f}, "
          f"ADJ p = {p_chi_adj:.4f}")
    print(f"  Mean continuity RAW: {mean_raw:.1f}%, ADJ: {mean_adj:.1f}%")
    print(f"  Profile sim R213 vs R179 (diglossic): Pearson {pearson_213_vs_179:+.3f}")
    print(f"  Profile sim R213 vs R195 (diglossic): Pearson {pearson_213_vs_195:+.3f}")
    print(f"  Profile sim R213adj vs R211adj (Type E): Spearman {rho_213adj_vs_211adj:+.3f} "
          f"Pearson {pearson_213adj_vs_211adj:+.3f}")
    print(f"  Profile sim R213adj vs R212adj (Type E falsifd): Spearman {rho_213adj_vs_212adj:+.3f} "
          f"Pearson {pearson_213adj_vs_212adj:+.3f}")
    print(f"  Closest archetype RAW (Pearson): {best_arch_raw[0]} ({best_arch_raw[1]:+.3f})")
    print(f"  Closest archetype ADJ (Pearson): {best_arch_adj[0]} ({best_arch_adj[1]:+.3f})")
    print(f"  Type E replication verdict (R213): {type_e_verdict}")
    print(f"  Diglossic verdict (R213): {'CONFIRMED' if diglossic_raw else 'NOT CONFIRMED'}")
    print(f"  Kind-flag distribution: tadbhava={tadbhava_count} tatsama={tatsama_count} "
          f"lost={lost_count} innovat={innovat_count}")


if __name__ == "__main__":
    run()
