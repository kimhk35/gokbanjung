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

const week = 50;
const plan = getStudyPlan(week)!;
const tasks = plan.days.flatMap((day) => [
  ...day.adultTasks,
  ...day.familyTasks,
]);
const sources = JSON.parse(
  readFileSync("docs/study/2026-week-50-sources.json", "utf8"),
) as {
  id: string;
  path: string;
  lang: string;
  units: { anchor: string; verseNumbers: number[] }[];
}[];

test("week 50 assigns each declared source unit and each of the 223 prescribed verses once", () => {
  assert.equal(plan.dates, "2026-12-07/2026-12-13");
  const declared = sources.flatMap((source) =>
    source.units.map((unit) => `${source.id}#${unit.anchor}`),
  );
  assert.equal(new Set(declared).size, declared.length);
  assert.equal(new Set(tasks.map((task) => task.id)).size, tasks.length);
  assert.deepEqual(tasks.flatMap((task) => task.units).sort(), declared.sort());

  const visible = tasks.flatMap((task) => {
    const first = new URL(studySourceUrl(task, "ko", false, week));
    const last = new URL(studySourceUrl(task, "ko", true, week));
    assert.equal(first.pathname, task.path);
    assert.equal(first.searchParams.get("lang"), task.sourceLang);
    assert.equal(first.searchParams.get("id"), task.selectedIds.join(","));
    assert.equal(last.searchParams.get("id"), first.searchParams.get("id"));
    assert.equal(first.hash, `#${task.anchor}`);
    assert.equal(last.hash, `#${task.endAnchor}`);
    return task.selectedIds.map(
      (anchor) => `${task.path}?${task.sourceLang}#${anchor}`,
    );
  });
  assert.equal(new Set(visible).size, visible.length);

  const chapterLengths = {
    haggai1: 15,
    haggai2: 23,
    zechariah1: 21,
    zechariah2: 13,
    zechariah3: 10,
    zechariah4: 14,
    zechariah7: 14,
    zechariah8: 23,
    zechariah9: 17,
    zechariah10: 12,
    zechariah11: 17,
    zechariah12: 14,
    zechariah13: 9,
    zechariah14: 21,
  };
  const basic = plan.days.flatMap((day) => day.adultTasks);
  for (const [id, length] of Object.entries(chapterLengths)) {
    const source = sources.find((item) => item.id === id)!;
    const assigned = new Set(
      basic
        .filter((task) => task.sourceId === id)
        .flatMap((task) => task.selectedIds),
    );
    const verses = source.units
      .filter((unit) => assigned.has(unit.anchor))
      .flatMap((unit) => unit.verseNumbers);
    assert.deepEqual(
      verses.sort((a, b) => a - b),
      Array.from({ length }, (_, index) => index + 1),
      id,
    );
  }
});

test("the designated readings follow the prompt and shared family links point to the same material", () => {
  for (const [day, anchor, following] of [
    [1, "p4", ["haggai1", "haggai2", "ezra4"]],
    [1, "p8", ["dc95"]],
    [
      2,
      "p10",
      ["ex28", "zechariah1", "zechariah3", "zechariah7", "zechariah8"],
    ],
    [3, "p11", ["zechariah2", "zechariah8", "zechariah14"]],
    [4, "p13", ["zechariah9", "matt21", "pet3"]],
    [5, "p14", ["zechariah11", "matt26", "matt27"]],
    [5, "p15", ["zechariah12", "john19", "rev1"]],
    [6, "p16", ["zechariah13", "zechariah14", "matt26", "dc45"]],
  ] as const) {
    const daily = plan.days[day - 1].adultTasks;
    const index = daily.findIndex(
      (task) => task.sourceId === "manual" && task.selectedIds.includes(anchor),
    );
    assert.ok(index >= 0, anchor);
    assert.deepEqual(
      daily
        .slice(index + 1, index + 1 + following.length)
        .map((task) => task.sourceId),
      following,
    );
  }
  const familyComparison = plan.days[4].familyTasks.find(
    (task) => task.sourceId === "manual" && task.selectedIds.includes("p24"),
  )!;
  const related = studyRelatedTasks(familyComparison, week);
  assert.equal(related.length, 7);
  assert.ok(related.every((item) => item.track === "adult"));
  assert.deepEqual(
    related.slice(0, 3).map((item) => item.task.sourceId),
    ["zechariah9", "matt21", "pet3"],
  );
});

test("week 50 caps long messages at two per day and keeps Sunday for catch-up", () => {
  for (const day of plan.days.slice(0, 6)) {
    assert.ok(day.adultTasks.length && day.familyTasks.length);
    assert.equal(
      dailyStudyHref(week, day.day),
      `/week/50/day/${day.day}?track=adult`,
    );
    const talks = new Set(
      [...day.adultTasks, ...day.familyTasks]
        .filter(
          (task) =>
            task.path.includes("/general-conference/") ||
            task.sourceId === "nelson-future",
        )
        .map((task) => task.sourceId),
    );
    assert.ok(talks.size <= 2, `day ${day.day}`);
  }
  assert.ok(isStudyRestDay(week, 7));
  assert.equal(
    dailyStudyHref(week, 7, "family"),
    "/week/50/day/7?track=family",
  );
  assert.deepEqual(plan.days[6].adultTasks, []);
  assert.deepEqual(plan.days[6].familyTasks, []);
});
