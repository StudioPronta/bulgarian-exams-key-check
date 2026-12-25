"""Count the wrong Bulgarian answers of EXAMS that are also in INCLUDE-base-44 and INCLUDE-2.0.
Usage, from the main folder: python code/6_include.py   (downloads the two public datasets from Hugging Face)"""
import collections, csv, html, io, json, re, tarfile, time, urllib.parse, urllib.request

EXAMS = "https://raw.githubusercontent.com/mhardalov/exams-qa/HEAD/data/exams/%s.jsonl.tar.gz"
HF = "https://datasets-server.huggingface.co/rows?dataset=%s&config=%s&split=%s&offset=%d&length=100"


def get(url):
    for wait in (5, 20, 60, 0):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "exams-key-check"}), timeout=60).read()
        except OSError:
            if not wait:
                raise
            time.sleep(wait)


def rows(dataset, config, split):
    out = []
    while True:
        page = json.loads(get(HF % (urllib.parse.quote(dataset, safe=""), config, split, len(out))))
        out += [r["row"] for r in page["rows"]]
        if not page["rows"] or len(out) >= page["num_rows_total"]:
            return out


def norm(x):  # keep signs, commas and symbols: "pH < 7" and "pH > 7" are different answers
    x = html.unescape(x).lower().translate(str.maketrans("aceopxykmhtbi–−—", "асеорхукмнтви---"))
    return re.sub(r"\s+", "", x).strip(".;,")


def bare(x):  # without a leading option letter such as "В) "
    return norm(re.sub(r"^\s*[A-DА-Га-г]?\)\s*|^\s*[A-DА-Га-г]\.\s+", "", x))


exams = {}
for name in ("cross-lingual/train_bg", "cross-lingual/dev_bg", "multilingual/test"):
    with tarfile.open(fileobj=io.BytesIO(get(EXAMS % name)), mode="r:gz") as t:
        for m in t.getmembers():
            for line in t.extractfile(m) if m.isfile() else ():
                d = json.loads(line)
                if d["info"]["language"] == "Bulgarian":
                    exams[d["id"]] = d
by_stem = collections.defaultdict(list)
for i, d in exams.items():
    by_stem[norm(d["question"]["stem"])].append(i)

official = {}
for f in ("official-check.csv", "reading-rule.csv", "reading-rule-by-hand.csv"):
    for r in csv.DictReader(open("data/" + f, encoding="utf8")):
        official[r["id"]] = r["official_answer"]

for dataset, config, split, out in (("CohereLabs/include-base-44", "Bulgarian", "test", "include-base-44-wrong.csv"),
                                    ("CohereLabs/include-base-44", "Bulgarian", "validation", "include-base-44-validation-wrong.csv"),
                                    ("epfl-nlp/include-2.0", "bulgarian", "test", "include-2.0-wrong.csv")):
    data, n, same, checked, wrong = rows(dataset, config, split), 0, 0, collections.Counter(), []
    for x in data:
        choices = x.get("choices") or [x["option_" + c] for c in "abcd"]
        a = str(x["answer"])
        given = bare(choices["ABCD".index(a) if a in "ABCD" else int(a)])
        twins = []  # EXAMS asks a few questions twice: take the copy with the same answer, then one we could check
        for i in by_stem.get(norm(x["question"]), []):
            options = {c["label"]: bare(c["text"]) for c in exams[i]["question"]["choices"]}
            if sorted(options.values()) == sorted(map(bare, choices)):
                twins.append((options[exams[i]["answerKey"]] != given, i not in official, i, options))
        if not twins:
            continue
        differs, _, i, options = min(twins, key=lambda t: t[:3])
        subject = exams[i]["info"]["subject"]
        n += 1
        same += not differs
        if i in official:
            checked[subject] += 1
            if options[official[i]] != given:
                wrong.append([i, subject, exams[i]["answerKey"], official[i]])
    print(dataset, split, len(data), "Bulgarian questions,", n, "found in EXAMS,", same, "with the same answer")
    print("  compared with the official answer:", sum(checked.values()), dict(checked))
    print("  wrong:", len(wrong), dict(collections.Counter(w[1] for w in wrong)))
    with open("data/" + out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["exams_id", "subject", "exams_key", "official_answer"])
        w.writerows(sorted(wrong))
