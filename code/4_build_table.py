"""Join match.csv (script 2), reading-rule.csv (script 3) and the questions matched by hand into official-check.csv, for the test file."""
import collections, csv

HEAD = ["id", "subject", "dataset_key", "official_answer", "keys_agree", "same_option_order", "paper_letter", "paper_question", "paper_url"]
rows = [[r[h] for h in HEAD] for r in csv.DictReader(open("match.csv", encoding="utf8"))]
found = [r for f in ("reading-rule.csv", "data/reading-rule-by-hand.csv") for r in csv.DictReader(open(f, encoding="utf8"))]
for r in found:
    if r["in_test_file"] == "yes":
        rows.append([r["id"], r["subject"], r["exams_key"], r["official_answer"], "yes" if r["exams_key"] == r["official_answer"] else "no",
                     "yes" if r["paper_letters_of_options_ABCD"] == "АБВГ" else "no", r["official_letter_in_paper"], r["question"], r["paper_url"]])
rows.sort(key=lambda r: (r[1], r[0]))
with open("official-check.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(HEAD)
    w.writerows(rows)
for s in sorted({r[1] for r in rows}):
    g = [r for r in rows if r[1] == s]
    print(f"{s:11s} {len(g):4d} found, {sum(r[4] == 'no' for r in g):3d} wrong keys")
print("total", len(rows), "found,", sum(r[4] == "no" for r in rows), "wrong,", sum(r[5] == "yes" for r in rows), "in the option order of the paper,",
      len({r[8] for r in rows}), "papers")
for s in ("Chemistry", "Physics"):
    g = [r for r in found if r["subject"] == s]
    w = [r for r in g if r["exams_key"] != r["official_answer"]]
    print(f"{s:11s} train, dev and test: {len(g)} questions, {len(g) - len(w)} right keys, rule gives {sum(r['exams_key'] == r['rule_answer'] for r in g)} keys and {sum(r['exams_key'] == r['rule_answer'] for r in w)} of {len(w)} wrong keys")
