import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import {
  dailyStudyHref,
  getStudyPlan,
  isStudyRestDay,
  studyRelatedTasks,
  studySourceUrl,
} from "../src/lib/cfm-study-plan";
import { curriculum } from "../src/lib/curriculum";
import { getStudyAid } from "../src/lib/study-aids";
import { verifiedEnglishSource } from "../src/lib/study-source-editions";

const weeks = [
  { week: 54, file: "02", chapters: { matt2: 23, luke2: 52 } },
  { week: 55, file: "03", chapters: { john1: 51 } },
  { week: 56, file: "04", chapters: { matt3: 17, mark1: 45, luke3: 38 } },
  { week: 57, file: "05", chapters: { matt4: 25, luke4: 44, luke5: 39 } },
];
type Source = {
  id: string;
  units: { anchor: string; verseNumbers: number[] }[];
};

for (const { week, file, chapters } of weeks) {
  const plan = getStudyPlan(week)!;
  const tasks = plan.days.flatMap((d) => [...d.adultTasks, ...d.familyTasks]);
  const sources: Source[] = JSON.parse(
    readFileSync(`docs/study/2027-week-${file}-sources.json`, "utf8"),
  );

  test(`2027 week ${file} assigns every unit and verse exactly once`, () => {
    const entry = curriculum.find((w) => w.number === week)!;
    assert.equal(plan.dates, `${entry.start}/${entry.end}`);
    const declared = sources.flatMap((s) =>
      s.units.map((u) => `${s.id}#${u.anchor}`),
    );
    assert.equal(new Set(declared).size, declared.length);
    assert.deepEqual(tasks.flatMap((t) => t.units).sort(), declared.sort());
    for (const [id, length] of Object.entries(chapters)) {
      const units = sources.find((s) => s.id === id)!.units;
      const verses = plan.days
        .flatMap((d) => d.adultTasks)
        .filter((t) => t.sourceId === id)
        .flatMap((t) => t.selectedIds)
        .flatMap((a) => units.find((u) => u.anchor === a)!.verseNumbers);
      assert.deepEqual(
        verses.sort((a, b) => a - b),
        Array.from({ length }, (_, i) => i + 1),
        id,
      );
    }
  });

  test(`2027 week ${file} links open the right place in both languages`, () => {
    for (const task of tasks) {
      const url = new URL(studySourceUrl(task, "ko"));
      assert.equal(url.pathname, task.path);
      assert.equal(url.hash, `#${task.anchor}`);
      assert.ok(verifiedEnglishSource(task), task.id);
      assert.equal(
        studyRelatedTasks(task, week).length,
        (task.relatedTaskIds || []).length,
      );
    }
  });

  test(`2027 week ${file} keeps days balanced and Sunday free`, () => {
    for (const day of plan.days.slice(0, 6)) {
      assert.ok(day.adultTasks.length && day.familyTasks.length);
      const talks = [...day.adultTasks, ...day.familyTasks].filter((t) =>
        t.path.includes("/general-conference/"),
      );
      assert.ok(talks.length <= 1, `day ${day.day}`);
    }
    assert.ok(isStudyRestDay(week, 7));
    assert.equal(dailyStudyHref(week, 7), `/week/${week}/day/7?track=adult`);
  });

  test(`2027 week ${file} study guide matches the plan in both languages`, () => {
    const aid = getStudyAid(week)!;
    assert.equal(aid.week, week);
    assert.deepEqual(
      aid.days.map((d) => d.day),
      [1, 2, 3, 4, 5, 6],
    );
    for (const day of aid.days) {
      const labels = plan.days[day.day - 1].adultTasks.map((t) => t.label);
      for (const reading of day.adult.read.ko.split("; "))
        assert.ok(
          labels.some((label) => label.startsWith(reading)),
          reading,
        );
    }
    const visual = aid.visual!;
    assert.equal(visual.dayIcons.length, 6);
    for (const { day } of [...visual.scenes, ...visual.hub!.around])
      assert.ok(day >= 1 && day <= 6);
    const check = (value: unknown): void => {
      if (Array.isArray(value)) return value.forEach(check);
      if (!value || typeof value !== "object") return;
      const pair = value as { ko?: string; en?: string };
      if (typeof pair.ko === "string") {
        assert.match(pair.ko, /[가-힣]/);
        assert.ok(pair.en?.trim());
        assert.doesNotMatch(pair.en!, /[가-힣]/);
      }
      Object.values(value).forEach(check);
    };
    check(aid);
  });
}

test("videos numbered differently in English open the matching video", () => {
  const video = (week: number, anchor: string) =>
    verifiedEnglishSource(
      getStudyPlan(week)!
        .days.flatMap((d) => [...d.adultTasks, ...d.familyTasks])
        .find((t) => t.sourceId === "manual" && t.anchor === anchor)!,
    )!.anchor;
  assert.equal(video(56, "figure9"), "figure8");
  assert.equal(video(57, "figure9"), "figure10");
  assert.equal(video(57, "figure13"), "figure14");
});
