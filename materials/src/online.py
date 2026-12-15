"""Pack the quiz and the historical index as a network-free local file."""

import json
from collections import defaultdict

from book import EXPORT, HERE, SOURCE_ITEMS
from common import CHAPTER, DATA, OUT, TOPIC, key, load, unique
from content import LONG, MC


def build_app():
    task = defaultdict(list)
    for z in load(DATA / "tasks.csv"):
        task[key(z)].append((z["tag"], z["skill"]))
    choices = unique(load(OUT / "decisions.csv"))
    issues = {}
    for z in load(DATA / "issues.tsv"):
        for part in z["q"].split("、"):
            a = [int(v) for v in part.split("–")]
            for q in range(a[0], a[-1] + 1):
                issues.setdefault((int(z["year"]), q), []).append(z["note"])
    items = []
    for x in sorted(SOURCE_ITEMS, key=lambda r: (-int(r["year"]), int(r["q"]))):
        items.append(
            {
                **x,
                "tasks": task[key(x)],
                "reason": choices.get(key(x), {}).get("reason", ""),
                "issue": " ".join(issues.get(key(x), [])),
            }
        )
    corpus = dict(
        questions=MC + LONG,
        topics=TOPIC,
        chapters=CHAPTER,
        items=items,
        folds=load(OUT / "folds.csv"),
    )
    source = json.dumps(corpus, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    base = HERE.parent / "app"
    js = (base / "client.js").read_text()
    html = (base / "shell.html").read_text().replace("__LOGIC__", js).replace("__CORPUS__", source)
    (EXPORT / "07-408-lab.html").write_text(html, encoding="utf8")
    print("Wrote offline app:", len(items), len(source))


if __name__ == "__main__":
    build_app()
