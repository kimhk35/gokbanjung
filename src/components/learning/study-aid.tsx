"use client";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { useApp } from "../provider";
import {
  aidText,
  getDayAid,
  getStudyAid,
  type AidText,
} from "@/lib/study-aids";
import { DayPath, PeopleMap, StoryLine } from "./week-visuals";
import {
  dailyStudyHref,
  getStudyDay,
  studyDayTitle,
  studyFamilyTitle,
  type StudyTrack,
} from "@/lib/cfm-study-plan";

export function DayAid({
  week,
  day,
  track,
}: {
  week: number;
  day: number;
  track: StudyTrack;
}) {
  const { uiLang, t } = useApp();
  const aid = getDayAid(week, day);
  const plan = getStudyDay(week, day);
  if (!aid || !plan) return null;
  const say = (text: AidText) => aidText(text, uiLang);
  const part = aid[track];
  return (
    <div className="day-aid">
      {track === "adult" && (
        <p className="day-aid-ref">{say(aid.adult.read)}</p>
      )}
      <h3>{t("오늘의 핵심", "Today’s main idea")}</h3>
      <p>{say(part.core)}</p>
      {uiLang === "ko" && (
        <>
          <h3>{t("생각할 질문", "A question to ponder")}</h3>
          <p>{track === "adult" ? plan.question : plan.familyQuestion}</p>
        </>
      )}
      <h3>{t("오늘의 실천", "Put it into practice")}</h3>
      <p>{say(part.practice)}</p>
      {track === "family" && uiLang === "ko" && (
        <>
          <h3>{t("함께 하는 활동", "Activity together")}</h3>
          <p>{plan.familyActivity}</p>
        </>
      )}
    </div>
  );
}

export function WeekAid({ week }: { week: number }) {
  const { uiLang, t } = useApp();
  const aid = getStudyAid(week);
  if (!aid) return null;
  const say = (text: AidText) => aidText(text, uiLang);
  const origin = (from: string) =>
    from === "scripture"
      ? t("경전", "Scripture")
      : from === "helps"
        ? t("경전 도움말", "Scripture Helps")
        : t("덧붙인 설명", "Added note");
  return (
    <section className="week-aid" aria-labelledby="week-aid-title">
      <h2 id="week-aid-title">
        {t("이번 주 학습자료", "This week’s study guide")}{" "}
        <span className="aid-new">NEW</span>
      </h2>
      <p className="muted">
        {t(
          "교재를 읽으며 함께 보도록 새로 쓴 도움 글입니다. 공식 교재가 아니며, 원문은 위의 공식 교재에서 읽을 수 있습니다.",
          "A newly written companion to the manual. It is not an official publication; read the original in the official manual above.",
        )}
      </p>
      <ul className="aid-glance">
        {aid.glance.map((line) => (
          <li key={line.ko}>{say(line)}</li>
        ))}
      </ul>
      <DayPath week={week} />
      {aid.visual && (
        <>
          <PeopleMap visual={aid.visual} week={week} />
          <StoryLine visual={aid.visual} week={week} />
        </>
      )}
      <details open>
        <summary>{t("핵심 원리", "Key principles")}</summary>
        <div className="aid-principles">
          {aid.principles.map((item) => (
            <article key={item.title.ko}>
              {item.icon && (
                <span className="aid-icon" aria-hidden="true">
                  {item.icon}
                </span>
              )}
              <h3>{say(item.title)}</h3>
              <p className="day-aid-ref">{say(item.ref)}</p>
              <p>{say(item.body)}</p>
            </article>
          ))}
        </div>
      </details>
      <details>
        <summary>{t("배경 알아보기", "Background")}</summary>
        {aid.background.map((item) => (
          <p key={item.ko}>
            <span className="aid-origin">{origin(item.from)}</span> {say(item)}
          </p>
        ))}
      </details>
      <details>
        <summary>{t("낱말 풀이", "Words to know")}</summary>
        <dl>
          {aid.words.map((item) => (
            <div key={item.word.ko}>
              <dt>{say(item.word)}</dt>
              <dd>{say(item.meaning)}</dd>
            </div>
          ))}
        </dl>
      </details>
      <details>
        <summary>{t("함께 나눌 질문", "Questions to discuss")}</summary>
        <ol>
          {aid.discussion.map((item) => (
            <li key={item.ko}>{say(item)}</li>
          ))}
        </ol>
      </details>
      <h2>{t("하루 분량", "Daily portions")}</h2>
      {aid.days.map(({ day }) => {
        const plan = getStudyDay(week, day);
        if (!plan) return null;
        return (
          <details className="aid-day" key={day}>
            <summary>
              <span>
                {t(
                  ["월", "화", "수", "목", "금", "토"][day - 1],
                  ["MON", "TUE", "WED", "THU", "FRI", "SAT"][day - 1],
                )}
              </span>{" "}
              {studyDayTitle(plan, week, uiLang !== "ko")}
            </summary>
            <DayAid week={week} day={day} track="adult" />
            <Link className="aid-read" href={dailyStudyHref(week, day)}>
              {t("이 날 분량 읽기", "Read this portion")}
              <ArrowRight size={17} aria-hidden="true" />
            </Link>
            <div className="aid-family">
              <h3>
                {t("어린이·가족", "Children · family")} ·{" "}
                {studyFamilyTitle(plan, week, uiLang !== "ko")}
              </h3>
              <DayAid week={week} day={day} track="family" />
              <Link
                className="aid-read"
                href={dailyStudyHref(week, day, "family")}
              >
                {t("가족과 함께 읽기", "Read as a family")}
                <ArrowRight size={17} aria-hidden="true" />
              </Link>
            </div>
          </details>
        );
      })}
    </section>
  );
}
