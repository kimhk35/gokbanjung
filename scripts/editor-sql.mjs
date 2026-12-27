// Builds DB업데이트_SQL편집기용.sql: every gokbanjung migration (2026092x…)
// for pasting into the Neon SQL Editor (no DATABASE_URL needed). All statements are "if not exists", so re-running is safe.
// Run: npm run db:editor-sql
import { readFileSync, readdirSync, writeFileSync } from "node:fs";

const migration = readdirSync("supabase/migrations")
  .filter((f) => /^2026092[7-9]|^202609[3-9]|^20261/.test(f))
  .sort()
  .map(
    (f) =>
      `-- ${f}\n` + readFileSync(`supabase/migrations/${f}`, "utf8").trim(),
  )
  .join("\n\n");
const out = `-- ================================================================
-- 곡반정와드 통합 사이트(gokbanjung) 데이터 창고 업데이트
-- 사용법: Neon → 연결한 프로젝트 → SQL Editor → New query
--         → 이 파일 내용을 전부 붙여 넣기 → Run
-- 기존 기록은 지우거나 고치지 않습니다. 새 표와 2027년 신약 52주를 더하고,
-- 주차 번호 한도만 52에서 104로 늘립니다. 두 번 실행해도 안전합니다.
-- 마지막 결과 칸에 "완료: ..." 가 나오면 성공입니다.
-- ================================================================

${migration}

select case
  when to_regclass('ggc.events') is not null
   and to_regclass('ggc.prompt_reply_reactions') is not null
   and to_regclass('ggc.verse_notes') is not null
   and to_regclass('ggc.text_note_comments') is not null
   and to_regclass('ggc.daily_insights') is not null
   and to_regclass('ggc.study_prompt_assignments') is not null
   and to_regclass('ggc.study_range_thoughts') is not null
   and to_regclass('ggc.study_material_progress') is not null
   and to_regclass('ggc.study_day_completion') is not null
   and to_regclass('ggc.study_point_events') is not null
   and (select count(*) from ggc.weeks where id between 53 and 104) = 52
   and to_regclass('ggc.stored_files') is not null
   and to_regclass('public.ggc_auth_user') is not null
   and to_regclass('public.ggc_auth_session') is not null
  then '완료: 와드 일정·함께 생각하기·의견 달기·로그인·파일 저장 표와 2027년 신약 52주가 준비되었습니다 (기존 기록 유지)'
  else '실패: 표를 만들지 못했습니다'
end as result;
`;
writeFileSync("DB업데이트_SQL편집기용.sql", out);
console.log("DB업데이트_SQL편집기용.sql written");
