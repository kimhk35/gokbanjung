"""Assemble weekly allocations from declared sources and the ignored official HTML cache."""

import csv
import hashlib
import importlib.util
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlsplit

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf8")
spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("audit-sources.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/study"
ORIGIN = "https://www.churchofjesuschrist.org"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def write_csv(stem, name, header, records):
    with (DOCS / f"{stem}-{name}.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(header)
        writer.writerows(records)


class Week:
    def __init__(self, number, dates, *, extra_media=None, year=2026):
        # Stored week numbers continue across years (53 is 2027 week 1); files
        # use the number printed in that year's manual.
        self.number = number
        self.stem = f"{year}-week-{number}" if year == 2026 else f"{year}-week-{(number - 1) % 52 + 1:02}"
        self.dates = dates
        self.cache = ROOT / f"test-results/week{number}"
        self.manifest = DOCS / f"{self.stem}-sources.json"
        self.extra_media = extra_media or {}
        entries = read_json(self.manifest)
        self.entries = {entry["id"]: entry for entry in entries}
        assert len(self.entries) == len(entries), "Duplicate source ID"
        self.sources, self.nodes, self.scoped = {}, {}, {}
        self.days = []
        self.tasks = defaultdict(list)
        self.owners = defaultdict(dict)
        self.chains = []
        self.references = []
        self.serial = 0
        self.load_sources()

    def load_sources(self):
        for sid, entry in self.entries.items():
            source = self.sources[sid] = read_json(self.cache / f"{sid}.json")
            html = (self.cache / f"{sid}.html").read_text(encoding="utf8")
            assert source["htmlSha256"] == hashlib.sha256(html.encode()).hexdigest(), sid
            assert (source["path"], source["lang"]) == (entry["path"], entry["lang"]), sid
            tree = audit.Tree(html)
            html_tag = next(n for n in tree.root.walk() if n.tag == "html")
            assert html_tag.attrs["lang"] == {"kor": "ko", "eng": "en"}[source["lang"]], sid
            main = next(n for n in tree.root.walk() if n.attrs.get("id") == "main")
            nodes = self.nodes[sid] = {n.attrs["id"]: n for n in main.walk() if n.attrs.get("id")}
            rows = source["units"][:]
            if "verses" in entry:
                requested = set(entry["verses"])
                owners = {u["anchor"] for u in rows if requested.intersection(u["verseNumbers"])}
                rows = [u for u in rows if u["anchor"] in owners or owners.intersection(u["noteOwners"])]
                assert {n for u in rows for n in u["verseNumbers"]} == requested, (sid, requested)
            if "ranges" in entry or "startAnchor" in entry or "endAnchor" in entry:
                body = [u["anchor"] for u in rows if not u["note"]]
                boundaries = entry.get("ranges") or [[entry.get("startAnchor"), entry.get("endAnchor")]]
                selected = set()
                for boundary in boundaries:
                    if isinstance(boundary, dict):
                        first, last = boundary.get("startAnchor"), boundary.get("endAnchor")
                    else:
                        first, last = boundary
                    start = body.index(first) if first else 0
                    end = body.index(last) + 1 if last else len(body)
                    assert start < end and not selected.intersection(body[start:end]), (sid, first, last)
                    selected.update(body[start:end])
                rows = [u for u in rows if u["anchor"] in selected or selected.intersection(u["noteOwners"])]
            for anchor in dict.fromkeys((*self.extra_media.get(sid, ()), *entry.get("mediaAnchors", []))):
                node = nodes[anchor]
                assert anchor not in {u["anchor"] for u in rows}, (sid, anchor)
                assert not any(n is not node and n.attrs.get("id") in {u["anchor"] for u in rows} for n in node.walk()), (sid, anchor)
                digest = hashlib.sha256((audit.normalized(node) or node.attrs.get("alt", "")).encode()).hexdigest()
                rows.append(dict(anchor=anchor, chars=0, words=0, sha256=digest, note=False, noteOwners=[], verseNumbers=[]))
            if not rows:
                raise ValueError(f"{sid}: no auditable content in the declared scope")
            self.scoped[sid] = rows

    def add_day(self, title, en, question, family, family_en, family_question, activity, rest=False):
        day = dict(day=len(self.days) + 1, shortTitle=title, shortTitleEn=en, question=question,
                   familyTitle=family, familyTitleEn=family_en, familyQuestion=family_question,
                   familyActivity=activity, adultTasks=[], familyTasks=[])
        if rest:
            day["restDay"] = True
        self.days.append(day)

    def add(self, day, track, sid, label=None, *, rows=None, kind=None, note=None):
        rows = [u for u in self.scoped[sid] if not u["note"]] if rows is None else rows
        anchors = [u["anchor"] for u in rows]
        selected = [a for a in anchors if a not in ("reference1", "short_reference1")]
        if not selected or self.owners[sid].keys() & set(anchors):
            raise ValueError((day, track, sid, "empty or duplicate selection", anchors))
        entry = self.entries[sid]
        if kind is None:
            kind = "manual" if sid == "manual" else "scripture" if any(u["verseNumbers"] for u in rows) else "reading"
        self.serial += 1
        label = label or entry["title"]
        if entry["lang"] == "eng":
            label += " · 영어 원문"
        task = dict(id=f"w{self.number}-t{self.serial:03}", sourceId=sid, kind=kind, label=label,
                    path=entry["path"], sourceLang=entry["lang"], sourceLanguageLocked=True,
                    anchor=selected[0], endAnchor=selected[-1],
                    units=[f"{sid}#{a}" for a in anchors], sourceIds=anchors, selectedIds=selected, noteLinks=[])
        if note:
            task["readingNote"] = note
        self.days[day - 1][track + "Tasks"].append(task)
        self.tasks[sid].append((task, day, track))
        self.owners[sid].update({a: (task, day, track) for a in anchors})
        return task

    def section(self, day, track, sid, start, end, label, **kwargs):
        media = {*self.extra_media.get(sid, ()), *self.entries[sid].get("mediaAnchors", [])}
        body = [u for u in self.scoped[sid] if not u["note"] and u["anchor"] not in media]
        anchors = [u["anchor"] for u in body]
        first = anchors.index(start) if start else 0
        after = anchors.index(end) + 1 if end else len(body)
        assert first < after, (sid, start, end)
        return self.add(day, track, sid, label, rows=body[first:after], **kwargs)

    def media(self, day, track, sid, anchor, label, kind):
        rows = [u for u in self.scoped[sid] if u["anchor"] == anchor]
        return self.add(day, track, sid, label, rows=rows, kind=kind)

    def verses(self, day, track, sid, numbers, label, *, remaining=False):
        body = [u for u in self.scoped[sid] if not u["note"]]
        if remaining:
            rows = [u for u in body if u["anchor"] not in self.owners[sid]]
        else:
            wanted = set(numbers)
            rows = [u for u in body if wanted.intersection(u["verseNumbers"])]
            assert {n for u in rows for n in u["verseNumbers"]} == wanted, (sid, numbers)
        return self.add(day, track, sid, label, rows=rows)

    def follows(self, day, track, start, *targets):
        group = self.days[day - 1][track + "Tasks"]
        first = group.index(start) + 1
        assert group[first:first + len(targets)] == list(targets), (day, track, start["id"])
        self.chains.append((day, track, start["id"], ",".join(t["id"] for t in targets)))

    def related(self, start, *targets):
        ids = list(dict.fromkeys([*start.get("relatedTaskIds", []), *(t["id"] for t in targets)]))
        assert start["id"] not in ids, start["id"]
        start["relatedTaskIds"] = ids
        self.references.extend((start["id"], target["id"]) for target in targets)

    def finish(self, expected_chapters):
        inventory, manifest, decisions, media = [], [], [], []
        passages = {(entry["path"], entry["lang"]): sid for sid, entry in self.entries.items()}
        assert len(passages) == len(self.entries), "Duplicate official document in an edition"
        for sid, count in expected_chapters.items():
            assert sorted(n for u in self.scoped[sid] for n in u["verseNumbers"]) == list(range(1, count + 1)), sid
        for sid, entry in self.entries.items():
            if not self.tasks[sid]:
                raise ValueError(f"{sid}: source is declared but has no assigned day")
            rows, owners, nodes = self.scoped[sid], self.owners[sid], self.nodes[sid]
            for unit in rows:
                if not unit["note"]:
                    continue
                anchor = unit["anchor"]
                candidates = [(owners[a], a) for a in unit["noteOwners"] if a in owners and a in owners[a][0]["selectedIds"]]
                if candidates:
                    assignment, link = min(candidates, key=lambda pair: pair[0][0]["id"])
                else:
                    assignment, link = self.tasks[sid][0], None
                task, _, _ = assignment
                task["units"].append(f"{sid}#{anchor}")
                task["sourceIds"].append(anchor)
                if link:
                    task["noteLinks"].append(dict(note=anchor, owner=link))
                owners[anchor] = assignment
            expected = {u["anchor"] for u in rows}
            assert expected == owners.keys(), (sid, sorted(expected - owners.keys()), sorted(owners.keys() - expected))
            source = self.sources[sid]
            readable = {u["anchor"] for u in source["units"] if not u["note"]}
            selected = {a for task, _, _ in self.tasks[sid] for a in task["selectedIds"]}
            for anchor in selected:
                descendants = {node.attrs.get("id") for node in nodes[anchor].walk() if node is not nodes[anchor]}
                assert not descendants.intersection(readable | selected), (sid, anchor, descendants.intersection(readable | selected))
            lang = entry["lang"]
            for unit in rows:
                anchor = unit["anchor"]
                task, day, track = owners[anchor]
                inventory.append((f"{sid}#{anchor}", sid, entry["path"], anchor, lang, day, track, task["id"],
                                  unit["chars"] if lang == "kor" else 0, unit["words"] if lang == "eng" else 0,
                                  int(unit["note"]), unit["sha256"]))
            manifest.append({**entry, "htmlSha256": source["htmlSha256"], "durationSeconds": source["durationSeconds"],
                             "units": [{k: v for k, v in u.items() if k != "text" and k != "noteGroup"} for u in rows]})
            for node in nodes["main"].walk():
                href = node.attrs.get("href") if node.tag == "a" else None
                legacy = node.attrs.get("data-legacy-href")
                owner = next((p.attrs["id"] for p in (node, *node.parents()) if p.attrs.get("id")), "main")
                if href or legacy:
                    link = href or legacy
                    parsed = urlsplit(urljoin(ORIGIN + entry["path"] + ".html", link))
                    dest = parsed.path.removesuffix(".html")
                    dest_id = next((p for p, other in self.entries.items() if dest == other["path"]), None)
                    if owner not in expected and owner in readable:
                        decision = "outside this source's declared section"
                    elif dest_id == sid:
                        decision = "same-document source navigation or note"
                    elif dest_id:
                        decision = "included source; see exact assigned scope: " + dest_id
                    elif parsed.netloc == "assets.churchofjesuschrist.org" or dest.endswith(".pdf") or "/media/" in dest:
                        decision = "official media at the source; see the media index"
                    elif owner in owners and owner not in readable:
                        decision = "footnote or source navigation; retain without recursive assignment"
                    elif "/magazines/" in dest or dest.endswith("/000-contents"):
                        decision = "open collection or table of contents; optional exploration"
                    else:
                        decision = "supporting citation or optional resource; see the source review"
                    decisions.append((sid, owner, link, "href" if href else "legacy", decision))
                video = node.tag in ("figure", "div") and "video" in node.attrs.get("class", "").split()
                if video and any("video" in parent.attrs.get("class", "").split() for parent in node.parents()):
                    video = False
                pdf = href and ".pdf" in href.lower()
                alt = node.attrs.get("alt", "").strip()
                image = node.tag == "img" and alt and "아이콘" not in alt
                if video or pdf or image:
                    value = href if pdf else alt if image else audit.normalized(node)
                    media.append((sid, owner, "player" if video else "PDF" if pdf else "image",
                                  value[:240], ",".join(re.findall(r"\b\d{1,3}:\d{2}", value)) if video else ""))
        assert len(self.days) == 7
        for day in self.days:
            assert bool(day["adultTasks"]) == bool(day["familyTasks"]) == (day["day"] <= 6)
            assert day.get("restDay", False) == (day["day"] == 7)
        write_json(
            ROOT / f"src/data/cfm-{self.stem}.json",
            dict(version=1, week=self.number, dates=self.dates, days=self.days),
        )
        write_json(self.manifest, manifest)
        write_csv(self.stem, "source-inventory", ("unit", "source", "path", "anchor", "lang", "day", "track", "task", "koChars", "enWords", "note", "sha256"), inventory)
        write_csv(self.stem, "source-links", ("source", "owner", "href", "linkType", "decision"), decisions)
        write_csv(self.stem, "media", ("source", "anchor", "kind", "labelOrURL", "displayDuration"), list(dict.fromkeys(media)))
        write_csv(self.stem, "reading-chains", ("day", "track", "instructionTask", "targetTasks"), self.chains)
        write_csv(self.stem, "related-readings", ("contextTask", "canonicalTask"), self.references)
        print(f"{len(manifest)} documents, {sum(expected_chapters.values())} weekly verses, {len(inventory)} units, {self.serial} tasks, {len(self.chains)} adjacent chains")
        for day in self.days:
            for track in ("adult", "family"):
                owned = [r for r in inventory if r[5:7] == (day["day"], track)]
                print(day["day"], track, len(day[track + "Tasks"]), len(owned), sum(r[8] for r in owned), sum(r[9] for r in owned))
