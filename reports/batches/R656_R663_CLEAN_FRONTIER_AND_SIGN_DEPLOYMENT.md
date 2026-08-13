# R656–R663 — clean frontier, mixed-sign deployment, and `*118`

## Executive result

R655's 93 clean-core entries are not 93 corpus-hapax types and they are not
uniformly blocked on an absent sign catalogue.

- **93 token occurrences = 85 exact types.** Eight exact types occur twice;
  seven recur on independent physical objects and `*659` repeats only across
  two faces of the Malia bar MA10.
- The seven independent repeat pairs are perfectly stable at broad support
  level: nodule, roundel, vessel, or inked inscription. Random pair-label
  assignment among their fourteen support positions gives an exact tail of
  **45 / 135,135 = 1 / 3,003 ≈ 0.000333**. This is exploratory evidence for a
  support-conditioned low-frequency label system, not seven translations.
- The 84 `*NNN`-bearing clean-core occurrences contain 55 numbered sign IDs
  and 93 numbered-sign occurrences. R620 already codepoint-maps **48/55 sign
  IDs and 86/93 occurrences**. **77/84 tokens are fully codepoint-mapped.**
  Only seven singleton signs are absent from the empirical crosswalk:
  `*347`, `*356`, `*357`, `*359`, `*360`, `*801`, and `*809`.
- Five high-burden mapped signs — `*301`, `*306`, `*118`, `*314`, and `*47` —
  are mobile across multiple strings, sites, supports, and token positions.
  `*333` behaves as an initial compositional base; `*805` is restricted to
  Khania roundels. The top ten mapped signs touch **42/84 = 50%** of the
  star-bearing clean frontier.

## R656 — recurrence correction

R559 defines its recurrence flag as frequency **at least three**. Therefore
"open" in R559/R646 means **below the registered recurrence threshold**, not
"occurs once". The R646/R655 descriptions "corpus-unrepeated" and "rare or
unique signs" are retired.

```text
93 clean-core occurrences
  -> 85 exact token types
     -> 77 hapax types
     -> 8 frequency-2 types
        -> 7 independent repeats, all support-conditioned
        -> 1 same-object face repeat
```

## R657 — support-conditioned repeats

| exact type | frozen support class | candidate ceiling |
|---|---|---|
| `*301-*301` | nodule | identity-tag expression candidate |
| `*82` | nodule | identity-tag expression candidate |
| `*805-MI` | roundel | roundel category-label candidate |
| `*338` | roundel | roundel category-label candidate |
| `QI` | roundel | roundel category-label/abbreviation candidate |
| `PU2` | vessel | vessel mark or label candidate |
| `*306-TA-JE` | inked inscription | isolated label or formula candidate |

Every item remains OPAQUE. P38 predicts support-class replication for the next
independent occurrence.

## R658–R659 — sign catalogue and priority

The frontier is primarily **unvalued**, not uncatalogued. Seven signs are true
R620 crosswalk gaps. The priority mapped signs are:

- mobile compositional: `*301`, `*306`, `*118`, `*314`, `*47`;
- initial compositional base: `*333`;
- support-restricted label base: `*805`.

P39 freezes those deployment expectations for future evidence.

## R660 — the logography index is assumption-sensitive

R530 classed every hyphenated generic-`*NNN` plus syllabic token as PHONO.
There are **183 such occurrences, 146 types, and 139 documents**; 79 are
immediately followed by a numeral. Transparent alternatives move the
corpus-wide logography index:

| analysis | index |
|---|---:|
| R530 primary: all STAR+SYLL = PHONO | 0.4492 |
| hold STAR+SYLL out | 0.4859 |
| split each into one LOGO + one PHONO unit | 0.4879 |
| treat complete token as logogram-based/morphographic | 0.5248 |

The major support gradient remains stable under all four analyses. The single
0.449 point estimate does not; it must be reported with the 0.486–0.525
structural sensitivity until mixed base–adjunct notation is resolved.

## R661 — full-corpus deployment modes

`*301`, `*306`, `*118`, and `*47` occur both standalone and in multi-sign
expressions. `*314` is word-mobile with one standalone occurrence; `*333` is a
word-initial base; `*805` is a support-restricted word base. All seven have
stable unique R620 codepoint mappings. P40 freezes the plate-level identity
check across modes.

## R662 — held-out sign-deployment classifier

A nearest-centroid classifier trained only on **57 known syllabogram-inventory
signs** and **9 named commodity/object logograms**, using 17 deployment rates,
reaches:

```text
leave-one-sign-out balanced accuracy: 0.918129
confusion: 54/57 syllabograms and 8/9 named logograms correct
10,000-label-permutation p: 0.00009999
```

Generic `*NNN` signs are excluded from training. Targets are bootstrapped over
their own occurrences and must remain inside the calibrated control domain.
Only `*118` passes:

```text
*118 -> SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT
```

This means **word-bound/syllabogram-control-like use**, not a sound value.
`*306` and `*47` are in-domain but ambiguous. `*301`, `*314`, `*333`, and
`*805` are out of distribution and the classifier abstains. The held-out
errors `NI`, `QA2`, and `QI` demonstrate why the label is about deployment,
not intrinsic type: known syllabogram signs can be used logographically.

## R663 — `*118` dossier

`*118` has 26 corpus sign occurrences in 24 records:

```text
3 standalone — all directly quantified
23 word-bound: 2 initial, 3 medial, 18 final
```

Repeated complete forms:

- `DA-SI-*118` ×4;
- `*21F-*118` ×3, crossing Khania/Zakros and tablet/vessel support;
- `I-QA-*118` ×2;
- standalone `*118` ×3 at Haghia Triada and Knossos.

Twelve terminal `-*118` types yield four bare-attested stems. That is not
unusually high among all generic-star terminal extensions
(hypergeometric p = **0.990678**). Its three repeated complete forms are
suggestive but do not pass the registered test (p = **0.085314**).

Verdict:

```text
DUAL_DEPLOYMENT_CONFIRMED
PRODUCTIVE_SUFFIX_NOT_IDENTIFIED
```

Competing explanations remain phonographic/logographic polyvalence, a bound
morphographic or classifier element, and palaeographic conflation. P41 predicts
that a new `*21F-*118` remains animal/commodity-contextual; P42 asks whether
plate collation preserves one sign identity across standalone and bound uses.

## Firewall

No sound value, English gloss, lexical READ, named grammatical category, or
language-affiliation probability changes in R656–R663.
