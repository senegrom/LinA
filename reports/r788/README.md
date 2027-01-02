# R788: the files of this round

The design: `docs/R788_BY_SIGN_OR_BY_SEAL_REGISTRATION.md`. The program: `analysis/r788_by_sign_or_by_seal.py`.

- `how_to_read.md`: the sheet for the two readers of Halbherr's article. They get nothing else.
- `lumps_today.tsv`: the lumps with a sign under each seal, entry by entry; counts alone. The program makes it from
  J. Younger's page (`--table`), which is not in the repository.
- `room_13_by_seal.tsv`: how many lumps of each seal lay in room 13 (B. Montecchi 2019, 348-351).
- `known_cases.json`: made-up rooms and Linear B (`--known-case`; the tablets of DAMOS are not in the repository).
- After the readers: `halbherr_1903.tsv`; after the one run: `by_sign_or_by_seal.json`.

## known_cases.json

*Made up*: 400 rooms of each kind. A pull *z* gives a favoured sign the odds e^*z* to go to room 13 and a sign held back
e^-*z*; which signs are favoured is drawn anew for each room. `of 100 lumps in room 13` says how many of the lumps of
such signs lay there (pieces without a seal left out); `labels` how many of 100 rooms get BY_SIGN_TOO, OPEN, SEAL_ALONE;
`yes as suits best` how many get a yes even if the pieces without a seal are given to the seals as suits the numbers
best; `every p as large as` is what the sentence on strong sorting is taken from. Kinds that the registration only
mentions, or leaves out:

| kind | BY_SIGN_TOO | OPEN | SEAL_ALONE |
|---|---:|---:|---:|
| `the seal alone, the rest any lumps` | 0.0 | 24.5 | 75.5 |
| `the seal alone, the rest first from AT 95, 19, 116` | 0.0 | 85.5 | 14.5 |
| `the seal alone, the rest first from AT 19, 116, 27` | 1.8 | 69.8 | 28.5 |
| `the seal alone, the rest first from AT 13, 9, 45` | 1.8 | 24.8 | 73.5 |
| `the seal alone, 20 SI taken for KU` | 0.0 | 99.5 | 0.5 |
| `the seal alone, 20 KA taken for RO` | 41.0 | 52.2 | 6.8 |
| `two against two, pull 1.25` | 79.2 | 20.8 | 0.0 |
| `two against two, pull 1.0, the rest any lumps` | 87.0 | 13.0 | 0.0 |
| `two against two, pull 1.0, a tenth misread` | 42.2 | 56.0 | 1.8 |
| `one of the four alone, pull 1.5` | 25.0 | 59.2 | 15.8 |
| `430 pieces, the seal alone` | 0.0 | 15.5 | 84.5 |
| `430 pieces, two against two, pull 1.0` | 79.0 | 21.0 | 0.0 |

*Linear B*: the tablets of the hands that wrote in both places, the four commonest series as KU, KA, RO and SI are ours
(the first and the fourth are one class). For each place with 20 or more tablets of these series: of 100 trials how many
say BY_SIGN_TOO and how many SEAL_ALONE, as the tablets lay, and if the hand alone had decided.

## Counted beside the file

Made-up rooms, by the reviewer and the last reader with the program's functions, 2 January 2027; false yes of 100:

- *Three seals from which the pieces without a seal come first of all.* The three sets in the file were chosen by hand.
  Of all 16,215 sets of three seals the eight whose average room lies farthest off give 0 to 3 (3: AT 19, 9 and 116; AT
  19, 116 and 8).
- *Lumps of one sign lost since 1902,* 20 and 30 of them: RO 17 to 19 and 63 to 69, KA 2 to 3 and 16 to 20, KU 1 and 5,
  SI 0 to 1 and 2 to 5.
- *Lumps with two signs counted under KA and SI as well:* 0.

## Forms tried and dropped

All of this was done on made-up rooms and on Linear B, before anybody had opened the article.

1. Five classes (KA, KU, RO, SI, all other signs), and the pieces without a seal given to the seals as suits Halbherr's
   numbers best, 97 at most. If all 475 pieces have a sign and those without a seal come from the seals like the others,
   this finds 86 against 36 in 3 of 100 rooms, 89 against 33 in 23; and if they come from seals that room 13 lacks, it
   gives a false yes in 6 to 10 of 100.
2. The shares of the four signs among each other, with the pieces without a seal added in a fixed measure. This finds 86
   against 36 in some 80 of 100, but gives a false yes in 64 of 100 if 20 SI are taken for KU.
3. The same with KU or SI as one class. Where the hand alone decides in Linear B, the fixed measure still gave a false
   yes in 14 to 19 of 100 trials at four of eight pairs of places.
4. The registered form: as 3, but the pieces without a seal are drawn by lot.
