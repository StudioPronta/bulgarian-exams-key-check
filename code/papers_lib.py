"""Functions that read an exam paper."""
import re, subprocess, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (compatible; exams-key-check)"}
LETTERS = "АБВГ"
CYR = {"A": "А", "B": "В"}  # Latin look-alikes found in some papers


def text(url):
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    out = subprocess.run(["pdftotext", "-layout", "-", "-"], input=data, capture_output=True).stdout
    return out.decode("utf8", "replace")


def answer_table(t):
    """The densest run of 'number letter' pairs in the paper is its answer table. Latin letters are kept."""
    pairs = [(m.start(), int(m[1]), m[2])
             for m in re.finditer(r"(?<![\d,.])(\d{1,2})\s*[.)]?\s+([АБВГAB])(?=[\s;,)]|$)", t)]
    runs, run = [], []
    for p in pairs:
        if run and p[0] - run[-1][0] > 400:
            runs.append(run)
            run = []
        run.append(p)
    runs.append(run)
    best = {}
    for run in runs:
        k = {}
        for _, n, letter in run:
            if 1 <= n <= 60:
                k.setdefault(n, letter)
        if len(k) >= len(best):
            best = k
    return best if len(best) >= 20 else {}


def answer_key(t):
    return {n: CYR.get(l, l) for n, l in answer_table(t).items()}


def questions(t):
    for m in re.finditer(r"(?m)^[ \t]*(\d{1,2})\s*\.\s*(.*?)(?=^[ \t]*\d{1,2}\s*\.\s|\Z)", t, re.S):
        parts = re.split(r"(?<!\w)([АБВГAB])\)\s*", m[2])
        labels = [CYR.get(x, x) for x in parts[1::2]][:4]
        if sorted(labels) == list(LETTERS):  # some papers print the options in two columns
            opts = {l: re.sub(r"\s+", " ", re.split(r"\n\s*\n|\n\s*Вариант", x)[0]).strip()
                    for l, x in zip(labels, parts[2::2])}
            yield int(m[1]), re.sub(r"\s+", " ", parts[0]).strip(), [opts[l] for l in LETTERS]
