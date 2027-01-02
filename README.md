# Linear A: what can be followed, and what cannot

**The accounts can be followed; most words cannot be read.**

Linear A is a script of Minoan Crete, in use from about 1800 to 1450 BC. It has not been deciphered, and this is no decipherment. The project asks what the surviving texts (1,721 records) can bear. It tests claims against chance and, where it can, on Linear B, which can be read.

**Start with [the paper](PAPER.md).** It is short and needs no previous knowledge. Much in it others had seen before us, and it says who. In brief:

- **Accounts.** KU-RO means "total". At Haghia Triada it closes 23 lists that can be added up on one side; thirteen of these totals agree with the sum within one unit, where 2% would if they were exchanged among the lists, and eight of the other ten have a damaged list. (Five more totals, for several goods or for a list on the other side, can be checked and agree within one unit, two of them on a tablet from Zakros.) What is counted is known in about four of ten rows with a number.
- **Words.** Two are understood, the words for totals. Three names of places may be recognised, none of them for certain. Another 454 words can be sounded out, roughly, and not understood.
- **Sounds.** Most signs are read with the sounds of the like signs in Linear B. Two of the reasons lie in Linear A itself. The signs that are plain vowels in Linear B stand at the beginning of a word in 145 of 214 places, the other signs in 445 of 1,714, as is to be expected of vowels (Zolden had counted this before us). And signs that share a consonant in Linear B behave alike in Linear A's words, as others had found; so, more weakly, do signs that share a vowel (a test published before it ran); that shows two kinds of vowels, not five. No single sign is proven.
- **Language.** Unknown. Read with Linear B's sounds, the words in the accounts have much the same mixture of sounds as the names of Cretan places on the tablets of Knossos, except in their last sign, and not that of Greek; the design of this test was published before it ran. (Counted afterwards: these places are nearer to later Cretan names than to those of mainland Greece; the west coast of Asia Minor may be as near.) The words do not end as the names of persons in Linear B do, which take Greek endings. Whether they begin like such names is open.

| If you want | go to |
|---|---|
| the corrected texts | [`data/corpus_2026_12_25/`](data/corpus_2026_12_25/README.md) |
| every text in English, as far as it goes | the [reading edition](CORPUS_TRANSLATION_2026_09.md), still made from the uncorrected texts |
| to check the paper's numbers | `python analysis/r750_short_paper_numbers.py` (Python 3.14, nothing else to install, some minutes) |
| what we claimed and withdrew | the end of [`FINDINGS.md`](FINDINGS.md) |
| the record of the rounds, for specialists | [`STATE.md`](STATE.md), [`docs/`](docs/README.md) |

