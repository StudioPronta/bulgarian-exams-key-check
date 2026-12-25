r"""One rule that reproduces the EXAMS keys in Bulgarian physics and chemistry.

    text = pdftotext -raw paper.pdf, with every run of white space replaced by one space
    keys = re.findall(r'\d. ([АБВГ]) \d', text)
    the n-th letter found is given to question n

The rule is the same for all papers and nothing is chosen paper by paper. It is our reconstruction,
not the authors' program. Downloads the papers and the EXAMS train, dev and test files.
Needs pdftotext (poppler)."""
import collections, csv, html, io, itertools, json, re, subprocess, tarfile, time, urllib.request
from difflib import SequenceMatcher

EXAMS = "https://raw.githubusercontent.com/mhardalov/exams-qa/HEAD/data/exams/%s.jsonl.tar.gz"
RULE = re.compile(r"\d. ([АБВГ]) \d")
LATIN = {"A": "А", "B": "В"}
SIZE = {"Chemistry": 35, "Physics": 40}     # multiple-choice questions in a paper
STEP = {"Chemistry": (12,), "Physics": (20, 25)}
UA = {"User-Agent": "Mozilla/5.0 (compatible; exams-key-check)"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


def pdf_text(data, mode):
    return subprocess.run(["pdftotext", mode, "-", "-"], input=data, capture_output=True, check=True).stdout.decode("utf8", "replace")


def norm(x):
    x = html.unescape(x).lower().translate(str.maketrans("aceopxykmhtbi–−", "асеорхукмнтви--"))
    return re.sub(r"\s+", "", x).strip(".;").lstrip(")")


def sim(a, b):
    return 1.0 if a == b else SequenceMatcher(None, a, b, autojunk=False).ratio()


def table(layout, subject):
    """The official answers: the rows that start with 1, 13, 25 (chemistry) or 1, 21 / 1, 26 (physics)."""
    cell = r"\.?\s+([АБВГAB])\s+(?:\d(?:,\d)?\s+)?"
    for h in STEP[subject]:
        for m in re.finditer(r"(?m)^[ \t]*1" + cell + str(h + 1) + cell, layout):
            pairs = re.findall(r"(?<![\d,.])(\d{1,2})\.?\s+([АБВГAB])(?=\s|$)", layout[m.start():])[:SIZE[subject]]
            t = {int(n): l for n, l in pairs}
            if sorted(t) == list(range(1, SIZE[subject] + 1)):
                return t
    raise ValueError("answer table not found: " + repr(layout[-1500:]))


def questions(layout, subject):
    out = {}
    for n in range(1, SIZE[subject] + 1):
        for m in re.finditer(rf"(?ms)^[ \t]*{n}[ \t]*\.(?!\d)[ \t]*(.*?)(?=^[ \t]*{n + 1}[ \t]*\.(?!\d)|\Z)", layout):
            p = re.split(r"(?<!\w)([АБВГAB])[ \t]*\)[ \t]*", m[1])
            labels = [LATIN.get(x, x) for x in p[1::2]][:4]
            if sorted(labels) == list("АБВГ"):
                o = {l: norm(re.split(r"\n[ \t]*(?:Вариант|\n|\d{1,2}[ \t]*$)", x)[0]) for l, x in zip(labels, p[2::2])}
                out.setdefault(n, (norm(p[0]), [o[l] for l in "АБВГ"]))
    return out


exams, test_ids = {}, set()
for name in ("cross-lingual/train_bg", "cross-lingual/dev_bg", "multilingual/test"):
    with tarfile.open(fileobj=io.BytesIO(get(EXAMS % name)), mode="r:gz") as t:
        for m in t.getmembers():
            if m.isfile():
                for line in t.extractfile(m):
                    d = json.loads(line)
                    if d["info"]["language"] == "Bulgarian" and d["info"]["subject"] in SIZE:
                        exams[d["id"]] = (d["info"]["subject"], norm(d["question"]["stem"]),
                                          [norm(c["text"]) for c in d["question"]["choices"]], d["answerKey"])
                        if name.endswith("test"):
                            test_ids.add(d["id"])
print(len(exams), "questions in EXAMS,", len(test_ids), "of them in the test file")

papers = [r for r in csv.DictReader(open("data/papers.csv", encoding="utf8")) if r["subject"] in SIZE]
rows, done = [], set()
for r in papers:
    s, data = r["subject"], get(r["paper_url"])
    time.sleep(0.5)
    layout = pdf_text(data, "-layout").replace("\f", "\n")
    raw = " ".join(pdf_text(data, "-raw").split())
    qs = questions(layout, s)
    stream = [(m[1], int(re.search(r"(\d+).? $", raw[:m.start(1)])[1])) for m in RULE.finditer(raw)]
    vote = collections.Counter((int(i[:8], 16) - n, i[8:]) for i, (t, q, _, _) in exams.items() if t == s and len(q) > 15
                               for n, (stem, _) in qs.items() if stem == q or (stem[:25] == q[:25] and sim(stem, q) > .95))
    if not vote:
        print("no question found:", r["paper_url"])
        continue
    (base, tail), votes = vote.most_common(1)[0]
    if votes < 5:
        print("too few questions found:", r["paper_url"], votes)
        continue
    official = table(layout, s)
    for i, (t, q, opts, key) in exams.items():
        n = int(i[:8], 16) - base
        if t != s or i[8:] != tail or n not in qs or i in done or len(opts) != 4:
            continue
        stem, o = qs[n]
        M = [[sim(a, b) for b in o] for a in opts]
        ranked = sorted(itertools.permutations(range(4)), key=lambda p: -sum(M[j][p[j]] for j in range(4)))
        total = lambda p: sum(M[j][p[j]] for j in range(4))
        p = ranked[0]
        low = min(M[j][p[j]] for j in range(4))
        if sim(q, stem) < .7 or low < .75 or total(p) == total(ranked[1]):
            continue
        done.add(i)
        back = lambda l: "ABCD"[p.index("АБВГ".index(LATIN.get(l, l)))]
        letter, entry = stream[n - 1] if n <= len(stream) else ("", "")
        rows.append([i, s, "yes" if i in test_ids else "no", r["paper_url"], n, key, back(official[n]), back(letter) if letter else "",
                     entry, official[n].translate(str.maketrans(LATIN)), "".join("АБВГ"[j] for j in p),
                     round(sim(q, stem), 3), round(low, 3)])

rows.sort(key=lambda x: (x[1], x[3], x[4]))
with open("reading-rule.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["id", "subject", "in_test_file", "paper_url", "question", "exams_key", "official_answer", "rule_answer",
                "number_before_the_letter", "official_letter_in_paper", "paper_letters_of_options_ABCD",
                "question_similarity", "lowest_option_similarity"])
    w.writerows(rows)

for s in SIZE:
    for label, g in (("all", [x for x in rows if x[1] == s]), ("test file", [x for x in rows if x[1] == s and x[2] == "yes"]),
                     ("identical text", [x for x in rows if x[1] == s and x[11] == x[12] == 1])):
        wrong = [x for x in g if x[5] != x[6]]
        print(f"{s:9s} {label:14s} {len(g):3d} questions | official answer {len(g) - len(wrong):3d} | rule {sum(x[5] == x[7] for x in g):3d}"
              f" | wrong keys {len(wrong)}, given by the rule {sum(x[5] == x[7] for x in wrong)}")
for u in sorted({x[3] for x in rows}):
    g = [x for x in rows if x[3] == u]
    print(f"{u.split('/')[-1]:36s} {len(g):3d} | official {sum(x[5] == x[6] for x in g):3d} | rule {sum(x[5] == x[7] for x in g):3d}")
print("not explained:", [(x[0][:8], x[1][:4], x[3].split("/")[-1][-14:-4], x[4], "exams " + x[5], "official " + x[6], "rule " + x[7]) for x in rows if x[5] != x[7]])
print("not matched:", collections.Counter(exams[i][0] for i in exams if i not in done))
