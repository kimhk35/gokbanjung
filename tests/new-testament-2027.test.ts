import test from "node:test";
import assert from "node:assert/strict";
import { readFile, readdir } from "node:fs/promises";
import { PGlite } from "@electric-sql/pglite";
import {
  curriculum,
  currentWeek,
  dayIndex,
  LAST_WEEK,
  newestYearFirst,
  reading,
  referenceChapters,
  weekLabel,
  weekNo,
  weekYear,
  withUpcomingWeeks,
} from "../src/lib/curriculum";
import { parseScripture } from "../src/lib/scriptures";
import { studyProgress } from "../src/lib/study-progress";

const weeks2027 = curriculum.filter((w) => w.number > 52);
const NEW = "20261227090000_new_testament_2027.sql";

test("the 2027 calendar continues from 2026 without a gap", () => {
  assert.equal(LAST_WEEK, 104);
  assert.equal(weeks2027.length, 52);
  curriculum.forEach((w, i) => {
    assert.equal(w.number, i + 1);
    assert.equal(Date.parse(w.end) - Date.parse(w.start), 6 * 86400000);
    if (i)
      assert.equal(
        Date.parse(w.start) - Date.parse(curriculum[i - 1].end),
        86400000,
      );
  });
  assert.equal(currentWeek("2026-12-27")?.number, 52);
  const first = currentWeek("2026-12-28")!;
  assert.equal(first.number, 53);
  assert.equal(dayIndex(first, "2026-12-28"), 1);
  assert.equal(currentWeek("2027-12-26")?.number, 104);
  assert.deepEqual([52, 53, 104].map(weekNo), [52, 1, 52]);
  assert.deepEqual([52, 53].map(weekYear), [2026, 2027]);
  assert.equal(weekLabel(53), "2027 · 1");
  assert.deepEqual(
    newestYearFirst(curriculum)
      .slice(51, 53)
      .map((w) => w.number),
    [104, 1],
  );
});

test("Easter and the following week open their own lesson", () => {
  // The official site numbers these two lessons in the opposite order.
  const easter = currentWeek("2027-03-28")!;
  const after = currentWeek("2027-03-29")!;
  assert.equal(easter.reference.ko, "부활절 주간");
  assert.match(easter.sourceUrl, /new-testament-2027\/14\?/);
  assert.match(after.sourceUrl, /new-testament-2027\/13\?/);
  assert.equal(new Set(weeks2027.map((w) => w.sourceUrl)).size, 52);
});

test("every 2027 reading resolves to real chapters, including short letters", () => {
  for (const w of weeks2027) {
    if (["Easter", "Christmas"].includes(w.reference.en)) continue;
    for (const chapter of referenceChapters(w))
      assert.ok(parseScripture(chapter), `${w.number} ${chapter}`);
  }
  const week = (n: number) => curriculum[n - 1];
  assert.equal(referenceChapters(week(52 + 39)).length, 6); // Galatians
  assert.equal(referenceChapters(week(52 + 48)).length, 8); // 1–3 John; Jude
  assert.equal(referenceChapters(week(52 + 21))[0], "Joseph Smith—Matthew 1");
  assert.match(reading(week(52 + 39), 1, "ko"), /^갈라디아서 1장$/);
  assert.match(reading(week(53), 6, "ko"), /누가복음 1장/);
});

test("a database that still ends at week 52 does not freeze the new year", () => {
  const stored = curriculum.slice(0, 52);
  assert.equal(withUpcomingWeeks(stored).length, 104);
  assert.equal(withUpcomingWeeks([]).length, 104);
  assert.equal(withUpcomingWeeks(curriculum).length, 104);
});

test("progress is grouped by the chosen year", () => {
  const done = [
    { week: 1, day: 5 },
    { week: 53, day: 5 },
  ];
  assert.equal(studyProgress(curriculum, done, 2026).months[0].done, 1);
  const next = studyProgress(curriculum, done, 2027).months;
  assert.equal(next[0].month, "2027-01");
  assert.equal(next[0].done, 1);
});

test("upgrading keeps 2026 records apart from the same week of 2027", async () => {
  const db = new PGlite();
  await db.exec("create role authenticated; create role anon;");
  const files = (await readdir("supabase/migrations")).sort();
  for (const f of files.filter((f) => f < NEW))
    await db.exec(await readFile("supabase/migrations/" + f, "utf8"));
  // Production today: the seed without the 2027 rows.
  const seed = (await readFile("supabase/seed.sql", "utf8"))
    .split("\n")
    .filter((line) => {
      const m = line.match(
        /^insert into ggc\.(?:weeks\(.*?values\((\d+)|worksheets\(.*?',(\d+)|daily_lessons\(.*?values\('(\d+)-)/,
      );
      return !m || Number(m[1] || m[2] || m[3]) <= 52;
    })
    .join("\n");
  await db.exec(seed);
  const count = async (t: string) =>
    (await db.query<{ n: number }>(`select count(*)::int n from ggc.${t}`))
      .rows[0].n;
  assert.equal(await count("weeks"), 52);
  const me = "00000000-0000-4000-8000-000000000001";
  await db.exec(`insert into ggc.actors(id,kind,role,nickname) values('${me}','user','TEACHER','A');
    insert into ggc.reflections(owner_id,week,day,content) values('${me}',1,1,'{"0":"2026"}');
    insert into ggc.study_material_progress(owner_id,week,day,track,task_id) values('${me}',1,1,'adult','x');`);
  const migration = await readFile("supabase/migrations/" + NEW, "utf8");
  await db.exec(migration);
  await db.exec(migration);
  assert.equal(await count("weeks"), 104);
  assert.equal(await count("worksheets"), 104);
  assert.equal(await count("daily_lessons"), 728);
  const progress = (week: number) =>
    db.query(
      "insert into ggc.study_material_progress(owner_id,week,day,track,task_id) values($1,$2,1,'adult','x')",
      [me, week],
    );
  await progress(53);
  await progress(104);
  await assert.rejects(() => progress(105));
  await db.query(
    "insert into ggc.reflections(owner_id,week,day,content) values($1,53,1,$2)",
    [me, JSON.stringify({ 0: "2027" })],
  );
  const rows = await db.query<{ week: number; text: string }>(
    "select week,content->>'0' as text from ggc.reflections order by week",
  );
  assert.deepEqual(rows.rows, [
    { week: 1, text: "2026" },
    { week: 53, text: "2027" },
  ]);
  const limits = await db.query<{ d: string }>(
    "select pg_get_constraintdef(oid) d from pg_constraint where conname ~ '_weeks?_check$'",
  );
  assert.equal(limits.rows.length, 7);
  for (const { d } of limits.rows) assert.match(d, /104/);
  await db.close();
});
