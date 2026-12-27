import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import {
  dailyStudyHref,
  getStudyDay,
  getStudyPlan,
  isStudyRestDay,
  studyRelatedTasks,
  studySourceUrl,
} from "../src/lib/cfm-study-plan";
import { curriculum } from "../src/lib/curriculum";
import { getStudyAid } from "../src/lib/study-aids";

const week = 53;
const plan = getStudyPlan(week)!;
const tasks = plan.days.flatMap((d) => [...d.adultTasks, ...d.familyTasks]);
const sources = JSON.parse(
  readFileSync("docs/study/2027-week-01-sources.json", "utf8"),
) as { id: string; units: { anchor: string; verseNumbers: number[] }[] }[];

test("2027 week 1 assigns every source unit and all 105 verses exactly once", () => {
  const entry = curriculum.find((w) => w.number === week)!;
  assert.equal(plan.dates, `${entry.start}/${entry.end}`);
  const declared = sources.flatMap((s) =>
    s.units.map((u) => `${s.id}#${u.anchor}`),
  );
  assert.equal(new Set(declared).size, declared.length);
  assert.deepEqual(tasks.flatMap((t) => t.units).sort(), declared.sort());
  for (const [id, length] of [
    ["matt1", 25],
    ["luke1", 80],
  ] as const) {
    const units = sources.find((s) => s.id === id)!.units;
    const verses = plan.days
      .flatMap((d) => d.adultTasks)
      .filter((t) => t.sourceId === id)
      .flatMap((t) => t.selectedIds)
      .flatMap((a) => units.find((u) => u.anchor === a)!.verseNumbers);
    assert.deepEqual(
      verses.sort((a, b) => a - b),
      Array.from({ length }, (_, i) => i + 1),
    );
  }
  for (const task of tasks) {
    const url = new URL(studySourceUrl(task, "ko"));
    assert.equal(url.pathname, task.path);
    assert.equal(url.hash, `#${task.anchor}`);
  }
});

test("each reading follows the prompt that calls for it", () => {
  for (const [day, anchor, following] of [
    [1, "p_ucUgN", ["gs-matthew", "gs-luke"]],
    [1, "p_wKKw0", ["luke1"]],
    [1, "p_aYSSX", ["aof6"]],
    [2, "p_fq6GX", ["holland"]],
    [3, "p_a0EmY", ["luke1"]],
    [4, "p_izJlg", ["1ne11", "mosiah3", "alma7"]],
    [4, "p_vQM1R", ["luke1"]],
    [5, "p_ymDXN", ["luke1"]],
    [6, "p_qBoEb", ["matt1"]],
  ] as const) {
    const daily = plan.days[day - 1].adultTasks;
    const i = daily.findIndex((t) => t.selectedIds.includes(anchor));
    assert.ok(i >= 0, anchor);
    assert.deepEqual(
      daily.slice(i + 1, i + 1 + following.length).map((t) => t.sourceId),
      following,
    );
  }
  for (const task of tasks)
    assert.equal(
      studyRelatedTasks(task, week).length,
      (task.relatedTaskIds || []).length,
    );
});

test("messages are spread out and Sunday stays free", () => {
  for (const day of plan.days.slice(0, 6)) {
    assert.ok(day.adultTasks.length && day.familyTasks.length);
    const talks = [...day.adultTasks, ...day.familyTasks].filter((t) =>
      t.path.includes("/general-conference/"),
    );
    assert.ok(talks.length <= 1, `day ${day.day}`);
  }
  assert.ok(isStudyRestDay(week, 7));
  assert.equal(dailyStudyHref(week, 7), "/week/53/day/7?track=adult");
});

test("the study guide covers the same six days and is complete in both languages", () => {
  const aid = getStudyAid(week)!;
  assert.deepEqual(
    aid.days.map((d) => d.day),
    [1, 2, 3, 4, 5, 6],
  );
  for (const day of aid.days) assert.ok(getStudyDay(week, day.day));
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
  // Every daily reading range named in the guide is what that day assigns.
  aid.days.forEach((day) => {
    const labels = plan.days[day.day - 1].adultTasks.map((t) => t.label);
    if (day.day < 6)
      assert.ok(
        labels.some((label) => label.startsWith(day.adult.read.ko)),
        day.adult.read.ko,
      );
  });
});
