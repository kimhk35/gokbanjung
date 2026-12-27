import test from "node:test";
import assert from "node:assert/strict";
import { readFile, readdir } from "node:fs/promises";

// Simulates the production database: every earlier migration applied, the
// gokbanjung migration not yet. The editor file must add the tables, keep
// existing rows, and be safe to run a second time.
test("SQL-editor update file installs the new tables, can run twice, and keeps existing rows", async () => {
  const sql = await readFile("DB업데이트_SQL편집기용.sql", "utf8");
  // The only non-additive statements: seven week-number checks are replaced in
  // place by a wider limit (52 -> 104). Every drop must have its own re-add.
  const widened =
    /alter table ggc\.(\w+) drop constraint if exists (\1_weeks?_check);\s*alter table ggc\.\1 add constraint \2 check \([^;]*104[^;]*\);/g;
  assert.equal([...sql.matchAll(widened)].length, 7);
  assert.doesNotMatch(
    sql.replace(widened, ""),
    /\b(drop|truncate|delete\s+from|alter\s+table\s+ggc\.(?!event|prompt|verse|lesson_text|text_note|daily_insight|study_|stored_files))/i,
    "additive only",
  );
  const { PGlite } = await import("@electric-sql/pglite");
  const db = new PGlite();
  await db.exec(
    "create role authenticated; create role anon; create schema ggc;",
  );
  for (const file of (await readdir("supabase/migrations")).sort())
    if (!/^2026092[7-9]|^202609[3-9]|^20261/.test(file))
      await db.exec(await readFile("supabase/migrations/" + file, "utf8"));
  await db.exec(await readFile("supabase/seed.sql", "utf8"));
  await db.query(
    "insert into ggc.actors(kind,role,nickname) values('user','ADMIN','기존 관리자')",
  );
  const count = async () =>
    (await db.query<{ n: number }>("select count(*)::int as n from ggc.actors"))
      .rows[0].n;
  const before = await count();
  for (let run = 0; run < 2; run++) {
    const results = await db.exec(sql);
    const last = results.at(-1)!.rows[0] as { result: string };
    assert.equal(
      last.result,
      "완료: 와드 일정·함께 생각하기·의견 달기·로그인·파일 저장 표와 2027년 신약 52주가 준비되었습니다 (기존 기록 유지)",
    );
  }
  assert.equal(await count(), before);
  const tables = await db.query<{ t: string }>(
    "select to_regclass('ggc.events')::text as t union all select to_regclass('ggc.prompt_reply_reactions')::text union all select to_regclass('ggc.verse_notes')::text union all select to_regclass('ggc.text_note_comments')::text union all select to_regclass('ggc.study_prompt_assignments')::text union all select to_regclass('ggc.study_range_thoughts')::text union all select to_regclass('ggc.study_material_progress')::text union all select to_regclass('ggc.study_day_completion')::text union all select to_regclass('ggc.stored_files')::text union all select to_regclass('public.ggc_auth_user')::text",
  );
  assert.deepEqual(
    tables.rows.map((r) => r.t),
    [
      "ggc.events",
      "ggc.prompt_reply_reactions",
      "ggc.verse_notes",
      "ggc.text_note_comments",
      "ggc.study_prompt_assignments",
      "ggc.study_range_thoughts",
      "ggc.study_material_progress",
      "ggc.study_day_completion",
      "ggc.stored_files",
      "ggc_auth_user",
    ],
  );
  await db.close();
});
