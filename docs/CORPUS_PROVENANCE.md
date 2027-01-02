# Corpus provenance and identifier policy

The work on the corpus was done and reviewed by runs of Claude, an AI system
made by Anthropic: "the lead" is the run that carried out a round, "the
reviewer" another run of the same system, "the user" the owner of the project,
who decided where the text says so. No specialist has checked it.

## Computational baseline and current corpus

The frozen baseline is
[`data/lineara.xyz/inscriptions.json`](../data/lineara.xyz/inscriptions.json), a
repository snapshot of lineara.xyz containing **1,721 source records**. That
count is not safely equivalent to a count of physical documents: faces,
fragments, joins, doubtful texts, and source-specific segmentation differ.
`data/lineara.xyz/LinearAInscriptions.json`, used by R664–R686, is a
byte-identical alias. Both files have SHA-256
`630abcd0b8aff0c1d36a5cdea92b475f906ff448bd6573292aa10d172f805bb4`.
Most of R664–R686 record
`cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660` instead.
That is the SHA-256 of the same bytes with a final newline, which R665 pins as
the normalized JSON hash. The baseline has not changed since it was committed
(80353c7). It stays the reference snapshot: the analyses up to R709 ran on it.

The newest version of the corrected corpus is
[`data/corpus_2026_12_25/`](../data/corpus_2026_12_25/README.md) (R764): the one
described next, with 26 corrections where the printed edition and B. Montecchi's
book of 2019 agree against our text. New work should read it. The version before
it stays as it is, since registered tests were made on it.

The current corpus of the rounds R710 to R762,
[`data/corpus_current/linear_a_current.json`](../data/corpus_current/linear_a_current.json),
is the baseline with every adopted correction applied. It is derived:
`analysis/r710_current_corpus.py` (R710) regenerates it byte for byte from the
frozen baseline and the committed overlays. R716, R728, R729, R730, R731, R732,
R734, R735, R737, R738, R740, R741, R742, R743 and R746 added the correction
classes E, F, G, G2, T, G3, G4, G5, G6, G7, G8, G9, G10, G11, G12 and G13, and
R731 and R732 revised class H. Each of them regenerated R711 (the verdict
rounds), R712 (the synopsis
claims) and R713 on the new layer. Some rounds since R710 read the frozen baseline. R715 lists errata of the
baseline itself. R718 and R723–R726 read it through the earlier instruments they
re-run, and R720 and R721 take scribe and site from it.
[`data/corpus_current/README.md`](../data/corpus_current/README.md) lists the
correction classes and the scripts run on the current corpus.

Two builds of lineara.xyz pull request #14 are references for the current
corpus. Neither is committed: each is a local copy, read through an environment
variable whose default lies under the gitignored `data/intake/local/`, and
cited here by commit, hash and variable name. R728 adopted the readings of the
pull request's first eight commits, and the errata rounds R728–R732 and R734
check their layers against that 8-commit build (head 7bd94cc, which a rebase
of the pull request has since replaced by commit 8, c33e8ef, with the same file:
git blob `f0b67addb2bab3cb145202360810bec8d26b2936`; sha256
`2e191de5846ce51a087f9f44ce06536b2c05f381477691522c56fcd6a48a1a3f`; read
through `LINA_PR14_BUILD`, default
`data/intake/local/lineara_pr14/LinearAInscriptions.js`). R735 compares the
layer with the final build of 23 commits (head a527928, to which the pull
request added the optional commits 24 and 25 on 2026-11-08, head c8c0eb1, the
optional commit 26 on 2026-11-20, head df5ad1f, and the optional commit 27 on
2026-11-29, head 5334b59, none of which R735 reads;
sha256
`cf741f036a1108e306aff8ac10c4aded5acc50e89042c4057bc4364bc9a053de`; git blob
`cde281941293e4957fa4d32aa147f2af19f30d14`, commit 23's
`LinearAInscriptions.js`; read through `LINA_PR14_FINAL_BUILD`, default
`data/intake/local/lineara_pr14_final/LinearAInscriptions.js`) and adopts, as
step G6, the corrections that LinA's rules and the user's answer Q1 B of
2026-11-04 admit. A script reads a build only after checking its sha256 against
the pin; without the local copy the recorded checks stand, and the tests that
need it skip. By the user's answer Q2 A of the same day, LinA keeps its own
decisions where the later commits write a place otherwise; if upstream merges
the pull request, a round of its own decides whether "the site's text" moves
with it.

R736, a census of Younger's bullets that changes no data, reads two further
local inputs. Neither is committed: the commentary is John Younger's, and the
report quotes it only around a bullet. The site's copy of the commentary is the
1,694 files `commentary/*.html` of lineara.xyz, each equal to its blob at
upstream master 9c81beb. It is read through `LINA_YOUNGER_COMMENTARY` (default
`data/intake/local/r736/commentary`) and pinned by the sha256 of the sorted
lines "record name, tab, sha256 of the file"
(`58d0a1d623daa70fd33780e04122a8408f69c5b2cd4528c5357166094a25b434`). Younger's
own pages are read as the Wayback Machine holds them, through
`LINA_R736_INPUTS` (default `data/intake/local/r736`, folder `younger_pages`):
HTtexts.html and misctexts.html in the captures 20190416193018 and
20190416192926, the state whose bullets the copy holds, and 20231208100907 and
20231103092052, the last captures with content, each file pinned by sha256,
together with the archive's index of the two pages as fetched on 2026-11-12.
The script checks that each file's SHA-1 is the index's digest for its capture,
that every later capture is the same content or an error page, and that the
copy holds the bullets of the page of 2019 (all but one, at SKO Zc 1); without
the local copies the committed report stands, and the test that needs them
skips.

R737, which adopts R736's finds, reads no further input by script: its census
uses the first of R736's two inputs above, the site's copy of the commentary,
and PR #14's final build. Its tables cite pages that were read for it, none of
them committed: GORILA V 19, V 128-129, V p. XXII and V p. XXV, III 33, and I
275 and 277, from the PDFs of the local upstream intake; Younger's entries in
the two states of his page; and page 86 of Del Freo and Zurbach 2011 (BCH 135),
read as the page image that Persée serves (fetched on 2026-11-15:
`https://www.persee.fr/renderPage/bch_0007-4217_2011_num_135_1_7827/bch_0007-4217_2011_num_135_1_T5_0086_0000_1431.jpg`,
sha256 `352e1dadbf6e34c5047c57d5f3b97a80e5b04a8533254a3633db982999ff623e`).
Persée refused the article's PDF to a script, so that page alone was read: it
lists CR (?) Zg 3 among the doubtful documents and prints no reading.

