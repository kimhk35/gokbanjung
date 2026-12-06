"""Verify the English counterparts of the assigned week 50 source ranges.

From the repository root, run this script with --fetch to fetch and parse the
official English HTML. Later runs reuse the ignored test-results/week50-english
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

CACHE = Path("test-results/week50-english")
CANONICAL = Path("docs/study/2026-week-50-sources.json")
MANIFEST = Path("docs/study/2026-english-50-sources.json")
PLAN = Path("src/data/cfm-2026-week-50.json")
EDITION = Path("src/data/cfm-2026-week-50-english.json")
RANGE_KEYS = ("path", "sourceLang", "anchor", "endAnchor", "selectedIds")
UNIT_KEYS = ("anchor", "verseNumbers", "note", "noteOwners", "sha256")
METADATA = {"reference1", "short_reference1"}
# Confirmed full verse counts in the official English chapter pages.
WEEKLY_VERSES = {
    "hag": {1: 15, 2: 23},
    "zech": {1: 21, 2: 13, 3: 10, 4: 14, 7: 14, 8: 23, 9: 17, 10: 12,
             11: 17, 12: 14, 13: 9, 14: 21},
}
BOOKS = {
    "hag": "Haggai", "zech": "Zechariah", "ezra": "Ezra", "ex": "Exodus",
    "matt": "Matthew", "1-pet": "1 Peter", "john": "John", "rev": "Revelation",
    "dc": "Doctrine and Covenants", "luke": "Luke",
}
# Use the resources actually recommended by the English manual and Scripture Helps.
ENGLISH_PATHS = {
    "gs-haggai": "/study/scriptures/bd/haggai",
    "gs-zechariah": "/study/scriptures/bd/zechariah",
    "nelson-future": "/study/ensign/2020/04/the-future-of-the-church-preparing-the-world-for-the-saviors-second-coming",
}
MANUAL_ALIASES = {
    "p_nsIWg": "p_koYQc",
    "p_nvXPO": "p_gd9Hb",
    "p_vEEVx": "p_npiET",
    "p_oanoS": "p_pR0Ku",
    "p_tEEV6": "p_okp9V",
    "figure9": "figure10",   # The Lord’s Triumphal Entry into Jerusalem
    "figure10": "figure11",  # Jesus Rides into Jerusalem
}
NAMES = {
    "manual": "Come, Follow Me",
    "helps": "Scripture Helps",
    "children": "Children’s resources",
    "gs-haggai": "Bible Dictionary · Haggai",
    "gs-zechariah": "Bible Dictionary · Zechariah",
}
# Descriptions are keyed by the first visible English unit in each assigned
# section. The children’s resource list and Scripture Helps contain several
# single-paragraph assignments with no heading of their own.
SECTIONS = {
    "manual": {
        "figure1_p1": "Rebuilding the temple and renewing our hearts",
        "title2": "Consider your ways",
        "p8": "Comparing two accounts of temple building",
        "p9": "Further study about temples and discipleship",
        "figure8": "Temple building and Haggai’s invitation",
        "scripture_title2": "Holiness in everyday life",
        "p11": "The Lord will dwell among His people",
        "figure2_p1": "The promised King comes to Jerusalem",
        "p17": "Welcoming the Savior",
        "figure10": "The Lord’s Triumphal Entry into Jerusalem · 1:22",
        "p14": "Thirty pieces of silver",
        "p15": "Looking upon the pierced Messiah",
        "p16": "The Shepherd and the Mount of Olives",
        "figure3_p1": "Questions for the Scripture Helps",
        "title6": "Putting the Lord first",
        "figure4_p1": "Home-centered teaching",
        "scripture_title5": "Clean garments and baptismal covenants",
        "img4": "Picture · a father baptizes his daughter",
        "scripture_title6": "Welcoming the promised Messiah",
        "figure11": "Jesus Rides into Jerusalem · 2:52",
        "p24": "Matching prophecies with their fulfillment",
        "figure5_p1": "Holiness to the Lord",
        "figure6_img2": "Activity page · Jesus Christ can make my spirit clean",
    },
    "helps": {
        "p_wQJov": "Haggai and Zerubbabel",
        "p_qm8o3": "The book of Zechariah",
        "p_coc5t": "The servant called the Branch",
        "p_y4qLP": "The humble King",
        "p_s4nhi": "Thirty pieces of silver and the Good Shepherd",
        "p_t3gbQ": "The great battle and Jerusalem’s deliverance",
        "p_vskGk": "Holiness on the bells of the horses",
        "p_ic4Uv": "Haggai’s invitation to consider our ways",
        "p_fhmf5": "The Lord Jesus Christ will come again",
        "p_cz1Me": "Preparing the world for the Second Coming",
        "p_xEkxz": "Personal preparation to meet the Savior",
        "p_zR8LL": "Holiness to the Lord in everyday life",
        "p_yv2P8": "The living bread from heaven",
        "p_zZpQF": "Music · Come, O Thou King of Kings",
        "p_z5Uqu": "Music · More Holiness Give Me",
        "p_lz7Ct": "Music · When the Savior Comes Again",
        "p_aUvM9": "Images of the temple and the Second Coming",
        "img_qs0RB": "Chart · prophets of the Old Testament",
        "img_tijwQ": "Collage · Holiness to the Lord",
    },
    "children": {
        "p_vGj1X": "Kindness and good choices",
        "p_t7NSO": "Serving others as Jesus did",
        "p_hNjSr": "Good Neighbors",
        "p_i8pA1": "Making and keeping covenants",
        "p_nQ1wn": "Carol’s Three-Year Wait",
        "p_xK1jL": "The promised Messiah",
        "p_pV9oI": "We Need Jesus Every Day",
        "p_aA2B9": "Jesus’s Many Names",
    },
}
READING_NOTES = {
    "스가랴 14:9은 같은 주 3일차의 스가랴 14:9~11, 20~21 항목과 연결됩니다.":
        "Open the linked day 3 reading of Zechariah 14:9–11, 20–21 to read verse 9.",
    "연결 자료에서 이미 배정된 예언과 신약전서의 성취 구절을 함께 열 수 있어요.":
        "Use the related readings to compare the prophecies with their fulfillment in the New Testament.",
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
    if sid in SECTIONS:
        anchor = next(row["anchor"] for row in rows if row["anchor"] not in METADATA)
        return f"{title} · {SECTIONS[sid][anchor]}"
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
    if sid == "manual":
        # The English edition embeds a second video after the Provo temple video.
        extra_video = media_unit(main, "figure9")
        assert "8:23Consider Your Ways" in extra_video["text"], "review the English-only Haggai video"
        body.append(extra_video)
    for anchor in source.get("mediaAnchors", []):
        body.append(media_unit(main, english_position(sid, anchor)))
    positions = {anchor: index for index, anchor in enumerate(document["allIds"])}
    body.sort(key=lambda unit: positions[unit["anchor"]])
    by_id = {row["anchor"]: row for row in body}
    assert len(body) == len(by_id), (sid, "repeated translated row IDs")

    scripture = bool(verses(body))
    if scripture:
        book, chapter = document["path"].split("/")[-2:]
        if int(chapter) in WEEKLY_VERSES.get(book, {}):
            assert verses(body) == set(range(1, WEEKLY_VERSES[book][int(chapter)] + 1)), sid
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
            if sid == "manual" and "figure8" in requested:
                requested.add("figure9")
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
        reading_note = READING_NOTES.get(task.get("readingNote"))
        if sid == "manual" and "figure9" in ids:
            media_note = ("Watch Provo City Center Temple Completed (7:17), then Consider Your Ways, "
                          "and from This Day Will the Lord Bless You (8:23).")
            reading_note = f"{reading_note} {media_note}" if reading_note else media_note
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
        manifest.append(dict(id=sid, path=doc["path"], lang="eng", retrieved="2026-12-07",
                             htmlSha256=doc["htmlSha256"], canonicalHtmlSha256=source["htmlSha256"],
                             scope=source["scope"], units=units))
    write(EDITION, dict(version=1, week=50, lang="eng", tasks=editions))
    write(MANIFEST, manifest)
    print(f"Week 50 English: {len(editions)} tasks, {len(manifest)} sources, "
          f"{sum(len(source['units']) for source in manifest)} scoped units.")


if __name__ == "__main__":
    main()
