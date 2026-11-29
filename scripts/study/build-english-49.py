"""Verify the English counterparts of the assigned week 49 source ranges.

From the repository root, run this script with --fetch to fetch and parse the
official English HTML. Later runs reuse the ignored test-results/week49-english
cache. The generated files contain source positions, titles and audit metadata.
"""

import argparse
import hashlib
import importlib.util
import json
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True

CACHE = Path("test-results/week49-english")
CANONICAL = Path("docs/study/2026-week-49-sources.json")
MANIFEST = Path("docs/study/2026-english-49-sources.json")
PLAN = Path("src/data/cfm-2026-week-49.json")
EDITION = Path("src/data/cfm-2026-week-49-english.json")
RANGE_KEYS = ("path", "sourceLang", "anchor", "endAnchor", "selectedIds")
UNIT_KEYS = ("anchor", "verseNumbers", "note", "noteOwners", "sha256")
METADATA = {"reference1", "short_reference1"}
WEEKLY_VERSES = {
    "micah": [16, 13, 12, 13, 15, 16, 20],
    "nahum": [15, 13, 19],
    "hab": [17, 20, 19],
    "zeph": [18, 15, 20],
}
BOOKS = {
    "micah": "Micah",
    "nahum": "Nahum",
    "hab": "Habakkuk",
    "zeph": "Zephaniah",
    "mark": "Mark",
    "dc": "Doctrine and Covenants",
    "3-ne": "3 Nephi",
    "matt": "Matthew",
    "isa": "Isaiah",
    "luke": "Luke",
    "ex": "Exodus",
}
# The English weekly manual directs readers to these Bible Dictionary entries.
ENGLISH_PATHS = {
    f"gs-{book}": f"/study/scriptures/bd/{book}"
    for book in ("micah", "nahum", "habakkuk", "zephaniah")
}
# Scripture Helps refers to the same message in the English Ensign edition.
ENGLISH_PATHS["uchtdorf"] = "/study/ensign/2017/04/the-just-shall-live-by-faith"
MANUAL_ALIASES = {
    "p_wBV5i": "p_r4mPh",
    "p_iCalk": "p_dW0YB",
    "p_icbSh": "p_nDU5U",
    "p_xWQOT": "p_agqrl",
    "p_d4H1k": "p_gsxHH",
}
NAMES = {
    "manual": "Come, Follow Me",
    "helps": "Scripture Helps",
    "children": "Children’s resources",
    "seeking-answers": "Seeking Answers to Your Questions: Introduction",
    "gs-micah": "Bible Dictionary · Micah",
    "gs-nahum": "Bible Dictionary · Nahum",
    "gs-habakkuk": "Bible Dictionary · Habakkuk",
    "gs-zephaniah": "Bible Dictionary · Zephaniah",
}
MANUAL_SECTIONS = {
    "reference1": "An introduction to the four prophets",
    "figure1_img1": "In the Beginning Was the Word",
    "figure1_p1": "An introduction to the four prophets",
    "p3": "Background on the four prophets",
    "title2": "What does the Lord require of us?",
    "scripture_title1": "What does the Lord require of us?",
    "p4": "What does the Lord require of us?",
    "p5": "Renlund’s talk on justice and mercy",
    "figure2_p1": "The Lord is a refuge",
    "figure2_img1": "The Lord is a refuge",
    "scripture_title2": "The Lord is powerful and merciful",
    "p6": "The Lord is powerful and merciful",
    "scripture_title3": "Habakkuk’s questions",
    "p7": "Habakkuk’s questions",
    "p8": "The Lord answers Habakkuk",
    "figure9": "God Will Lift Us Up · 4:59",
    "p9": "Habakkuk’s prayer of praise and faith",
    "p10": "Further reading about trusting the Lord",
    "figure3_p1": "Be patient while seeking answers",
    "scripture_title4": "Seek the Lord",
    "p11": "Seek the Lord",
    "scripture_title5": "The Lord rejoices with His people",
    "p12": "The Lord rejoices with His people",
    "figure4_p1": "Resources for further study",
    "p_r4mPh": "Questions for the Scripture Helps",
    "title8": "Jesus Christ was born in Bethlehem",
    "scripture_title6": "Jesus Christ was born in Bethlehem",
    "p13": "Jesus Christ was born in Bethlehem",
    "figure5_p1": "The Holy Child Is Born",
    "figure5_img1": "The Holy Child Is Born",
    "scripture_title7": "Build or draw a fortress",
    "p14": "Build or draw a fortress",
    "scripture_title8": "God keeps His promises",
    "p15": "God keeps His promises",
    "scripture_title9": "Share what you know about Jesus Christ",
    "p16": "Share what you know about Jesus Christ",
    "p17": "Show how the gospel reaches the world",
    "scripture_title10": "Jesus Christ rejoices with His followers",
    "p18": "Jesus Christ rejoices with His followers",
    "figure6_p1": "More ideas for families",
    "figure7_figure1_p1": "Jesus Christ and the children",
    "figure7_figure1_img1": "Jesus Christ and the children",
    "figure7_img2": "Primary activity page · Seek ye the Lord",
}
MANUAL_READING_NOTES = {
    "p9": "The English manual also includes The Sculpting of Our Souls (8:44) below this passage.",
    "p11": "Read Zephaniah 3:18–19 in the linked Zephaniah 3:14–20 reading for this day.",
    "p13": "Open the linked Micah 5:2 reading to review Micah’s prophecy together.",
    "p14": "Find verse 7 in the linked Nahum 1 reading from the basic track.",
    "p15": "Find Habakkuk 2:3 in the linked Habakkuk 2:1–4 reading from the basic track.",
    "p16": "Use the linked reading in today’s basic track to find Habakkuk 2:14.",
    "p18": "Read Zephaniah 3:14–20 using the linked reading in today’s basic track.",
}
CHILDREN_SECTIONS = {
    "p_mAuZ8": "This week’s resources and Samuel’s Christmas song",
    "p_mzWdH": "Jesus’s birth coloring page",
    "p_xXtFj": "A Special Christmas Show",
    "p_urfx2": "Waiting for Christ",
    "p_xn7Pj": "Sharing the light of Jesus Christ",
    "p_arVm5": "What are covenants?",
    "p_eQH53": "My Gospel Words",
    "p_usiuZ": "Called to Serve",
    "p_qY6MY": "Fishers of Men coloring page",
    "p_l7gY4": "Bringing others closer to Jesus Christ",
    "p_skUIO": "Following Jesus Christ · 3:13",
}
CHRISTMAS_SECTIONS = {
    "p_wTIj4": "Isaiah’s prophecy",
    "p_kHJdW": "Stars Were Gleaming",
    "p_hDHO4": "In Bethlehem",
    "p_r9lM4": "O Little Town of Bethlehem",
    "p_u5Dhk": "Closing and Joy to the World",
}

spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("audit-sources.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def verses(rows):
    return {number for row in rows for number in row["verseNumbers"]}


def verse_label(numbers):
    groups = []
    for number in sorted(numbers):
        if groups and groups[-1][-1] + 1 == number:
            groups[-1].append(number)
        else:
            groups.append([number])
    return ", ".join(str(group[0]) if len(group) == 1 else f"{group[0]}–{group[-1]}" for group in groups)


def english_position(source, anchor):
    if source == "manual":
        return MANUAL_ALIASES.get(anchor, anchor)
    if source == "uchtdorf":
        return {"aside1_title1": "figure2_title1", "aside1_p1": "figure2_p1"}.get(anchor, anchor)
    return anchor


def audit_source(source):
    sid = source["id"]
    path = ENGLISH_PATHS.get(sid, source["path"])
    return audit.inspect(dict(id=sid, path=path, lang="eng"), CACHE)


def media_unit(main, anchor):
    matches = [node for node in main.walk()
               if node.tag in {"figure", "img", "iframe", "audio", "video"}
               and node.attrs.get("id") == anchor]
    assert len(matches) == 1, (anchor, "unverified translated media")
    node = matches[0]
    text = audit.normalized(node) or node.attrs.get("alt") or node.attrs.get("title")
    assert text, (anchor, "unlabeled translated media")
    return dict(anchor=anchor, tag=node.tag, text=text, verseNumbers=[], note=False, noteOwners=[],
                sha256=hashlib.sha256(text.encode()).hexdigest())


def label_for(source, document, rows, all_body, assigned):
    sid = source["id"]
    numbers = verses(rows)
    if numbers:
        book, chapter = document["path"].split("/")[-2:]
        return f"{BOOKS[book]} {chapter}:{verse_label(numbers)}"
    title = NAMES.get(sid) or next(row["text"] for row in all_body if row["tag"] == "h1")
    sections = {"manual": MANUAL_SECTIONS, "children": CHILDREN_SECTIONS,
                "waiting-for-christ": CHRISTMAS_SECTIONS}.get(sid)
    if sections:
        section = next((sections[row["anchor"]] for row in rows if row["anchor"] in sections), None)
        assert section, (sid, [row["anchor"] for row in rows])
        return f"{title} · {section}"
    if len(assigned) > 1 or source.get("ranges"):
        section = next((row["text"] for row in rows if row["tag"] in {"h2", "h3", "h4"}), None)
        if section:
            return f"{title} · {section}"
    return title


def verify_selection(main, selected):
    seen = set()
    for node in main.walk():
        anchor = node.attrs.get("id")
        if anchor not in selected or audit.repeated_table_header(node):
            continue
        assert anchor not in seen, (anchor, "duplicate selection in English HTML")
        assert not any(parent.attrs.get("id") in selected for parent in node.parents()), (
            anchor, "nested selection in English HTML",
        )
        seen.add(anchor)
    assert seen == selected, (selected - seen, "missing English DOM selection")


def translation(source, document, main, tasks):
    sid = source["id"]
    originals = {unit["anchor"]: unit for unit in source["units"]}
    body = [row for row in document["units"] if not row["note"]]
    for anchor in source.get("mediaAnchors", []):
        body.append(media_unit(main, english_position(sid, anchor)))
    positions = {anchor: index for index, anchor in enumerate(document["allIds"])}
    body.sort(key=lambda unit: positions[unit["anchor"]])
    by_id = {row["anchor"]: row for row in body}
    assert len(body) == len(by_id), (sid, "repeated translated row IDs")

    scripture = bool(verses(body))
    if scripture:
        book, chapter = document["path"].split("/")[-2:]
        if document["path"].startswith("/study/scriptures/ot/") and book in WEEKLY_VERSES:
            assert verses(body) == set(range(1, WEEKLY_VERSES[book][int(chapter) - 1] + 1)), sid
        wanted = verses(originals.values())
        has_heading = any(not row["verseNumbers"] and not row["note"] for row in originals.values())
        expected = {row["anchor"] for row in body if wanted.intersection(row["verseNumbers"])
                    or (has_heading and not row["verseNumbers"])}
    elif source.get("ranges"):
        ranges = [(positions[english_position(sid, item["startAnchor"])],
                   positions[english_position(sid, item["endAnchor"])]) for item in source["ranges"]]
        expected = {row["anchor"] for row in body
                    if any(start <= positions[row["anchor"]] <= end for start, end in ranges)}
    else:
        expected = set(by_id)

    editions, owners = {}, {}
    for task in tasks:
        original_rows = [originals[anchor] for anchor in task["sourceIds"] if not originals[anchor]["note"]]
        if scripture:
            wanted = verses(original_rows)
            has_heading = any(not row["verseNumbers"] for row in original_rows)
            rows = [row for row in body if wanted.intersection(row["verseNumbers"])
                    or (has_heading and not row["verseNumbers"])]
            assert verses(rows) == wanted, (task["id"], "English scripture mismatch")
        elif len(tasks) == 1 and not source.get("ranges"):
            rows = body
        else:
            requested = {english_position(sid, row["anchor"]) for row in original_rows}
            assert requested <= by_id.keys(), (task["id"], requested - by_id.keys())
            rows = [row for row in body if row["anchor"] in requested]
        ids = [row["anchor"] for row in rows]
        for anchor in ids:
            assert anchor not in owners, (sid, task["id"], anchor, "duplicate English body")
            owners[anchor] = task["id"]
        visible = [anchor for anchor in ids if anchor not in METADATA]
        assert visible, (task["id"], "empty English selection")
        edition = dict(original={key: task[key] for key in RANGE_KEYS}, path=document["path"],
                       anchor=visible[0], endAnchor=visible[-1], selectedIds=visible,
                       noteLinks=[], label=label_for(source, document, rows, body, tasks))
        reading_note = next((MANUAL_READING_NOTES[anchor] for anchor in ids
                             if sid == "manual" and anchor in MANUAL_READING_NOTES), None)
        if sid == "waiting-for-christ" and "p_hDHO4" in ids and task.get("readingNote"):
            reading_note = "Continue the Christmas program that began on Monday."
        if reading_note:
            edition["readingNote"] = reading_note
        assert not task.get("readingNote") or reading_note, (task["id"], "translate the reading note")
        editions[task["id"]] = edition
    assert set(owners) == expected, (sid, expected ^ set(owners), "English article scope mismatch")
    visible, audited_units = verify_scope_and_notes(editions, owners, body, document)
    verify_selection(main, visible)
    return editions, audited_units


def verify_scope_and_notes(editions, owners, body, document):
    visible = set().union(*(edition["selectedIds"] for edition in editions.values()))
    scoped = [row for row in body if row["anchor"] in owners]
    for note in (row for row in document["units"] if row["note"]):
        citing = [anchor for anchor in note["noteOwners"] if anchor in visible]
        if citing:
            editions[owners[citing[0]]]["noteLinks"].append(dict(note=note["anchor"], owner=citing[0]))
            scoped.append({**note, "noteOwners": citing})
        elif len(owners) == len(body) and not note["noteOwners"]:
            # Retain printed notes that have no source hyperlink, even though
            # the reader cannot offer a direct jump from a citing paragraph.
            scoped.append(note)
    return visible, [{key: row[key] for key in UNIT_KEYS} for row in scoped]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Fetch missing official HTML and parse the cache")
    args = parser.parse_args()
    canonical = read(CANONICAL)
    if args.fetch:
        CACHE.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            for _ in pool.map(audit_source, canonical):
                pass
    tasks = defaultdict(list)
    for day in read(PLAN)["days"]:
        for track in ("adultTasks", "familyTasks"):
            if day["day"] == 7:
                assert not day[track], "Sunday must have no new reading"
            for task in day[track]:
                tasks[task["sourceId"]].append(task)
    assert set(tasks) == {source["id"] for source in canonical}
    recorded = {source["id"]: source for source in read(MANIFEST)} if MANIFEST.exists() else {}
    editions, manifest = {}, []
    for source in canonical:
        sid = source["id"]
        doc = read(CACHE / f"{sid}.json")
        html = (CACHE / f"{sid}.html").read_text(encoding="utf-8")
        assert doc["lang"] == "eng" and doc["path"] == ENGLISH_PATHS.get(sid, source["path"]), sid
        assert hashlib.sha256(html.encode()).hexdigest() == doc["htmlSha256"], sid
        if sid in recorded:
            assert recorded[sid]["htmlSha256"] == doc["htmlSha256"], (sid, "review changed English source")
            assert recorded[sid]["canonicalHtmlSha256"] == source["htmlSha256"], (
                sid, "review changed canonical source",
            )
        tree = audit.Tree(html)
        assert next(node for node in tree.root.walk() if node.tag == "html").attrs["lang"] == "en", sid
        body = next(node for node in tree.root.walk() if node.attrs.get("id") == "main")
        variants, units = translation(source, doc, body, tasks[sid])
        editions.update(variants)
        manifest.append(dict(id=sid, path=doc["path"], lang="eng", retrieved="2026-11-29",
                             htmlSha256=doc["htmlSha256"], canonicalHtmlSha256=source["htmlSha256"],
                             scope=source["scope"], units=units))
    write(EDITION, dict(version=1, week=49, lang="eng", tasks=editions))
    write(MANIFEST, manifest)
    print(f"Week 49 English: {len(editions)} tasks, {len(manifest)} sources, "
          f"{sum(len(source['units']) for source in manifest)} scoped units.")


if __name__ == "__main__":
    main()
