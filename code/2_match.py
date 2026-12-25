"""Match the history, geography, philosophy and biology questions of the EXAMS test file with the papers.
Usage: python 2_match.py test.jsonl   (the EXAMS multilingual test file)"""
import collections, csv, html, itertools, json, re, sys
from difflib import SequenceMatcher

LETTERS = "АБВГ"
OPPOSITES = [("увелич", "намал"), ("донор", "акцептор"), ("нараст", "намал"), ("мейоз", "митоз"),
             ("хаплоид", "диплоид"), ("повод", "неповод"), ("послед", "паралел"), ("първ", "втор"),
             ("север", "юг"), ("запад", "източ")]


def norm(x):
    x = html.unescape(re.sub(r"\s+", " ", x)).lower().translate(str.maketrans("aceopxykmhtbi", "асеорхукмнтви"))
    return re.sub(r"[\W_]+", "", x)


def ratio(a, b):
    return 1.0 if a == b else SequenceMatcher(None, a, b, autojunk=False).ratio()


numbers = lambda x: re.findall(r"\d+", x)
papers = collections.defaultdict(list)
for w in json.load(open("official.json", encoding="utf8")):
    w["nq"], w["no"] = norm(w["question"])[:200], [norm(x)[:130] for x in w["options"]]
    if len(set(w["no"])) == 4 and all(w["no"]):
        papers[w["subject"]].append(w)

rows, total = [], collections.Counter()
for line in open(sys.argv[1], encoding="utf8"):
    d = json.loads(line)
    if d["info"]["language"] != "Bulgarian":
        continue
    s, stem = d["info"]["subject"], d["question"]["stem"]
    if s in ("Physics", "Chemistry"):  # see 3_reading_rule.py
        continue
    opts = [c["text"] for c in d["question"]["choices"]]
    total[s] += 1
    if s == "Geography":  # stray page numbers after the question
        stem = re.sub(r"(\s*варенето)?\s+\d{1,2}\s*$", "", stem)
    nq, no = norm(stem)[:200], [norm(x)[:130] for x in opts]
    if len(no) != 4 or len(set(no)) < 4:
        continue
    hits = []
    for w in papers[s]:
        m = SequenceMatcher(None, nq, w["nq"], autojunk=False)
        if m.real_quick_ratio() < 0.9 or m.quick_ratio() < 0.9:
            continue
        r = m.ratio()
        if r < 0.92 or (r < 0.97 and numbers(stem) != numbers(w["question"])):
            continue
        if any((x in nq) != (x in w["nq"]) for pair in OPPOSITES for x in pair):
            continue
        if ("НЕ " in stem) != ("НЕ " in w["question"]):
            continue
        M = [[ratio(a, b) for b in w["no"]] for a in no]
        p = max(itertools.permutations(range(4)), key=lambda p: sum(M[i][p[i]] for i in range(4)))
        low = min(M[i][p[i]] for i in range(4))
        if low < 0.85 or (low < 1 and any(numbers(opts[i]) != numbers(w["options"][p[i]]) for i in range(4))):
            continue
        hits.append((r + low, w, p))
    if not hits:
        continue
    hits.sort(key=lambda h: -h[0])
    top = [h for h in hits if h[0] >= hits[0][0] - 0.01]
    answers = {"ABCD"[p.index(LETTERS.index(w["key"]))] for _, w, p in top}
    if len(answers) > 1:
        continue
    _, w, p = top[0]
    a = answers.pop()
    rows.append([d["id"], s, d["answerKey"], a, "yes" if d["answerKey"] == a else "no",
                 "yes" if p == (0, 1, 2, 3) else "no", w["key"], w["n"], w["paper"]])

rows.sort(key=lambda r: (r[1], r[0]))
with open("match.csv", "w", newline="", encoding="utf8") as f:
    out = csv.writer(f)
    out.writerow(["id", "subject", "dataset_key", "official_answer", "keys_agree", "same_option_order",
                  "paper_letter", "paper_question", "paper_url"])
    out.writerows(rows)
for s in sorted(total):
    r = [x for x in rows if x[1] == s]
    print(f"{s:11s} {total[s]:4d} questions, {len(r):4d} matched, dataset key agrees on {sum(x[4] == 'yes' for x in r)}")