R738 reads no further input by script either. For SKO Zc 1's open variant the
first edition was read again in the PDF of the local upstream intake (Perna,
Kanta and Tyree 2005, pp. 327-328), and Younger's entry in the two archived
states of his page (R736's input). What GORILA prints at KH 8 .3 and MA 6 is
quoted from R737's flags; the independent review of R738 read GORILA III 33, I
275, I 277 and V p. XXV again, and counted GORILA V's formulas in R730's census
of printed attestations (a local input of R730's).

R739, a census of Younger's later pages that changes no data, reads R736's two
inputs again: the site's copy of the commentary, and Younger's two pages of
texts in the four captures, with the archive's index of them. Beside these it
needs five further local files in the same folder `younger_pages`, none of them
committed and each pinned by sha256 in the script: Younger's log of updates and
his homepage as the Wayback Machine held them in 2023 (fetched on 2026-11-11;
the captures' timestamps were not recorded), his third page of texts,
"Presumably Religious Inscriptions", in two files of the same bytes (the
capture 20131111225324, fetched on 2026-11-24, and the file of 2023 that stood
beside R736's inputs), and the archive's index of that page as fetched on
2026-11-24. The script checks that the page's SHA-1 is the one digest that the
index has for its 41 captures with content from 2013-11-11 to 2023-06-09. These
three pages are controls and are not compared. PR #14's build of 26 commits
(head df5ad1f) and the pull request's base (upstream master 9c81beb), each the
file LinearAInscriptions.js, are read through `LINA_PR14_BUILD_26` and
`LINA_PR14_BASE` and pinned by sha256; where they are absent the recorded part
of the report stands. The script's tables cite pages that were read for it,
none of them committed, from the PDFs of the local upstream intake: GORILA I
117, 147, 159, 243, 298 and 311, III 55, and V p. XXII, 70, 73, 75, 78, 176,
196 and 197; the first editions of PK Za 27 (Knappett, Del Freo and Zurbach
2017, 78-79) and of LACH Za 1 (Finkelberg, Uchitel and Ussishkin 1996,
197-203); and page 86 of Del Freo and Zurbach 2011 again (R737's page image).
The independent review read GORILA I 65 and GORILA V's table of complex signs
for HT 34 .5. Without the local files the committed report stands, and the test
that needs them skips.

R740, which adopts R739's finds, reads one further local input by script, when
it is present: the eight page images of Del Freo and Zurbach 2011 (BCH 135),
section III, "Liste des documents et des éditions princeps respectives", pp.
86-93, through `LINA_R740_INPUTS` (default `data/intake/local/r740`, folder
`persee_delfreo_zurbach_2011/pages`), each pinned by sha256 in the errata
module. None is committed. Page 86 is the image that R737 fetched on
2026-11-15. Pages 87 to 93 were read on 2026-11-25 in Persée's own page viewer,
in a browser driven by a script (Playwright's Chromium): two runs within three
minutes loaded `https://www.persee.fr/doc/bch_0007-4217_2011_num_135_1_7827`
twice and the viewer's images of twelve pages (the article's first two, which
the viewer opens with and the zoom reloaded at larger sizes, and pages 85 to 94
at the largest size, 1431 pixels wide: twenty image requests in the second
run's log, four of them answered with an error; the first run kept no list of
its requests); the images of pages 87 to 93 were kept. The script's own check
for the words of a human check fired on the article page: the words are in the
page's HTML, in the hidden widget of the PDF download, a captcha, which was not
touched; the lead judged that the page itself is served with no human check,
and went on. The article's PDF is not held. Persée's `robots.txt` disallows the
whole site to robots other than four named search engines; the visit was made
on the user's instruction to try a real browser and was reported to the user as
the lead's reading of that instruction. The list was read by eye, by the lead
and independently by the round's reviewer, and is recorded as tables in the
errata module: its twenty doubtful, 26 excluded and 22 unpublished documents,
each against the layer, and eighteen of Younger's citations of it against the
page. The tables that R740 writes cite further pages that were read for it,
none of them committed, from the PDFs and pictures of the local upstream
intake: GORILA V 301 and 317 (sign 332 and the fraction E at HT 97b) and GORILA
I 310 (PH 22a's drawing), beside the pages that R739 lists; the first editions
of PK Za 27 (Knappett, Del Freo and Zurbach 2017, 73-80) and of LACH Za 1
(Finkelberg, Uchitel and Ussishkin 1996, 195-199) again; Schoep's note on the
inscriptions of Palaikastro (BSA 93, 1998, 264-268: PK Wy 22, PK Zb 23, PK Zb
24); Fol and Schmitt 2000 (DRA Zg 1); Perna 2011 and the same volume's
catalogue (IN Zb 1); Karnava 2005 (the Tel Haror inscription); Godart 1989 (NE
Za 1); Tzachili and Karnava 2016 (THE Zb 15); Tzachili and Georgakopoulos on
the inscribed finds from Vrysinas; and the site's two pictures of MA Zb 15.
Without the page images the committed report stands, and the test that needs
them skips. R740's adoption writes its test layer into
`data/intake/local/r740_layers`, inside the repository and gitignored, because
R689's script cannot run on a corpus outside the repository (it prints the
corpus's path relative to it); its run caches are under `LINA_R740_RUNS`.

R741, which follows the user's answers of 2026-11-29 to R740's open questions,
reads four editions that R740 did not hold (three of them stand in its list of
what was not at hand), through `LINA_R741_INPUTS` (default
`data/intake/local/r741`) when they are present; each file is pinned by sha256
in the errata module, the two visits' logs with them, and none is committed. Two
were read on Persée, in its own page viewer, in a visible browser driven by a
script (Playwright's Chromium), on 2026-11-29, after the user had allowed
further visits ("its ok. you can visit as much as you like"): O. Pelon,
"Empreintes de sceaux et signe incisé sur deux tessons de Malia" (BCH 119, 1995,
575-589; `https://www.persee.fr/doc/bch_0007-4217_1995_num_119_2_4639`), and
J.-J. Maffre, "Collection de l'École française d'Athènes. III. Céramique" (BCH
96, 1972, 21-72; in the document
`https://www.persee.fr/doc/bch_0007-4217_1972_num_96_1_2129`, which begins at
page 5). In each visit the script loaded the document's address once and clicked
the viewer's zoom four times (the script is kept with the logs,
`persee_visit_script.py`; it is not pinned). The first requested nineteen page
images for eleven pages (the article's first two, which the viewer opens with
and the zoom reloaded at five sizes, six of those requests answered with an
error, and pages 581 to 589 at the largest size); the images of pages 583 to 589
were kept (folder `persee_pelon_1995/pages`). The second requested sixteen
images for eight pages (pages 5 and 6 at five sizes, six requests answered with
an error, and pages 23 to 28); the images of pages 25 to 27 were kept (folder
`persee_maffre_1972/pages`). The script looks for a human check that a reader
would see (challenge words in the page's visible text, a captcha widget that is
shown) and stops if one appears; its logs record none on either visit. The
hidden captcha widget of the PDF download, which the page carries, is listed in
each log as present and not shown; the script clicks nothing but the zoom; its
log lists the requests for page images and, by its own filter, no others (each
folder also keeps the document page's HTML as loaded, which holds the running
text of the two pages that the viewer opens with and of no other: pp. 575-576 of
Pelon's article, the opening of its part on the stamped handle, and pp. 5-6 of
the volume's document, which are not Maffre's; the file is not pinned, and the
round cites nothing from it). Neither article's PDF is held. Persée's
`robots.txt` disallows the whole site to robots other than four named search
engines; the visits rest on the user's word quoted above. The logs are
`log_pages.json` in each folder. The other two are open-access files, downloaded
on 2026-11-29: E. Hallager, "Literacy at Petras and three hitherto unpublished
Linear A inscriptions", in M. Tsipopoulou (ed.), *Petras, Siteia: 25 years of
excavations and studies* (Monographs of the Danish Institute at Athens 16,
2012), 265-275 (the whole volume, one PDF of 181,992,451 bytes; file
`hallager_2012/petras_25_years_127204.pdf`, from
`https://tidsskrift.dk/MoDIA/article/download/127204/173518/268446`), and A.
Michailidou, "Indications of literacy in Bronze Age Thera" (Minos 35-36,
2000-2001, 7-30; file `michailidou_2000/minos_35_michailidou.pdf`, from
`https://revistas.usal.es/dos/index.php/0544-3733/article/download/16423/17036/56785`),
each with one GET (redirects followed). The pages were read by eye, by the lead
and independently by the round's reviewer, who wrote a recount before opening
the lead's notes. Of the editions that R741 cites, these were not held at R741
(the first is held since R742, below; the others are still not held):
Tsipopoulou and Hallager 1996 (the first edition of PE Wy 5), Perna 2003, CTLA
and Raison-Pope 1994, Thera IV, Hallager 2008, Boulotis 2008, Karnava 2008b and
Tzachili 2006, and Pelon's pages 575-582 (no page image; of pp. 575-576 the kept
HTML has the text, as said above). For the first (SMEA 37, 1996, 7-46) the
publisher's archive, the journal's old site `smea.isma.cnr.it`, was asked on
2026-11-29: each of five requests was answered with an expired certificate, and
the certificate check was not bypassed (a fetch without the check was refused and
not repeated). The Wayback
Machine's index of that host (prefix queries: 1,798 addresses, 388 of them PDF
files; the queries for its `www.` name failed) has two files with the first
author's name, both of other articles, and none with the second author's name,
"Petras" or the year in its address. By the notes of that search the institute's
page on the journal links no volume of the old series, and the new series' site
answered 403. Nothing was downloaded; the record is
`smea_1996/lookup_log_2026-11-29.txt` under the round's inputs. The errata
module records these outward steps as data (OUTWARD: the two visits' counts, the
two addresses, what was not fetched, and what the pull request's commit 27 holds
of step G10), and a test compares the counts with the logs where they are
present. The same folder keeps the layer and the reports of the round's first
chain, on the build that left PE Wy 5 under the site's 'Tablet'
(`impl/chain1_state`; pinned in the module as FIRST_CHAIN), and the lead's split
of R712's sources between the Petras pair and the six other records
(`impl/lead_split_layers.py`, `impl/split_check_output.txt`), which is no
committed output. Without the local files the committed report stands, and the
test that needs them skips. R741's adoption writes its test layer into
`data/intake/local/r741_layers`, as R740's does, and its run caches are under
`LINA_R741_RUNS`.

R742, which follows the user's answers of 2026-11-30, reads its sources from
local files, all but one held before the round: GORILA I to V and three papers
that the site serves (Fol and Schmitt 2000 for DRA Zg 1; Finkelberg, Uchitel and
Ussishkin 1996 for LACH Za 1; and, for its note on the class Wy, Schoep 1998 in
MacGillivray et al., BSA 93, which R740 had read), as the upstream intake holds
them, through `LINA_R742_INPUTS` (default `data/intake/local/r742`), each pinned
by sha256 in the errata module (INPUT_PINS); and inputs of earlier rounds, which
those rounds' modules pin: the PDF of the Petras volume (Hallager 2012, Mavroudi
2012 and Tsipopoulou's words in the discussion, p. 67), Michailidou 2000-2001,
Pelon 1995's page images (R741's), Del Freo and Zurbach 2011's page images
(R740's) and Younger's archived pages (R736's). None is committed. The one new
file is the first edition of the Petras inscriptions, M. Tsipopoulou and E.
Hallager, "Inscriptions with Hieroglyphs and Linear A from Petras, Siteia", SMEA
37 (1996), 7-46. The publisher never put volume 37 online: the archived index
pages of the journal's sites list the articles of its volumes 31-38 with no
file, and its archive page says that volumes 1-27 and 39-54 are included. The
excavation project posted a scan on its own site in 2010 (its bibliography:
"Download: M.Tsipopoulou-E.Hallager1996.pdf (36.98 MB)"); that site is gone, the
domain having changed hands, and the Wayback Machine holds the file. It was
found by a search of open routes on 2026-11-30 and 2026-12-01, and the lead
downloaded it on 2026-12-01 at 14:23 UTC with curl over https, with certificate
verification on, from
`https://web.archive.org/web/20131205124646id_/http://www.petras-excavations.gr/sites/petras-excavations.gr/files/M.Tsipopoulou-E.Hallager1996.pdf`
(the capture of 2013-12-05; HTTP 200, application/pdf; 38,773,890 bytes; sha256
`6679d54ee9b526e1a5ed0ebb8a8ad3bc5b4cf59d10cc5623fe6ac31a42bb05d0`). It is a PDF
of 41 scanned pages with no text layer (the fascicle's title page and the
printed pp. 7-46), read through `LINA_R742_ARTICLE`, pinned by the module as
ARTICLE_PINS and never committed; the lead read on the page images pp. 7, 18,
38, 39, 42, 43 and 46 whole, p. 40's figure, the caption of fig. 8 (p. 21) and
fig. 17 (pp. 44-45). R742 uses it for PE Wy 5, for the question what PE Ws is,
for its count of the Petras documents and for its dating of them, and for no
reading of another text. A file of the same site,
"Tsipopoulou-Hallager 1996a.pdf", is the note in Kadmos 35, 164-167, not this
article. What was not done: no certificate check was switched off, no plain http
request went to the publisher's host, no login was used and no human check was
met; the search read public pages and the Wayback Machine's index, and no other
file of a source was downloaded for the round. Without the local files the
committed reports stand, and the tests that need them skip. R742's adoption
writes its test layers into `data/intake/local/r742_layers`, as R741's does, and
its run caches, with the examination's, are under `LINA_R742_RUNS`.

R743, which follows the user's answer 4 of 2026-12-06, reads its sources from
local files. Held before the round: the first edition of the Petras inscriptions
(R742's file, pinned as ARTICLE_PINS), of which R743 read on the page images the
pages that R742 had not, so that the article is read whole; the papers and
pictures that the site serves, as the upstream intake holds them, through
`LINA_R742_INPUTS`, each pinned by sha256 in the errata module (PAPER_PINS):
`papers/ANZb1.pdf`, which is the whole of volume I of Y. Sakellarakis and E.
Sapouna-Sakellaraki, *Archanes. Minoan Crete in a New Light* (1997), a scan of
356 pages without a text layer, of which the title page, the contents, the
chapter on Anemospilia (pp. 268-313) and the section on Linear A (pp. 330-337)
were read; `papers/INZb1.pdf` (Perna 2011 and its volume's catalogue);
`papers/PKZb24.pdf` (Schoep 1998, with fig. 21 and plate 50);
`papers/TELZb1.pdf` (Karnava 2005); GORILA IV and V; and the pictures of the
records ANZb1, PKZb24 and PKZg22. Also held before: Del Freo and Zurbach 2011's
page images (R740's) and Younger's archived pages (R736's). New for the round,
through `LINA_R743_SOURCES` (default `data/intake/local/r743/sources`), each
pinned by sha256 (SOURCE_PINS) with its address (SOURCE_URLS): CMS XI (for CR Zg
3, its no. 311) and CMS XII (for CR Zg 4, its no. 96), which Heidelberg's
Propylaeum offers as free downloads, and N. Platon's report in Kretika Chronika
11 (1957), 326-340 (for SI Zg 1's find place), which the University of
Thessaly's repository holds as a free file. Of CMS XI the round read, besides
the entry of no. 311 (p. 326), the passage of its introduction on forgeries,
doubtful pieces and seals of other cultures or times (pp. XX-XXII), lines of its
indexes of find places, materials, shapes, motifs and dates, its title page, its
list of picture credits (p. XI), the entry of no. 331 (p. 344) and the entries
of the other seals of the acquisition to which no. 311 belongs: most of it on
the page images, the rest in the file's text layer. Each file was fetched once
for the lead on 2026-12-06, between 23:00 and 23:18 UTC, over https with
certificate verification on, with no login and no human check, from the Wayback
Machine's captures of the free files (20260228105920, 20260115214312 and
20231014101846; HTTP 200; 50,997,685, 47,573,730 and 1,224,568 bytes):
Heidelberg's host had answered the fetch with an automated-access check and
Thessaly's with a failed handshake, and there the route to each host stopped; no
plain http request was made. The search kept four further files, which the round
does not cite, each fetched over https with certificate verification on: two
photographs from the Metropolitan Museum's open record of the seal that is CMS
XII no. 96 (not looked at), E. Hallager, "Four inscribed hanging nodules in the
Heraklion Museum", Proceedings of the Danish Institute at Athens 1 (1995), 9-20,
from the journal's own platform, and CMS Beiheft 5 (1995), from a Wayback
capture of Heidelberg's free file, fetched twice (once to search it in memory,
once to keep it). Sought by open routes and not found: Hallager 1996 and his
paper on the nomenclature of administrative documents, Olivier's Rapport
1991-1995, Raison and Pope 1994, Oren et al. 1996, Protonotariou-Deilaki 1990,
and the report of the 1979 season at Archanes that the Archanes volume cites for
the pithos lid from Anemospilia (three web searches on 2026-12-08; nothing was
fetched). None of these files is committed. One census of the module, the site's
convention for a context that Younger gives across two periods, reads the site's
copy of Younger's commentary (`LINA_YOUNGER_COMMENTARY`, R736's); where the copy
is absent the census is skipped, and the committed report holds its result.
Without the local files the committed reports stand, and the tests that need
them skip. R743's adoption writes its test layers into
`data/intake/local/r743_layers`, as R742's does, and its run caches are under
`LINA_R743_RUNS`.

R746, the layer round of the decisions of 2026-12-20, reads its sources from
local files that were held before the round. None is committed, and no part of
the errata module's main() reads one: the sources were read by the lead and are
named in the layer's texts. No file was fetched for the round. R744's dating
table, `reports/r744/dating.tsv`, is committed and pinned: the module types its
119 rows with a period and an empty field and is held to the table's text hash
when it is loaded. The page behind those rows is Younger's, as the Wayback
Machine holds it (R736's local inputs, `LINA_R736_INPUTS`): the last state of
his page (the capture of 2023-11-03) for the heads of the entries and the
statements over the sections, and both archived states for the five texts of
Phaistos. The module's table HEAD_WORDS holds the words of the 44 heads from
which the table reads a period; they are held to the table's own quotations when
the module is loaded, and a function that no part of main() calls holds them,
with the two statements over the sections of Khania and of Zakros and one line
of the note under Khania's, to the page where it is on the machine (the test of
it skips without the page). The printed sources are files that the site serves,
read as the upstream intake holds them (the folder that `LINA_R742_INPUTS`
names): GORILA I (pp. 268-269: MA 1; pp. 298-305: PH 9, PH 10, PH 12, PH 13, PH 14 and PH 15), GORILA II (p. 96: PH Wc
46), GORILA III (its introduction, pp. XII-XVII and XIX, and the title leaf of its first section), GORILA IV (pp.
142-143 and the title leaf before them) and GORILA V (the foreword of its 'Index des signes', pp. 135-140, and the
index's entries of the signs that stand on PH 9 b, PH 12, PH 13 and PH Wc 46); `papers/KH94.pdf`, Hallager, Vlasakis
and Markoulakis 1991, 'New and hitherto unpublished Linear A documents from Kastelli, Khania' (Kadmos 30), the first
edition of KH 94, KH 95 and KH 96, a scan without a text layer; `papers/KH97.pdf`, Andreadaki-Vlasaki and Hallager 2007
(Proceedings of the Danish Institute at Athens V), the first edition of KH 97 and of KH 99, which has there its old
number KH 98; `papers/KH92.pdf`, the first edition of KH 92 and KH 93 (Kadmos 25, 1986), held as two plates only; and
`papers/ANZb1.pdf`, the book on Archanes that R743 read, of which R746 cites p. 333. Del Freo and Zurbach 2011, p. 86,
is cited from the page image that R740 read. GORILA I to V are pinned by R742's module and the Archanes volume by
R743's; the three papers of Khania are pinned by no module and are named here by their file names in the intake. The
lead read the pages on renders made for the round, which are work files and are not committed, and an independent
reviewer read the same sources and wrote a recount of them before seeing the lead's reading. Not held, and said so in
the layer's texts: Hallager's edition of the roundels, which Younger's entry of PH Wc 46 cites; the publication of the
Arkhanes tablets by their editors (Lembesi, Olivier and Godart 1975), whose statement of a date GORILA III reports;
Protonotariou-Deilaki 1990, for ARG Zg 1; and Macdonald and Schoep 1992 and Schoep 2007a, for KN 49. Without the local
files the committed reports stand, and the test that needs Younger's page skips. R746's adoption writes its test layers
into `data/intake/local/r746_layers`, as R743's does, and its run caches are under `LINA_R746_RUNS`.

The rounds since, R747 to R763 and R765 to R791, changed no record of the corpus. Some of them
read word lists or texts from elsewhere, through an environment variable; none
of these is committed, and without them the committed reports stand and the
tests that need them skip. R748, R751, R757, R761, R763, R765 to R767, R770, R778 and R782 read the words of
other languages in NorthEuraLex 0.9 (`LINA_NORTHEURALEX`), R754 five word lists of
T. di Mino's kaphtor (`LINA_LEXICA`), R749 Younger's page of 2023, R774 and R775 both of Younger's pages
(`LINA_R736_INPUTS`), and R747, R760, R761, R765, R767, R768, R772, R773, R775 to R777, R780 and R787 the digital
texts of linearb.xyz (`LINA_LINEARB_JS`). R787 has lists that printers broke at the edge of the line, from fourteen
books and articles (`LINA_R787_BOOKS`), and the widths of the signs from the boxes that lineara.xyz has round them on
its pictures.
R772 has hands, find places and signs for goods of Linear B from DAMOS, Oslo, and R773 its doubtful digits (`LINA_R772_DAMOS`). R763 makes its lists of old names of places from the gazetteer
Pleiades (`LINA_PLEIADES`); the lists are committed. R765 has lists of words of other
languages in `reports/r765/`; those that serve only as trials, there, in R766 and in
R769, are not committed (`LINA_R765_LISTS`), nor are R769's own lists and texts of
other languages (`LINA_R769_LISTS`) and R770's lists of names and words, from
Wikidata, Wikipedia, GeoNames, Wiktionary and the sources above (`LINA_R770_LISTS`, which R752's fourth way,
R771, R774, R775, R781, R782 and R790 read too; [`reports/r770/README.md`](../reports/r770/README.md)). R774 and R775
have texts of the Universal Declaration of Human Rights (`LINA_R774_DECLARATION`), R775 names as sounds
(`LINA_R775_SOUNDS`; [`reports/r775/README.md`](../reports/r775/README.md)). R782 has the loanwords of the World
Loanword Database and the Greek and Akkadian entries of Wiktionary (`LINA_R782_WOLD`, `LINA_R782_GREEK`,
`LINA_R782_AKKADIAN`; [`reports/r782/README.md`](../reports/r782/README.md)). R789 has lists from most of these sources
as sounds, with *l* and *r* apart (`LINA_R789_SOUNDS`; [`reports/r789/README.md`](../reports/r789/README.md)), and R791
lists of living languages from them as signs (`LINA_R791_LISTS`; [`reports/r791/README.md`](../reports/r791/README.md)).
For R757 36 sides were held against the printed page (`reports/r757/held_against_the_print.tsv`), for R787 sixty line
ends of Haghia Triada (`reports/r787/line_ends_checked.tsv`): 58 are right, HT 113 line 2 and HT 123+124a line 3 are
for the next version of the corpus. The addresses, terms and hashes of all sources stand in the register,
[`corpus_sources.tsv`](../data/provenance/corpus_sources.tsv).

Never describe the numerical difference between this record count and an
edition's document total as “missing inscriptions” without an artefact-level
crosswalk.

## Pinned public-source reconciliation (R617)

R617 compares the baseline with the public lineara.xyz JavaScript at commit
`43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a`. It is run by hand
(`START_HERE.md`, “Maintained commands”); the GitHub workflow that used to run
it was removed in a1661ca. The adjudicated delta is:

- baseline records: 1,721;
- candidate records: 1,721;
- additions/removals: 0 / 0;
- changed transcriptions: 6;
- records with metadata changes: 53; and
- standard recurrence-threshold crossings: 0.

These are **re-editions/corrections (`FC-H`)**, not newly excavated HT or
non-HT tablets. The six transcription changes and all metadata changes are
listed in `reports/r617_corpus_delta.md` and the machine-readable companion
JSON. Three r563 predictions have a relevant correction class and are marked
`TRIGGERED_REQUIRES_NAMED_TEST`; no generic record count is substituted for
their registered units of analysis.

### Conflicting duplicate `KH101`

The public JavaScript constructs a `Map` containing two non-identical `KH101`
entries. Ordinary JavaScript silently retains the last value. Repository tools
instead behave as follows:

1. duplicate keys fail by default;
2. the pinned import explicitly requests last-value semantics to reproduce the
   public application;
3. both values are canonicalized and SHA-256 fingerprinted;
4. source positions and differing top-level fields are committed in
   `reports/r617_upstream_duplicate_keys.json`; and
5. neither value is presented as independently adjudicated epigraphy.

This is a source-data conflict, not two physical documents and not evidence for
a reading.

## 2026 source overlays and rights boundary (R631–R636)

Later rounds do not mutate the frozen baseline. They register evidence in
`data/provenance/`, generate explicit overlays under `reports/`, and carry
source changes through named downstream tests before considering promotion.

- **SigLA June 2026 release.** `r631` maps seven Theran face records to six
  physical objects and their legacy identifiers. THE7 is one artifact with two
  faces; resampling must not count those faces as independent objects. The
  release is CC BY-NC-SA 4.0, but the repository commits only factual mappings,
  conventional labels, URLs, and derived comparisons. The baseline remains
  intact because five of six objects have substantive source conflicts.
- ***The Wor(l)ds of Linear A*.** `r633` uses the official open AURA Supplement
  15 PDF (2025 volume imprint, published online in 2026; CC BY-NC-ND 4.0) for
  verification. The PDF is not redistributed. Its SHA-256 at retrieval and the
  audited pages are registered in `r633_wola_source.json`; only short sign
  strings and derived tests are committed.
- **INSCRIBE and pa-i-to.** Their 3D/RTI datasets are rights-restricted.
  `r634` records landing-page metadata, temporary static-image fingerprints,
  and evidence grades without committing any model or image. A public model
  button is `PUBLISHED_3D_METADATA`, not a direct 3D autopsy. The run completed
  seven published-drawing checks, two static photograph/facsimile checks, and
  zero direct 3D visual checks.
- **Current SigLA correction witness.** `r636` rechecked the current public
  database and drawings under CC BY-NC-SA 4.0. The round itself added no
  database or image, only source hashes and factual mappings (SigLA's own file
  has been in [`data/sigla/`](../data/sigla/README.md) since May 2026). The
  resulting overlay identifies 18 exact AB21/AB22 family-level corrections
  across 14 documents; M/F suffixes are retained because SigLA adjudicates the
  family, not those variants.
- **R664 direct source-critical witness.** The repository's committed
  `data/sigla/database.js` is now decoded as its actual OCaml-Marshal payload,
  rather than estimated from strings. It yields **772 map documents and 4,942
  sign occurrences** (3,286 assigned inside word groups), at SHA-256
  `89639e803ac6750b0b0252212d7259851418c85e18b740d7d6099d7bd744105f`.
  The earlier provenance row claimed 802/5,144 and pinned a different hash.
  The frozen R664 report therefore records `UNRESOLVED_SNAPSHOT_MISMATCH`; it
  does not invent missing records or silently replace either historical
  statement. R675 subsequently supersedes that *classification*, while
  preserving the R664 report and its alignment events as historical evidence.
- **R675 SigLA snapshot resolution.** A complete traversal of the tracked
  Marshal map confirms that **772 documents / 4,942 attestations** is the full
  committed snapshot, not a partial decode. Its canonical tracked SHA-256 is
  `22902491c4edee9ebf7fb91edde8813c77c6d30237dff66a014b507fdf46f8e8`
  (Git blob `d0787664fb0fb5a9cebdc311bf59d4d355467c29`); R664's hydrated-byte
  hash above differs only by an outer terminal newline and yields the same
  payload and counts. The historical **802 / 5,144** declaration refers to an
  absent, superseded snapshot. Because neither its claimed raw payload nor its
  generated JSON survives in checked history, historical minus tracked is only
  an aggregate **+30 documents / +202 attestations**. It is not an exact
  additive or per-document diff and must not be reconstructed by guesswork.
- **Recent computational work.** The Briakos thesis, the Logos preprint, and
  Tsirkas corpus-validation release are registered with exact versions and
  hashes. Only the separately reproduced correction facts and methodological
  comparisons are ingested. External code, protected corpora, and PDFs are not
  redistributed.

Every asset-level row in `r634_epigraphic_targets.tsv` has a redistribution
firewall. Temporary verification copies must be deleted after the audit; hashes
remain only to identify what was inspected.

The r636 overlay follows the same rule. Its SigLA-derived facts are attributed
to Ester Salgarella and Simon Castellan and remain subject to CC BY-NC-SA 4.0.
The immutable baseline preserves the historical analysis address; consumers
that need corrected livestock identities should apply
`reports/r636/ab21_ab22_correction_overlay.tsv` explicitly.

## R664 multi-source critical alignment

R664 aligns three committed computational transcription layers without treating
any as a translation authority: the frozen 1,721-record lineara.xyz baseline,
the directly decoded SigLA layer above, and the older Zolden-derived tables.
RILA-S1 has **zero committed crosswalk rows** and is explicitly marked
`MISSING_WITNESS`.

This section reports the frozen R664 alignment. R675 changes only the snapshot
identity status from unresolved to `HISTORICAL_SNAPSHOT_SUPERSEDED`; it does not
rewrite these comparisons or turn any layer into an independent epigraphic or
translation authority.

The pairwise comparable-word results are:

| Witness pair | Exact or boundary-only | Substitutions |
|---|---:|---:|
| baseline ↔ current SigLA | 965 / 1,260 (76.59%) | 294 |
| baseline ↔ older Zolden layer | 1,067 / 1,212 (88.04%) | 144 |
| current SigLA ↔ older Zolden layer | 1,062 / 1,175 (90.38%) | 113 |

Join, split, surface-equivalent, source-only, baseline-only, word-boundary, and
lineation events remain separate in the apparatus. In particular, the HT9a
control is retained as one boundary-join event, and all 18 named R636 AB21/AB22
overlays are traceable. These figures describe witness agreement; they do not
promote a sign identity, reading, gloss, or language assignment.

The reproducible outputs are `reports/r664/source_critical_alignment.json`,
`alignment_events.tsv`, `document_crosswalk.tsv`, and
`source_inventory.tsv`.

## R679–R686 source-family, interface, and calibration provenance

R679 pins the R664 apparatus and the R677 line/slot tables and classifies the
Zolden layer as `DERIVED_COMPILATION_NOT_INDEPENDENT_EPIGRAPHIC_WITNESS`. Its
declared ancestry includes Younger uncertainty marks, SigLA,
GORILA/lineara.xyz reconciliation, and two Linear B digitizations. The three
aligned layers are therefore dependent computational layers; **0 independent
epigraphic witnesses were directly inspected** in R679.
The complete method, queue classes, dependence controls, and claim ceiling are
documented in
[`R679_SOURCE_FAMILY_ALIGNMENT.md`](R679_SOURCE_FAMILY_ALIGNMENT.md).

The dependence population contains 1,138 one-to-one comparable loci on 318
physical artefacts. Both aligned source layers are adverse at 132 loci, and 114
of those retain identical source sign sequences. R679's restricted permutation
is explicitly an exploratory dependence diagnostic. It does not determine
which transcription is epigraphically correct, and its p-value is never a
line-confidence input.

R679 also replaces the interpretation of R678's legacy placement label with
the construct actually measured: encoded ordinal lineation agreement, not
direct physical placement. The strict counts are 192 HIGH / 980 MEDIUM / 2,741
NONE. The 151 legacy HIGH-to-strict-MEDIUM rows are construct/evidence-gate
migrations, not corrections or downgrades of a physical fact.

R680 adds typed display-to-diplomatic provenance for exactly 897 slots on 849
lines without creating lexical evidence. R681 makes encoded ordinal lineation
active in semantic-frame v3, preserves the R678 placement object only as legacy
provenance, and attaches all 157 review rows as transcription/apparatus review
only. R682 then adds 29 typed onomastic references on 19 exact token spans under
the controlling null R644 screen. The two Linear B indexes are digitizations of
the same corpus, not independent epigraphic witnesses. R682 makes zero new
person/place resolutions: legacy dossiers and optional bundles stay
review-only/unresolved, while registered anchors retain only their upstream
status. No reading or lexical evidence is promoted.

R683 rebuilds that R682 edition exactly and publishes a standalone calibration
report rather than another overlay. Its 100,000 orthography-preserving
permutations find 13 total homographs against mean 2.438690
(`p = 0.000019999800`), an orthographic-map result only. Union and
both-digitization name selectivity remain undetected (`p = 0.115698843012` and
`0.141268587314`); the digitization-1/2 split (`0.009059909401` /
`0.695043049570`) is non-robust. The 12 exact-name references occupy 11
physical artifacts, and 0/6 types have cross-site validation. The method is
documented in
[`R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md)
and its report is validated by the closed
[`R683 schema`](schemas/r683_onomastic_selectivity_calibration.schema.json).
This is calibration provenance, not an edition schema or new witness.

R684 then rebuilds and hash-checks R682 and overlays the complete R655 clean
frontier directly on that edition. Every one of the 93 occurrences is joined to
an exact baseline locator; the result contains 85 exact types, 89 record/line
loci, and 84 face-collapsed physical artifacts. R684 keeps recurrence, support,
codepoint, deployment, role/value abstention, and next-evidence blockers typed
and separate. It imports no R657 function candidate or class verdict and makes
zero semantic mutations. The current interface is documented in
[`R684_TYPED_OPAQUE_FRONTIER.md`](R684_TYPED_OPAQUE_FRONTIER.md) and validated
by the closed
[`R684 schema`](schemas/r684_semantic_frame_v3_frontier.schema.json).

R685 is a standalone calibration sourced from the checked R684 occurrence
ledger, not another semantic overlay. It selects the 14 rows with nonempty
`r657_exploratory_evidence_id`, asserts 14 distinct face-collapsed artifacts
and baseline findspot provenance, and independently enumerates four
site-conditioned matching ensembles. The primary exact-site-pair-stratum
exact/broad/joint tail is **3/15 = 0.2**; named sensitivities are
**9/1575 = 1/175**, **15/1575 = 1/105**, and **15/105 = 1/7**. These are
post-discovery same-sample calibrations and are neither selected nor combined.
R657's **45/135135 = 1/3003** is retained as historical global-null arithmetic,
but its inferential interpretation is superseded. R685's status is
`SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`; P38
remains live, unchanged, and unevaluated. Method and contract:
[`R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md)
and
[`R685 schema`](schemas/r685_site_conditioned_support_recalibration.schema.json).

R686 is a separate deployment-transport audit, not an edition or a replacement
for R685's R657 support-association calibration. It rebuilds a **6,051-row**
occurrence ledger directly from frozen source surfaces: **5,923 `RAW_EXACT` +
128** declared Unicode-subscript-to-ASCII identity joins. Identifier and locus
keys, not gloss text or positional zipping, drive the joins; `translatedWords`
is never needed. R669 face-collapse semantics supply artifact units. The sole
heterogeneous support artifact, MA1, is excluded from support-conditioned
panels, while R679 exposure sensitivity excludes all **111** queue-represented
records before reapplying eligibility. R686's primary method control passes
(minimum balanced accuracy **0.887804878049**; **0/100000**; add-one
**p = 0.000009999900**; Wilson upper **0.000038413113**), but the strict
42-control support panel fails named-logogram recall at **1/3** (it took the
tablets of Zakros for stone vessels and says nothing of `*118`: R757). Status is
`SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`; R662's historical `*118`
description is not robustly promoted/current, no sign class/value/reading/
function/translation is promoted, and five R684 refs remain
`OPAQUE`/`ABSTAIN`. Method and contract:
[`R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md)
and
[`R686 schema`](schemas/r686_artifact_site_deployment_transport.schema.json).

The current interface is the
[`R684 typed opaque-frontier overlay`](R684_TYPED_OPAQUE_FRONTIER.md), validated
by its closed
[`R684 schema`](schemas/r684_semantic_frame_v3_frontier.schema.json), over R682
and the [`semantic-frame v3 base`](SEMANTIC_FRAME_EDITION_V3.md). Checked
provenance surfaces are under `reports/r679/` through `reports/r686/`; the
rebuild-only current semantic-edition JSON is
`artifacts/r684/semantic_frame_v3_frontier.json`. R683 is the standalone
orthographic companion, R685 the standalone site-conditioned companion, and
R686 the latest standalone deployment-transport audit; none is an edition or
promotion layer.

## RILA Supplement 1

Maurizio Del Freo and Julien Zurbach, *Recueil des inscriptions en linéaire A.
Supplément 1* (Études Crétoises 21.6, Athens, 2024; ISBN
978-2-86958-642-0), covers discoveries and re-editions published through 2023.
The institutional description reports **107 added documents and 427 signs**,
bringing that edition to **1,534 documents and 7,574 signs**, with a doubtful-
text section, revised sign index, and palaeographic tables.

Those three figures are cited from the publisher's and depositor's public
descriptions, not from the edition itself:
[CNR announcement](https://www.cnr.it/en/news/13529/a-major-addition-to-the-linear-a-corpus),
[ISPC notice](https://www.ispc.cnr.it/en/2025/05/23/recueil-des-inscriptions-en-lineaire-a/),
[EFA publication page](https://editions.efa.gr/?id=1050&r=publication) (255 pp.).
**1,534 is the target document total** any completed crosswalk must reconcile
to.

Two changes of readings are known at second hand (R774). By B. Davis (*Annual of
the British School at Athens*, First View, December 2026, note 11) the supplement
has RU-RA₂ where Younger and our text have MI-DA-MA-RA₂ on the silver pin ARKH
Zf 9, and leaves out TRO Zg 1, a spindle whorl from Troy, as spurious. Its free
table of contents has metal from Arkhanes (p. 128) and no heading for Troy, not
even among the doubtful pieces. Our corpus still has all three (TRO Zg 2 is the
other whorl). And on PH 16a it has TI-NA after Younger, where the edition has the
sign A 320 before NA (GORILA I, 307; so SigLA).

The repository has provenance and crosswalk schemas ready, but it does **not**
claim the 107-document reconciliation is complete. `r617` therefore compares the
frozen baseline to the pinned public upstream snapshot while keeping RILA-S1 as
a separate open authority target.

### Access status: redistribution blocked, acquisition available

These are different constraints and must not be conflated:

- **Redistribution is not permitted.** No authorised machine-readable edition
  has been supplied, and the edition's text, apparatus, and plates may not be
  committed to this repository under any circumstances.
- **Acquisition is available through ordinary channels** — print at €55 from
  [EFA](https://editions.efa.gr/?id=1050&r=publication)/Peeters, a licensed PDF
  of the same ISBN via [Casalini](https://digital.casalini.it/9782869586420), the
  CNR IRIS *request-a-copy* form on the deposit record, or an author request.
  The reconciliation is therefore **pending procurement, not impossible**.

Only the publisher's free *sommaire* is held here
(`data/intake/rila_s1_private/`, hashed and page-indexed). Per that table of
contents, the crosswalk-relevant material is the **concordance block, pp.
xxv–xlviii** — *Concordance générale* xxvi–xxxv, *typologique* xxxvi–xxxvii,
*géographique* xxxviii–xxxix, *muséographique* xl–xlii, and *inscriptions
douteuses* xliii–xlviii — roughly nineteen pages of the 255.

When a lawfully obtained copy is available, keep the file **outside git**
(`data/intake/local/` is ignored) and extract only the factual identifier
mappings into `rila_s1_crosswalk.tsv` with page-level citations. A factual
siglum-to-artefact concordance is the deliverable; the edition is not.

The 107-document edition statement cannot be compared arithmetically with the
1,721 database-record count: the two sources use different units and
segmentation rules. Only the artefact-level crosswalk can determine additions,
joins, splits, aliases, and doubtful texts.

## Montecchi 2019: a source that has not been collated

B. Montecchi, *Contare a Haghia Triada. Le tavolette in lineare A, i documenti
sigillati e il sistema economico-amministrativo nel TM IB* (Incunabula Graeca
107, Rome 2019; in the archive of the CNR under CC BY-NC-ND 2.5), treats the
tablets and the sealed documents of Haghia Triada at length. Beside the
editions it rests on an examination of 22 tablets (HT 1, 18, 20, 21, 27, 38,
42[+]59, 94, 95, 97, 100, 104, 109, 115, 116, 119, 120, 123 and 130 at
Heraklion, HT 29, 114 and 118 in Rome) and of many sealings (p. 3, n. 13). The
corpus has been held against it in single places only. These differences are
known:

- **HT 53** (pp. 130–132). The book prints for the first time the drawing that
  F. Halbherr made in 1903, just after the tablet, as Halbherr noted beside it, had
  almost dissolved in the washing. The drawing shows more than the edition
  could read, and most lines of the new transcription differ from the records
  HT 53a and 53b.
- **HT 97a .3 and HT 120 .6** (pp. 328–329): PA-I-NE for PA-I-TO on the first;
  on the second the last sign may be TO or NA.
- **HT 123a .4 and .5** (pp. 147–148): KI-RO 2 X where the record has X alone;
  and 4 X for 4 A, which the edition's apparatus gives too (this one is an open
  variant of the record).
- **HT Wa 1562–1576** (p. 279): the sign on these fifteen nodules, KU in the
  edition, may be SI.
- **ZA Zb 3** (p. 109, n. 429): 22 units of wine and not 32, the highest stroke
  being probably a crack in the clay.

None of this is adopted. Whether a round is made of the book is for the user to
decide (`docs/REEVALUATION_2026_09.md`, section 46, lead 16).

## KN Zg 57 and KN Zg 58

Kanta, Nakassis, Palaima, and Perna, “An archaeological and epigraphical
overview of some inscriptions found in the Cult Center of the city of Knossos
(Anetaki plot),” *Ariadne* 29 (2024), 27–43, is explicitly preliminary.

The article provides aggregate and qualitative evidence but not a complete
sign-by-sign edition:

- KN Zg 57: an ivory ring, approximately 119 complete/partial/restored signs,
  metope-organised object/sign associations, and no numerals;
- KN Zg 58: an accounting handle including six distinct fraction signs, without
  published sign identities or a formal value ordering.

`data/intake/anetaki_constraints.json` records only facts present in that
publication. Public lineara.xyz entries for `KNZg57a`, `KNZg57b`, and `KNZg58`
are treated as provisional; the empty `KNZg58` placeholder is not evidence of
an empty inscription.

The r620 suggestion model excludes every KN Zg 57/58 record from its training
set before proposing glyph identities for `KNZg57b`. Suggestions remain
provisional until the full edition can adjudicate sign identity, restoration,
orientation, and allography.

## Crosswalk schema

[`data/provenance/rila_s1_crosswalk.tsv`](../data/provenance/rila_s1_crosswalk.tsv)
uses one row per source-to-baseline relationship.

| Field | Meaning |
|---|---|
| `baseline_id` | Frozen lineara.xyz record id, blank for a genuinely new item |
| `candidate_id` | Identifier in the candidate source |
| `canonical_artifact_id` | Stable physical-document identifier |
| `status` | `exact`, `alias`, `split`, `join`, `new`, `dubious`, or `pending` |
| `source_page` | Edition page/table/figure supporting the mapping |
| `source_edition` | Source id from `corpus_sources.tsv` |
| `confidence` | `high`, `medium`, or `low` |
| `notes` | Face, fragment, restoration, and uncertainty details |

For splits and joins, multiple rows may share a canonical artefact id. Any
resampling analysis must collapse to physical document before treating records
as independent.

## Intake procedure

The current acquisition targets, lawful routes, redistribution boundaries, and
claim-specific unlocks are registered in
[`data/provenance/evidence_acquisition_queue.tsv`](../data/provenance/evidence_acquisition_queue.tsv).
An item marked `PERMISSION_REQUIRED` or `PENDING_LAWFUL_ACQUISITION` is not
evidence presently held by the repository.

1. register the source and licence/access terms, acquiring it only through
   licensed or authorised channels — never by bypassing a publisher's or
   repository's access controls;
2. preserve editorial uncertainty exactly;
3. build the identifier crosswalk before inspecting headline changes;
4. freeze the candidate snapshot and source commit/hash;
5. run `tools/corpus_delta.py` / `r617` and publish the full delta;
6. score r563 predictions before changing any model;
7. adjudicate changed readings against edition pages; and
8. only then adopt the accepted corrections into the current corpus
   (`data/corpus_current/`, as R716, R717, R728, R729, R730, R731, R732, R734,
   R735, R737, R738, R740, R741, R742, R743 and R746 did); the frozen baseline
   is not edited.

The source field `translatedWords` is excluded from evidentiary analysis because
it contains legacy glosses. It may remain for provenance, but it cannot validate
a reading.
