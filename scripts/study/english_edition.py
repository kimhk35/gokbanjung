"""Verify and write the English counterparts of a 2027 weekly allocation.

The 2027 Korean and English manuals share paragraph IDs, so ranges are matched
by ID; scripture is matched by verse number because section headings differ.
"""

import hashlib
import importlib.util
from collections import defaultdict
from pathlib import Path

from weekly_allocation import DOCS, ROOT, audit, read_json, write_json

spec = importlib.util.spec_from_file_location("english50", Path(__file__).with_name("build-english-50.py"))
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


def write_english(week, labels, retrieved):
    cache = ROOT / f"test-results/week{week.number}-en"
    tasks = defaultdict(list)
    for day in week.days:
        for task in (*day["adultTasks"], *day["familyTasks"]):
            tasks[task["sourceId"]].append(task)
    editions, manifest = {}, []
    for source in read_json(week.manifest):
        sid = source["id"]
        document = read_json(cache / f"{sid}.json")
        html = (cache / f"{sid}.html").read_text(encoding="utf8")
        assert (document["path"], document["lang"]) == (source["path"], "eng"), sid
        assert document["htmlSha256"] == hashlib.sha256(html.encode()).hexdigest(), sid
        tree = audit.Tree(html)
        assert next(n for n in tree.root.walk() if n.tag == "html").attrs["lang"] == "en", sid
        main = next(n for n in tree.root.walk() if n.attrs.get("id") == "main")
        body = [row for row in document["units"] if not row["note"]]
        # Players are numbered per edition, so differing pairs are declared.
        paired = source.get("englishMedia", {})
        body += [shared.media_unit(main, paired.get(a, a)) for a in source.get("mediaAnchors", [])]
        position = {anchor: i for i, anchor in enumerate(document["allIds"])}
        body.sort(key=lambda row: position[row["anchor"]])
        originals = {unit["anchor"]: unit for unit in source["units"]}
        known = {paired.get(a, a) for a in originals}
        wanted = shared.verses(originals.values())
        if wanted:
            whole = "verses" not in source
            expected = {row["anchor"] for row in body if wanted.intersection(row["verseNumbers"])
                        or (whole and not row["verseNumbers"])}
        else:
            expected = {row["anchor"] for row in body}
        variants, owners = {}, {}
        first = min(tasks[sid], key=lambda t: [a not in t["sourceIds"] for a in originals])
        for task in tasks[sid]:
            rows = [originals[a] for a in task["sourceIds"] if not originals[a]["note"]]
            numbers = shared.verses(rows)
            if wanted:
                # English chapter headings and summary open with the first part.
                chosen = [row for row in body if numbers.intersection(row["verseNumbers"])
                          or (whole and task is first and not row["verseNumbers"])]
                assert shared.verses(chosen) == numbers, (task["id"], "verse mismatch")
            elif len(tasks[sid]) == 1:
                chosen = body
            else:
                ids = {paired.get(row["anchor"], row["anchor"]) for row in rows}
                chosen = []
                for row in body:
                    # A paragraph printed only in English stays with the text above it.
                    extra = row["anchor"] not in known and chosen and chosen[-1] is previous
                    if row["anchor"] in ids or extra:
                        chosen.append(row)
                    previous = row
            ids = [row["anchor"] for row in chosen]
            assert ids and not owners.keys() & set(ids), (task["id"], "empty or repeated English range")
            owners.update((anchor, task["id"]) for anchor in ids)
            visible = [a for a in ids if a not in shared.METADATA]
            variants[task["id"]] = dict(
                original={key: task[key] for key in shared.RANGE_KEYS}, path=document["path"],
                anchor=visible[0], endAnchor=visible[-1], selectedIds=visible, noteLinks=[],
                label=labels[task["id"]])
        assert set(owners) == expected, (sid, expected ^ set(owners))
        visible, units = shared.verify_scope_and_notes(variants, owners, body, document)
        shared.verify_selection(main, visible)
        editions.update(variants)
        manifest.append(dict(id=sid, path=document["path"], lang="eng", retrieved=retrieved,
                             htmlSha256=document["htmlSha256"], canonicalHtmlSha256=source["htmlSha256"],
                             scope=source["scope"], units=units))
    write_json(ROOT / f"src/data/cfm-{week.stem}-english.json",
               dict(version=1, week=week.number, lang="eng", tasks=editions))
    write_json(DOCS / f"{week.stem.replace('-week-', '-english-')}-sources.json", manifest)
    print(f"English: {len(editions)} tasks, {sum(len(s['units']) for s in manifest)} units")
