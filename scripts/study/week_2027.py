"""Shared helpers for the 2027 weekly builds (Korean labels with English names)."""

import sys

sys.dont_write_bytecode = True

from english_edition import write_english
from weekly_allocation import Week


class Week2027(Week):
    def __init__(self, number, dates, days):
        super().__init__(number, dates, year=2027)
        self.names = {}
        for details in days:
            self.add_day(*details)
        self.add_day("휴식 · 이어 읽기", "Rest · Catch up", "", "휴식 · 이어 읽기", "Rest · Catch up", "", "", rest=True)

    def named(self, task, en):
        self.names[task["id"]] = en
        return task

    def part(self, day, sid, first, last, ko, en, track="adult"):
        return self.named(self.section(day, track, sid, first, last, ko), en)

    def whole(self, day, sid, en, track="adult"):
        return self.named(self.add(day, track, sid), en)

    def clip(self, day, anchor, ko, en, track="adult", kind="video"):
        prefix = ("동영상 · ", "Video · ") if kind == "video" else ("활동 페이지 · ", "Activity page · ")
        return self.named(self.media(day, track, "manual", anchor, prefix[0] + ko, kind), prefix[1] + en)

    def manual(self, day, first, last, ko, en):
        return self.part(day, "manual", first, last, "교재 · " + ko, "Come, Follow Me · " + en)

    def family(self, day, first, last, ko, en):
        return self.part(day, "manual", first, last, "가족 교재 · " + ko, "Come, Follow Me · " + en, "family")

    def helps(self, day, first, last, ko, en):
        return self.part(day, "helps", first, last, "경전 도움말 · " + ko, "Scripture Helps · " + en)

    def write(self, chapters, retrieved):
        self.finish(chapters)
        write_english(self, self.names, retrieved)