**How far to trust it.** The analyses were run and the texts written with Claude, an AI system made by Anthropic. Other runs of the same system reviewed them, so that a blind spot of that system would be shared, and one of these reviews found wrong numbers in the first version of the paper a day after it was written. No specialist has checked the work. The texts have not been compared with the supplement to the printed edition (Del Freo and Zurbach 2024), which edits the later finds. Please report mistakes as [issues](https://github.com/senegrom/LinA/issues).

## What is where

- [`data/corpus_2026_12_25/`](data/corpus_2026_12_25/README.md) has the texts of the paper, and [`data/corpus_current/`](data/corpus_current/README.md) the version before it; on this one or on an earlier state of it ran the tests that were fixed beforehand (the last seven, R767, R770, R772 to R775 and R781, on the new one). `data/lineara.xyz/inscriptions.json` and `data/linear_a_corpus.tsv` hold the same records before our corrections.
- `data/external/`, `data/sigla/` and `data/lineara2-inscriptions/` are the work of others: lists of words and names in Linear B; the database of SigLA; a data set of December 2021 by the maker of lineara.xyz (sign by sign, with the certainty of each reading), which is no independent witness.
- [`analysis/`](analysis/README.md) has the scripts, with what they print beside them, and `reports/` the numbers of the rounds since r617. The rounds of work are numbered to 790; that is the last number and not a count.
- [`docs/`](docs/README.md) has the record of the rounds since September 2026, the designs that were fixed before a run, and guides. [`docs/HISTORY.md`](docs/HISTORY.md) is this page as it stood until 23 December 2026.
- [`START_HERE.md`](START_HERE.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) are for those who want to work with the repository; `tools/` and `tests/` have the programs for that.

## How to run it

```bash
git clone https://github.com/senegrom/LinA.git
cd LinA
python analysis/r750_short_paper_numbers.py                              # the numbers of the paper, with their sources
python tools/run_here.py analysis/r527_arithmetic_error_typology.py      # or any other of the older scripts
```

The first script needs Python alone (it was made with 3.14.5). The scripts up to r573 name a folder on the author's disk, and some later ones load them; `run_here.py` reads them with your folder in its place and changes no script. A script writes its results over the committed ones: `git diff` shows what came out otherwise, and `git checkout -- <file>` puts a file back. r686 and r727 also need numpy, the sign reader in `tools/signreader/` PyTorch. Some rounds need texts and pictures that we may not pass on; their results are committed. Set `PYTHONHASHSEED` (to 0, for instance) when you compare outputs: in at least sixteen rounds the order of tied lines, and here and there a simulated p-value, depends on Python's string hash.

The whole test suite, `python -m unittest discover -s tests`, needs a full clone (some tests read the git history), Python 3.14.5, numpy 2.4.6 and Pillow 13.0.0, since some reports name the version, and a folder of links that [its workflow](.github/workflows/repo-audit.yml) makes. GitHub runs the first script again and the whole suite at every change; the last run is under [Actions](https://github.com/senegrom/LinA/actions). The numbers on the seals, on the words of other languages and on the names of vessels, which need files that the repository does not hold, and those of some long trials (on the beginnings and the endings of the words) are read from the committed reports.

## Citation and credits

If you use this work, please cite the short paper: Heise, G. (2026). *Linear A: what holds today*. Working paper, github.com/senegrom/LinA, PAPER.md.

The works that the paper rests on are listed at its end. The texts come from the edition of L. Godart and J.-P. Olivier (1976–1985) in the digital form of lineara.xyz (R. Hogan), corrected from the printed volumes, from first editions and from J. Younger's transcriptions (web pages, last state of 2023, offline since February 2024 but [archived](https://web.archive.org/web/20231222205430/https://www.people.ku.edu/~jyounger/LinearA/)). SigLA (E. Salgarella and S. Castellan, sigla.phis.me) was held beside them. The lists of words and names in Linear B are Zolden's (github.com/Zolden/DecipherLinearA), the words of other languages those of NorthEuraLex 0.9 (J. Dellert and others), the old names of places those of the gazetteer Pleiades. Further reading: [`bibliography_complete.md`](bibliography_complete.md).

## License and contact

**License**: The code in this repository (scripts, tools and tests) is released under the [MIT License](LICENSE). Our own texts, and our corrections and notes in the corpus, are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): use them as you like and name the source, as above. This does not cover quotations from the printed editions, nor the corrected corpus as a whole, which also rests on the work of others. The data of others are not ours to license and keep their own terms:

- SigLA's database (`data/sigla/`) and the tables made from it (also in `data/external/zolden/` and `reports/`): E. Salgarella and S. Castellan, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), which excludes commercial use.
- The texts of lineara.xyz (`data/lineara.xyz/`, and `data/corpus_current/` and `data/corpus_2026_12_25/`, which correct them): the main data file disclaims copyright, the repository names no licence.
- Nine pictures made from the 3D models of the INSCRIBE project ([`data/inscribe_pictures/`](data/inscribe_pictures/README.md)): the project reserves all rights in its models, so the licences of this repository do not cover them.
- The old names of places in `reports/r763/`: made from the gazetteer Pleiades (pleiades.stoa.org), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- The lists of words in `reports/r765/`: Luwian words from H. C. Melchert's lexicon of 1993, reproduced with the author's general consent; Hittite ones from a glossary in the public domain (Sturtevant 1936); Akkadian ones from ORACC, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/); Ugaritic ones from Wiktionary and Greek ones from the lexicon of Liddell, Scott and Jones, both [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); those of 107 other languages from NorthEuraLex, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [`reports/r765/README.md`](reports/r765/README.md) has the credits.
- Zolden's lists (`data/external/zolden/`): made from published editions and given for research; the code around them is under the MIT License.
- All sources with their terms: [`data/provenance/corpus_sources.tsv`](data/provenance/corpus_sources.tsv).

**Contact**: Issues, corrections, and counter-evidence are welcomed via [GitHub Issues](https://github.com/senegrom/LinA/issues). The project is **adversarial-friendly**: if you can falsify a claim, please try.

**Author**: Georg Heise.
