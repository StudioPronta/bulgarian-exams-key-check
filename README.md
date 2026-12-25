# Auditing Bulgarian EXAMS: 229 wrong answer keys, a rule that reproduces them, and their spread to INCLUDE and INCLUDE-2.0

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25621158.svg)](https://doi.org/10.5281/zenodo.25621158)

By [Studio Pronta](https://studiopronta.github.io/), Sofia, Bulgaria. December 2026.

[EXAMS](https://github.com/mhardalov/exams-qa) is a public set of school exam questions used to test language models. Its Bulgarian test file has 1,472 questions. We looked for each of them in the state exam papers of Bulgaria, which are still online with their official answers.

**We found 1,197 of the 1,472 questions in 115 papers from 2009 to 2019. In 229 of them, the dataset gives a wrong answer. We also reconstructed how the errors most likely arose: one short rule reproduces 465 of the 466 wrong physics and chemistry keys in the train, dev and test files.**

**The same wrong answers are in two newer tests, INCLUDE and INCLUDE-2.0.** INCLUDE-2.0 was released in October 2026. At least 440 of its 2,777 Bulgarian questions have a wrong answer. [Details below](#the-same-answers-in-include-and-include-20).

| Subject | Questions | Found in a paper | Wrong keys |
|---|---|---|---|
| History | 278 | 205 | 0 |
| Geography | 291 | 193 | 0 |
| Philosophy | 321 | 263 | 0 |
| Biology | 222 | 176 | 2 |
| Chemistry | 169 | 169 | **115** |
| Physics | 191 | 191 | **112** |

**In physics and chemistry, 227 of 360 keys (63.1%) differ from the official answer. A model that gave the official answer every time would score 36.9% on these questions.**

Over the whole file, a model that answers everything correctly scores at most 84.4%.

## What this audit adds

Wrong Bulgarian physics and chemistry keys were first reported by Jonny Nadeau on 6 December 2026 ([who found what](#who-found-what)). This audit by Studio Pronta adds:

1. **The official proof.** 1,197 questions matched one by one with 115 state exam papers and their official answers.
2. **A reconstructed mechanism.** One rule that reproduces 465 of the 466 wrong physics and chemistry keys, which had shown no pattern before.
3. **124 more wrong physics and chemistry keys** beyond that first list, 12 of them in the test file, and two in biology.
4. **The spread.** The same wrong answers in INCLUDE and INCLUDE-2.0.
5. **The effect on real models.** BgGPT 3 and BgGPT 4 scored on all 1,472 questions, with the EXAMS keys and with audited keys.

## The table

[`data/official-check.csv`](data/official-check.csv) has one line per question found:

| Column | Meaning |
|---|---|
| `id`, `subject`, `dataset_key` | as in EXAMS |
| `official_answer` | the official answer, as a letter of the EXAMS options |
| `keys_agree` | yes or no |
| `same_option_order` | whether EXAMS lists the options in the order of the paper |
| `paper_letter`, `paper_question`, `paper_url` | where to check it yourself |

To repair your evaluation, replace `dataset_key` with `official_answer` for these ids, with one exception. Ready-to-use corrections for EXAMS, INCLUDE and INCLUDE-2.0 are on [Hugging Face](https://huggingface.co/datasets/StudioPronta/bulgarian-exams-key-check).

**The exception: `47a68409`, salt in the water for boiling eggs.** The official key says that salt lowers the boiling point of water. It raises it. Use D.

## Why are the keys wrong?

**Everything points to an answer table read without its question numbers.** Take the text of the whole paper, keep the letters that match one short expression, and give the first letter to question 1, the second to question 2, and so on:

```python
text = pdftotext_raw(paper)                    # pdftotext -raw
text = " ".join(text.split())
keys = re.findall(r"\d. ([АБВГ]) \d", text)
```

This gives the EXAMS key for 706 of the 720 physics and chemistry questions, in 36 papers. The rule is the same for every paper and both subjects.

| | Questions | EXAMS key is the official answer | EXAMS key is the answer given by the rule | Wrong keys given by the rule |
|---|---|---|---|---|
| Chemistry | 327 | 98 | **325** | 229 of 229 |
| Physics | 393 | 156 | **381** | 236 of 237 |

**What goes wrong in chemistry.** The table has three columns: 1 to 12, 13 to 24 and 25 to 35. As text, it starts like this:

`1. Б 13. Б 25. Б 2. Г 14. В 26. Г 3. В 15. В 27. Г`

It comes out row by row: 1, 13, 25, 2, 14, 26. The expression also uses up one digit after each letter. After the 25 that digit is the whole number of the next entry, 2, so answer 2 is lost. The same happens to answers 3 to 9. In most papers, question 2 therefore gets answer 13, question 3 gets answer 25 and question 4 gets answer 14.

**What goes wrong in physics.** The table has two columns. In eight papers the text gives the right column first, so question 1 gets the answer of question 21. In four it comes row by row. In three, one extra letter comes first and moves every answer by one place. That letter is the symbol of the ampere: in "1000 А 10.", the end of one question and the number of the next, the Cyrillic А was read as an answer. In three papers it comes in the right order, and all 69 keys are right.

**Two alphabets.** The Cyrillic А and В look exactly like the Latin A and B, but they are different characters. Three chemistry tables and one physics table contain a Latin A. The expression only accepts Cyrillic letters, so it skips that entry. In three of these papers, the answers read after it move by one place. The text of a question can also add an answer: in two chemistry papers, question 38 begins with "В 100" ("in 100"), and that В was taken as the first answer of the table.

**A fingerprint.** The papers also contain typing errors that nobody can see: a Latin letter inside a Bulgarian word. In question 3 of the physics paper of 1 September 2011, the word "електрoстатично" (electrostatic) has a Latin o. EXAMS has the same Latin o in the same question. We found 25 occurrences in the matched questions of EXAMS, in 23 different words, and all 25 are in the exam paper too. This supports the view that EXAMS was built from the same documents. The list is in [`data/latin-letters.csv`](data/latin-letters.csv).

**The 14 keys that do not follow the rule.** Thirteen of them are the correct official answer. In three of these, the letter given by the rule does not exist among the options, because the paper typed that option with a Latin letter. This would fit answers completed by hand, but we cannot confirm it.

**The one wrong key the rule does not give.** It is question 3 of the physics paper of 1 September 2011 (`4adb3a23`). The official answer is 2 keV and EXAMS says 6 keV. In the text of the PDF, the options of question 3 come before those of questions 1 and 2. If they had received the answer of question 1, the result would be 6 keV. This is a possible explanation, and we have not confirmed it.

**The shuffle does not explain it.** The authors write in [section 3.3 of their paper](https://aclanthology.org/2020.emnlp-main.438.pdf) that they converted the PDFs to text, used regular expressions and shuffled the options to remove position bias. The key moved correctly with the options. It was already wrong before.

**Why the other four subjects are clean.** All 1,112 history, geography, philosophy and biology questions of the test file were already in the [Bulgarian dataset](https://github.com/mhardalov/bg-reason-BERT) that the same authors published in 2019, with the same answers. None of the physics and chemistry questions is in it. The two wrong biology keys were already there.

You can check every line in [`data/reading-rule.csv`](data/reading-rule.csv). Sixteen questions lost part of their text or formulas in EXAMS and were matched by hand. They are in [`data/reading-rule-by-hand.csv`](data/reading-rule-by-hand.csv).

## What it changes for BgGPT 3 and BgGPT 4

BgGPT is the Bulgarian model of INSAIT, in Sofia. INSAIT used these 1,472 questions to evaluate it in the [BgGPT 1.0 report](https://arxiv.org/abs/2412.10893). The wrong keys come from the public EXAMS file, not from INSAIT.

On 24 December 2026 we asked all 1,472 questions to two versions of BgGPT. We then scored the same answers again with better keys. This second scoring was not in the plan written before the test. It is a complementary analysis.

**Only the 1,197 questions with an official answer:**

| | BgGPT 3 | BgGPT 4 |
|---|---|---|
| EXAMS keys | 859 (71.8%) | 935 (78.1%) |
| Official answers | 1,067 (89.1%) | **1,161 (97.0%)** |

**The whole file, with audited keys.** The audited key is the official answer where we found it, the EXAMS key for the other 275 questions, and D for the egg question:

| | Questions | BgGPT 3, EXAMS keys | BgGPT 4, EXAMS keys | BgGPT 3, audited keys | BgGPT 4, audited keys |
|---|---|---|---|---|---|
| Physics | 191 | 71 | 79 | 177 | **191** |
| Chemistry | 169 | 55 | 53 | 156 | **166** |
| Biology | 222 | 210 | 216 | 212 | 218 |
| History | 278 | 230 | 265 | 230 | 265 |
| Geography | 291 | 227 | 270 | 227 | 270 |
| Philosophy | 321 | 308 | 319 | 308 | 319 |
| **All** | **1,472** | **1,101 (74.8%)** | **1,202 (81.7%)** | **1,310 (89.0%)** | **1,429 (97.1%)** |

**In physics and chemistry, BgGPT 4 goes from 132 to 357 correct answers out of 360.** With the EXAMS keys, the two versions look almost equal on these subjects (126 and 132). With the audited keys, BgGPT 4 makes 3 mistakes and BgGPT 3 makes 27.

Models: `bggpt-gemma-3-27b-fp8` and `BgGPT-4-Q3.8-27B`, one answer per question, temperature 0. BgGPT 4 reasons before it answers and BgGPT 3 does not, so part of the gain may come from that. EXAMS has been public since 2020, so either model may have seen some questions. All answers are in [`data/bggpt-answers.csv`](data/bggpt-answers.csv).

## The same answers in INCLUDE and INCLUDE-2.0

[INCLUDE](https://arxiv.org/abs/2411.19799) tests language models in 44 languages. Its authors say in the paper that they reuse EXAMS. [INCLUDE-2.0](https://arxiv.org/abs/2611.31255) followed in October 2026, with 91 languages. We compared the Bulgarian questions of both with EXAMS and with the official answers.

| | Bulgarian questions | Found in EXAMS | Compared with the official answer | Wrong |
|---|---|---|---|---|
| [INCLUDE-base-44](https://huggingface.co/datasets/CohereLabs/include-base-44) | 550 | 550 | 225 | **19** |
| [INCLUDE-2.0](https://huggingface.co/datasets/epfl-nlp/include-2.0) | 2,777 | 2,759 | 1,454 | **440** |

In INCLUDE-2.0, 438 of the 668 physics and chemistry answers we compared are wrong (65.6%). The other two are the biology keys above.

**What it does to a score.** INCLUDE-base-44 has 50 Bulgarian science questions: 20 in physics, 11 in chemistry and 19 in biology. Nineteen have a wrong answer, so a model that gets everything right scores at most 31 out of 50, or 62%. The INCLUDE paper reports 60.0% for GPT-4o on this group. We do not have the answers of GPT-4o, so we cannot say what its corrected score would be.

We asked these 50 questions to the same two versions of BgGPT:

| | Questions | Keys used | BgGPT 3 | BgGPT 4 |
|---|---|---|---|---|
| Questions with an official answer | 41 | INCLUDE | 24 | 22 |
| | 41 | official | 38 | **41** |
| All 50 | 50 | INCLUDE | 32 | 31 |
| | 50 | audited | 46 | **50** |

With the INCLUDE answers, the older model comes out ahead. With the official ones, the newer model does. The set is small and the gaps are one to four questions, so this shows what wrong keys can do to a ranking. It does not measure the exact distance between the two models. For nine of the 19 biology questions we did not find the official answer, and the audited key is the one in INCLUDE. Each question was asked once, on 25 December 2026, at temperature 0.

**The validation split.** INCLUDE-base-44 also has 15 Bulgarian validation questions, in three blocks of five. We could compare eight of them, and the first two have a wrong answer. Both are in the science block. If that block is used as five examples in a prompt, two of the five are wrong. We do not know which examples the authors or other teams used. We added this check after version 1.0.0 of the Zenodo archive.

The tables are [`data/include-base-44-wrong.csv`](data/include-base-44-wrong.csv), [`data/include-base-44-validation-wrong.csv`](data/include-base-44-validation-wrong.csv), [`data/include-2.0-wrong.csv`](data/include-2.0-wrong.csv) and [`data/include-science-50.csv`](data/include-science-50.csv).

## Reported to the authors

The wrong keys are reported in the EXAMS repository, in [issue 4](https://github.com/mhardalov/exams-qa/issues/4). We added the first official answers there on 25 December 2026, before publishing this page.

## Who found what

- **Jonny Nadeau** first [reported the wrong Bulgarian keys](https://github.com/mhardalov/exams-qa/issues/4) on 6 December 2026. He went through the physics and chemistry questions and published [342 corrections](https://github.com/nadeaujonny/physics-benchmark-audit). The official papers confirm all 342.
- **Studio Pronta** met the problem from the other side, while testing BgGPT: five models each scored 8 out of 20 on the same chemistry questions. We then had all 360 physics and chemistry questions of the test file answered again by three AI models that were not shown any key, and found 11 more wrong keys. After that we found the official papers, matched the questions, and found the reading rule, the hidden Latin letters and the copies in INCLUDE and INCLUDE-2.0.
- The two wrong biology keys, `35dd6ab2` and `35dd6b55`, are new. So is `486a5fdf`, a chemistry question that lost its formulas in EXAMS and cannot be solved as printed there.
- Of the 226 corrections on the two earlier lists for the test file, the official papers confirm 225. The last one is the egg question above.

## Limits

- The rule is our reconstruction. We have not seen the authors' program, and another program could give the same result.
- We found the expression on the chemistry papers with `pdftotext -layout`. In physics it only works with `pdftotext -raw`, and in chemistry both give the same letters for these questions. All results above use `-raw`, with poppler 26.07.0.
- The official answers can be wrong too. In physics and chemistry, where we compared them with a second set of answers, they differ on 1 of 359 questions: the eggs. We did not check the official answers in the other four subjects.
- The first version of this page, online on 25 December 2026, gave 437 for INCLUDE-2.0. Our program removed mathematical signs before comparing options, so "pH < 7", "pH > 7" and "pH = 7" looked the same. A second check found three missed questions: `499d71ed`, `486a5fbb` and `499d71ff`. The program now keeps the signs. The other counts did not change, except the number of INCLUDE answers compared (225 and 1,454 instead of 224 and 1,452).
- 275 questions of the test file were not found, none of them in physics or chemistry. For them, this table says nothing.
- INCLUDE also reuses EXAMS in other languages. We only checked Bulgarian.
- In history, geography, philosophy and biology we accept a match only when the question and all four options are nearly identical and the numbers agree. In physics and chemistry the EXAMS ids run in the order of the questions, so we also know the question number. Some of those questions lost text in EXAMS, and a few can no longer be answered as printed there. The similarity of each match is in the table.
- We read most papers from copies hosted by zamatura.eu. For 101 of the 115 papers, the [Ministry of Education](https://www.mon.bg/obshto-obrazovanie/darzhavni-zrelostni-izpiti-dzi/) has the same file online, identical byte for byte. These cover 1,050 of the 1,197 questions. We did not find an identical file there for the other 14. The list is in [`data/ministry-copies.csv`](data/ministry-copies.csv).

## Run it again

```
# Python 3, no extra package. pdftotext (poppler) must be installed.
python code/1_read_papers.py
python code/2_match.py path/to/exams/test.jsonl
python code/3_reading_rule.py
python code/4_build_table.py
python code/5_compare_2019.py path/to/exams/test.jsonl
python code/6_include.py
python code/7_bggpt.py
```

The exam questions themselves are not copied here. The tables hold ids, letters and links.

## Cite

> Studio Pronta (2026). Auditing Bulgarian EXAMS: 229 wrong answer keys, a rule that reproduces them, and their spread to INCLUDE and INCLUDE-2.0 (version 1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25621158

Please also cite EXAMS: Hardalov et al., EMNLP 2020. For the INCLUDE questions, cite Romanou et al., 2024 and 2026.

Tables: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), like EXAMS. Code: MIT. Contact: geo@studiopronta.com
