# The signs without a sound: what four ways to them can give (R752)

`signs_without_a_sound.json` is made by `analysis/r752_signs_without_a_sound.py`. No sign of Linear A gets a sound in
it.

| Part | What it holds |
|---|---|
| `result`, `r691s_control` | the first way, the signs that a sign changes with, on Linear B: how many of the hidden signs get the right consonant, or vowel, on the whole list and on shorter ones |
| `near_words` | the second, the same word with one sign changed on a tablet that shares words with the first |
| `counterparts_in_linear_b` | the third, words of Linear B that agree in all the signs but the unread one |
| `by_company` | the fourth, the company a sign keeps, on known languages alone (added on 29 December 2026) |
| the others | sizes: how many words of Linear B, how many of Linear A and how long |

## `by_company`

Can the signs that stand beside a sign tell its sound? The lists are those of R775: a hundred known languages, spelled
as Linear B would write them (`reports/r775/languages.tsv`), 541 words from each, as many of every length as Linear A
has, and lists twice, four and eight times as long where a language has so many words. Every sign of a list is hidden
in turn: it loses its sound, also for its neighbours, and all its places but 5, 10, 20, 40 or 80, drawn by lot. Then
each of the 60 syllables is tried on it, by what the other signs with this consonant, and with this vowel, have beside
them.

A row holds the number of words in a list, the places the sign has kept, the languages, the hidden signs, and for the
vowel and for the consonant three numbers of 100 (every language with the same weight): how often the first guess is
right; how often one has a probability of 0.8 or more; how often one has it and is right. By guessing the vowel would
be right in 20 cases, the consonant in 8. "One of 15 syllables": the same if only 15 of the 60 are left, the right one
among them. Linear A's known signs leave as many, but it has 45 signs without a sound.

- The other signs have their right sounds here. Whether all signs of Linear A have them is not known.
- One list was drawn for each language (two for Linear B). By the luck of the draw a rate moves by one or two, with ten
  languages by three or four.
- The longer lists come from fewer languages, those with many names, so that rows of different length should be
  compared with care. What counts is how many places the sign has; the same number of places in a longer list hardly
  tells more.
- A list holds different words. Eight times as many of them take more than eight times the text, since words come back.
- A sign may be told with 0.8 and be wrong: of the vowels told so with ten places one in five is, of the consonants one
  in two.
- The lists of words are not in the repository, since some name real people (`reports/r770/README.md` says where they
  come from); `--local` reads them from the folder that `LINA_R770_LISTS` names. What stands here are our counts.
