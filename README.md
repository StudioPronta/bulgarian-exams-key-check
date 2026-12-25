# Auditing Bulgarian EXAMS: 229 wrong answer keys in 1,197 questions checked against the official exam papers

By [Studio Pronta](https://studiopronta.github.io/), Sofia, Bulgaria. December 2026.

[EXAMS](https://github.com/mhardalov/exams-qa) is a public set of school exam questions used to test language models. Its Bulgarian test file has 1,472 questions. We looked for each of them in the state exam papers of Bulgaria, which are still online with their official answers.

**We found 1,197 of the 1,472 questions in 115 papers from 2009 to 2019. In 229 of them, the dataset gives a wrong answer. We also found the cause: one short rule reproduces 465 of the 466 wrong physics and chemistry keys in the train, dev and test files.**

**The same wrong answers are in two newer tests, INCLUDE and INCLUDE-2.0.** INCLUDE-2.0 was released in October 2026. At least 437 of its 2,777 Bulgarian questions have a wrong answer. [Details below](#the-same-answers-in-include-and-include-20).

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

## The table

[`data/official-check.csv`](data/official-check.csv) has one line per question found:

| Column | Meaning |
|---|---|
| `id`, `subject`, `dataset_key` | as in EXAMS |
| `official_answer` | the official answer, as a letter of the EXAMS options |
| `keys_agree` | yes or no |
| `same_option_order` | whether EXAMS lists the options in the order of the paper |
| `paper_letter`, `paper_question`, `paper_url` | where to check it yourself |

To repair your evaluation, replace `dataset_key` with `official_answer` for these ids, with one exception.

**The exception: `47a68409`, salt in the water for boiling eggs.** The official key says that salt lowers the boiling point of water. It raises it. Use D.

## Why are the keys wrong?

**The answer table was read without its question numbers.** Take the text of the whole paper, keep the letters that match one short expression, and give the first letter to question 1, the second to question 2, and so on:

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

**What goes wrong in physics.** The table has two columns. In eight papers the text gives the right column first, so question 1 gets the answer of question 21. In four it comes row by row. In three, one extra letter comes first and moves every answer by one place. That letter is the symbol of the ampere: in "1000 А 10.", the end of one question and the number of the next, the Cyrillic А was read as an answer. In three papers it comes in the right order, and all 67 keys are right.

**Two alphabets.** The Cyrillic А and В look exactly like the Latin A and B, but they are different characters. Three chemistry tables and one physics table contain a Latin A. The expression only accepts Cyrillic letters, so it skips that entry. In three of these papers, the answers read after it move by one place. The text of a question can also add an answer: in two chemistry papers, question 38 begins with "В 100" ("in 100"), and that В was taken as the first answer of the table.

**A fingerprint.** The papers also contain typing errors that nobody can see: a Latin letter inside a Bulgarian word. In question 3 of the physics paper of 1 September 2011, the word "електрoстатично" (electrostatic) has a Latin o. EXAMS has the same Latin o in the same question. We found 25 such words in the matched questions of EXAMS, and all 25 are in the exam paper too. This supports the view that EXAMS was built from the same documents. The list is in [`data/latin-letters.csv`](data/latin-letters.csv).

**The 14 keys that do not follow the rule.** Thirteen of them are the correct official answer. In three of these, the letter given by the rule does not exist among the options, because the paper typed that option with a Latin letter. This would fit answers completed by hand, but we cannot confirm it.

**The one wrong key the rule does not give.** It is question 3 of the physics paper of 1 September 2011 (`4adb3a23`). The official answer is 2 keV and EXAMS says 6 keV. In the text of the PDF, the options of question 3 come before those of questions 1 and 2. If they had received the answer of question 1, the result would be 6 keV. This is a possible explanation, and we have not confirmed it.

**The shuffle is not the cause.** The authors write in [section 3.3 of their paper](https://aclanthology.org/2020.emnlp-main.438.pdf) that they converted the PDFs to text, used regular expressions and shuffled the options to remove position bias. The key moved correctly with the options. It was already wrong before.

**Why the other four subjects are clean.** All 1,112 history, geography, philosophy and biology questions of the test file were already in the [Bulgarian dataset](https://github.com/mhardalov/bg-reason-BERT) that the same authors published in 2019, with the same answers. None of the physics and chemistry questions is in it. The two wrong biology keys were already there.

You can check every line in [`data/reading-rule.csv`](data/reading-rule.csv). Sixteen questions lost part of their text or formulas in EXAMS and were matched by hand. They are in [`data/reading-rule-by-hand.csv`](data/reading-rule-by-hand.csv).

## The same answers in INCLUDE and INCLUDE-2.0

[INCLUDE](https://arxiv.org/abs/2411.19799) tests language models in 44 languages. Its authors say in the paper that they reuse EXAMS. [INCLUDE-2.0](https://arxiv.org/abs/2611.31255) followed in October 2026, with 91 languages. We compared the Bulgarian questions of both with EXAMS and with the official answers.

| | Bulgarian questions | Found in EXAMS | Compared with the official answer | Wrong |
|---|---|---|---|---|
| [INCLUDE-base-44](https://huggingface.co/datasets/CohereLabs/include-base-44) | 550 | 550 | 224 | **19** |
| [INCLUDE-2.0](https://huggingface.co/datasets/epfl-nlp/include-2.0) | 2,777 | 2,759 | 1,452 | **437** |

In INCLUDE-2.0, 435 of the 668 physics and chemistry answers we compared are wrong (65.1%). The other two are the biology keys above.

**What it does to a score.** INCLUDE-base-44 has 50 Bulgarian science questions: 20 in physics, 11 in chemistry and 19 in biology. Nineteen have a wrong answer, so a model that gets everything right scores at most 31 out of 50, or 62%. The INCLUDE paper reports 60.0% for GPT-4o on this group. We do not have the answers of GPT-4o, so we cannot say what its corrected score would be.

We asked these 50 questions to two versions of BgGPT, the Bulgarian model of INSAIT in Sofia:

| Model | Score with the INCLUDE answers | Score with the official answers |
|---|---|---|
| BgGPT 4 (`BgGPT-4-Q3.8-27B`) | 31 / 50 | **50 / 50** |
| BgGPT 3 (`bggpt-gemma-3-27b-fp8`) | 32 / 50 | **46 / 50** |

With the wrong answers, the older model looks one point better. With the official ones, the newer model is four points ahead. For nine of the 19 biology questions we did not find the official answer, so we kept the one in INCLUDE. Each question was asked once, on 25 December 2026, at temperature 0.

The tables are [`data/include-base-44-wrong.csv`](data/include-base-44-wrong.csv), [`data/include-2.0-wrong.csv`](data/include-2.0-wrong.csv) and [`data/include-science-50.csv`](data/include-science-50.csv).

## Reported to the authors

The wrong keys are reported in the EXAMS repository, in [issue 4](https://github.com/mhardalov/exams-qa/issues/4). We added the first official answers there on 25 December 2026, before publishing this page.

## Who found what

- **Jonny Nadeau** first [reported the wrong Bulgarian keys](https://github.com/mhardalov/exams-qa/issues/4) on 6 December 2026 and published [his corrections](https://github.com/nadeaujonny/physics-benchmark-audit) for physics and chemistry.
- **Studio Pronta** had all 360 physics and chemistry questions of this file answered again by three AI models that were not shown any key, found 11 more wrong keys, then found the official papers, built this table and found the cause.
- All 226 corrections from the two lists could be checked here. The official papers confirm 225. The last one is the egg question above.
- The two wrong biology keys, `35dd6ab2` and `35dd6b55`, are new. So is `486a5fdf`, a chemistry question that lost its formulas in EXAMS and cannot be solved as printed there.

## Limits

- The rule is our reconstruction. We have not seen the authors' program, and another program could give the same result.
- We found the expression on the chemistry papers with `pdftotext -layout`. In physics it only works with `pdftotext -raw`, and in chemistry both give the same letters for these questions. All results above use `-raw`, with poppler 26.07.0.
- The official answers can be wrong too. In physics and chemistry, where we compared them with a second set of answers, they differ on 1 of 359 questions: the eggs. We did not check the official answers in the other four subjects.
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
```

The exam questions themselves are not copied here. The tables hold ids, letters and links.

## Cite

> Studio Pronta (2026). Auditing Bulgarian EXAMS: 229 wrong answer keys in 1,197 questions checked against the official exam papers. https://github.com/StudioPronta/bulgarian-exams-key-check

Please also cite EXAMS: Hardalov et al., EMNLP 2020. For the INCLUDE questions, cite Romanou et al., 2024 and 2026.

Tables: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), like EXAMS. Code: MIT. Contact: geo@studiopronta.com
