"""Score the stored answers of BgGPT 3 and BgGPT 4 with the EXAMS or INCLUDE keys and with the official answers.
Usage, from the main folder: python code/7_bggpt.py"""
import csv

MODELS = {"BgGPT 3": "bggpt-gemma-3-27b-fp8", "BgGPT 4": "BgGPT-4-Q3.8-27B"}
read = lambda name: list(csv.DictReader(open("data/" + name, encoding="utf8")))
official = {r["id"]: r["official_answer"] for r in read("official-check.csv")}
# Audited keys: the official answer where we found it, the EXAMS key elsewhere, and D for the egg question (see the README).
audited = {**official, next(i for i in official if i.startswith("47a68409")): "D"}


def show(name, part, keys):
    print("%s: %d questions" % (name, len(part)))
    for label, key in keys.items():
        print("   %-18s" % label, *("%s %4d (%.1f%%)  " % (m, n, 100 * n / len(part))
              for m, n in ((m, sum(r[c] == key(r) for r in part)) for m, c in MODELS.items())))


rows = read("bggpt-answers.csv")
dataset = lambda r: r["dataset_key"]
print("EXAMS, questions with an official answer")
found = [r for r in rows if r["id"] in official]
show("All", found, {"EXAMS keys": dataset, "official answers": lambda r: official[r["id"]]})
print("\nEXAMS, whole test file")
KEYS = {"EXAMS keys": dataset, "audited keys": lambda r: audited.get(r["id"], r["dataset_key"])}
for s in sorted({r["subject"] for r in rows}):
    show(s, [r for r in rows if r["subject"] == s], KEYS)
show("Physics and chemistry", [r for r in rows if r["subject"] in ("Physics", "Chemistry")], KEYS)
show("All", rows, KEYS)

rows = read("include-science-50.csv")
include = lambda r: r["key_in_include"]
print("\nINCLUDE-base-44, Bulgarian science")
show("Questions with an official answer", [r for r in rows if r["official_answer"]],
     {"INCLUDE keys": include, "official answers": lambda r: r["official_answer"]})
show("All", rows, {"INCLUDE keys": include, "audited keys": lambda r: r["official_answer"] or r["key_in_include"]})
