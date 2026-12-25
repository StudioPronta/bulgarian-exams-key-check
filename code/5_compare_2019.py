"""Are the EXAMS questions already in the Bulgarian dataset that the same authors published in 2019?
Usage: python 5_compare_2019.py test.jsonl"""
import collections, json, re, sys, urllib.request

URL = "https://raw.githubusercontent.com/mhardalov/bg-reason-BERT/HEAD/data/bg_rc-v1.0.json"
norm = lambda x: re.sub(r"\s+", "", x.lower()).strip(").;,")  # keep signs and symbols
old = collections.defaultdict(list)
for exams in json.load(urllib.request.urlopen(URL, timeout=60))["data"].values():
    for exam in exams:
        for q in exam["questions"]:
            old[(norm(q["question"]), tuple(sorted(map(norm, q["answers"]))))].append(norm(q["correct"]))

count = collections.defaultdict(collections.Counter)
for line in open(sys.argv[1], encoding="utf8"):
    d = json.loads(line)
    if d["info"]["language"] != "Bulgarian":
        continue
    c, choices = count[d["info"]["subject"]], {x["label"]: norm(x["text"]) for x in d["question"]["choices"]}
    found = old.get((norm(d["question"]["stem"]), tuple(sorted(choices.values()))))
    c["questions"] += 1
    c["in 2019"] += bool(found)
    c["same answer"] += bool(found) and choices.get(d["answerKey"]) in found
for s in sorted(count):
    print(s, dict(count[s]))
