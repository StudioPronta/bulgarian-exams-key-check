"""Read the exam papers listed in data/papers.csv and write official.json. Needs pdftotext (poppler)."""
import csv, json, re, time

from papers_lib import answer_key, questions, text

out, cache = [], {}
for row in csv.DictReader(open("data/papers.csv", encoding="utf8")):
    for u in (row["paper_url"], row["key_url"]):
        if u not in cache:
            cache[u] = text(u)
            time.sleep(0.5)
    key = answer_key(cache[row["key_url"]])
    for n, q, opts in questions(cache[row["paper_url"]]):
        if n in key:
            out.append({"subject": row["subject"], "paper": row["paper_url"], "n": n, "question": q,
                        "options": opts, "key": key[n]})
json.dump(out, open("official.json", "w", encoding="utf8"), ensure_ascii=False)
print(len(out), "questions with an official answer")
