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

type Source = {
  id: string;
  path: string;
  lang: string;
  units: { anchor: string; verseNumbers: number[] }[];
};

const week = 49;
const plan = getStudyPlan(week)!;
const sources: Source[] = JSON.parse(
  readFileSync("docs/study/2026-week-49-sources.json", "utf8"),
);
const tasks = plan.days.flatMap((day) => [
  ...day.adultTasks,
  ...day.familyTasks,
]);
const sourceById = new Map(sources.map((source) => [source.id, source]));

test("week 49 assigns all four complete books and every scoped source unit once", () => {
  assert.equal(plan.dates, "2026-11-30/2026-12-06");
  assert.deepEqual(
    plan.days.map(({ day }) => day),
    [1, 2, 3, 4, 5, 6, 7],
  );
  const expected = sources.flatMap(({ id, units }) =>
    units.map(({ anchor }) => `${id}#${anchor}`),
  );
  assert.equal(new Set(tasks.map(({ id }) => id)).size, tasks.length);
  assert.equal(new Set(expected).size, expected.length);
  assert.deepEqual(
    tasks.flatMap(({ units }) => units).toSorted(),
    expected.toSorted(),
  );

  const selected = tasks.flatMap((task) => {
    const source = sourceById.get(task.sourceId)!;
    const start = new URL(studySourceUrl(task, "ko", false, week));
    const end = new URL(studySourceUrl(task, "ko", true, week));
    assert.equal(start.pathname, source.path);
    assert.equal(start.searchParams.get("lang"), source.lang);
    assert.equal(start.searchParams.get("id"), task.selectedIds.join(","));
    assert.equal(end.searchParams.get("id"), start.searchParams.get("id"));
    assert.equal(start.hash, `#${task.selectedIds[0]}`);
    assert.equal(end.hash, `#${task.selectedIds.at(-1)}`);
    return task.selectedIds.map(
      (anchor) => `${source.path}?${source.lang}#${anchor}`,
    );
  });
  assert.equal(new Set(selected).size, selected.length);

  const chapters = {
    micah: [16, 13, 12, 13, 15, 16, 20],
    nahum: [15, 13, 19],
    habakkuk: [17, 20, 19],
    zephaniah: [18, 15, 20],
  };
  const adult = plan.days.flatMap((day) => day.adultTasks);
  for (const [book, counts] of Object.entries(chapters)) {
    for (const [index, count] of counts.entries()) {
      const id = book + (index + 1);
      const units = sourceById.get(id)!.units;
      const assigned = adult
        .filter((task) => task.sourceId === id)
        .flatMap((task) =>
          task.selectedIds.flatMap(
            (anchor) =>
              units.find((unit) => unit.anchor === anchor)!.verseNumbers,
          ),
        );
      assert.deepEqual(
        assigned.toSorted((a, b) => a - b),
        Array.from({ length: count }, (_, n) => n + 1),
        id,
      );
    }
  }
});

test("week 49 keeps prompt passages adjacent and routes shared verses to their sole assignment", () => {
  const thursday = getStudyDay(week, 4)!.adultTasks;
  const saturday = getStudyDay(week, 6)!.adultTasks;
  const adjacent = [
    [thursday, "p7", ["habakkuk1#p1", "mark4#p37", "dc121#p1"]],
    [
      thursday,
      "p8",
      [
        "habakkuk1#p5",
        "habakkuk1#p12",
        "habakkuk2#p1",
        "mark4#p39",
        "dc121#p7",
        "manual#figure9",
      ],
    ],
    [saturday, "p12", ["zephaniah3#p14", "3ne17#title_number1"]],
  ] as const;
  for (const [daily, anchor, expected] of adjacent) {
    const index = daily.findIndex(
      (task) => task.sourceId === "manual" && task.selectedIds.includes(anchor),
    );
    assert.ok(index >= 0, anchor);
    assert.deepEqual(
      daily
        .slice(index + 1, index + 1 + expected.length)
        .map((task) => `${task.sourceId}#${task.anchor}`),
      expected,
    );
  }
  const seek = saturday.find(
    (task) => task.sourceId === "manual" && task.selectedIds.includes("p11"),
  )!;
  const [shared] = studyRelatedTasks(seek, week);
  assert.equal(shared.track, "adult");
  assert.equal(shared.day, 6);
  assert.ok(shared.task.selectedIds.includes("p18"));
  assert.ok(shared.task.selectedIds.includes("p19"));
});

test("week 49 spreads complete talks over four days and leaves Sunday open in the reader", () => {
  const assigned = plan.days.map((day) => [
    ...new Set(
      [...day.adultTasks, ...day.familyTasks]
        .filter(
          (task) =>
            task.path.includes("/general-conference/") ||
            task.sourceId === "uchtdorf",
        )
        .map((task) => task.sourceId),
    ),
  ]);
  assert.deepEqual(assigned, [
    [],
    ["renlund"],
    ["cook"],
    ["uchtdorf"],
    ["gong"],
    [],
    [],
  ]);
  for (const day of plan.days.slice(0, 6)) {
    assert.ok(day.adultTasks.length && day.familyTasks.length);
    assert.equal(
      dailyStudyHref(week, day.day),
      `/week/49/day/${day.day}?track=adult`,
    );
  }
  assert.ok(isStudyRestDay(week, 7));
  assert.equal(
    dailyStudyHref(week, 7, "family"),
    "/week/49/day/7?track=family",
  );
  assert.deepEqual(plan.days[6].adultTasks, []);
  assert.deepEqual(plan.days[6].familyTasks, []);
});
