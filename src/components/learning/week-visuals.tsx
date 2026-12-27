"use client";
import Link from "next/link";
import { useApp } from "../provider";
import {
  aidText,
  getStudyAid,
  type AidPerson,
  type AidVisual,
} from "@/lib/study-aids";
import {
  dailyStudyHref,
  getStudyDay,
  studyDayTitle,
} from "@/lib/cfm-study-plan";
import { weekNo } from "@/lib/curriculum";
import type { Week } from "@/lib/types";

const PARTS = [
  { id: "gospels", until: 78, ko: "복음서", en: "The Gospels" },
  { id: "acts", until: 83, ko: "사도행전", en: "Acts" },
  { id: "epistles", until: 100, ko: "서신서", en: "The Epistles" },
  { id: "revelation", until: 103, ko: "요한계시록", en: "Revelation" },
  { id: "christmas", until: 104, ko: "성탄절", en: "Christmas" },
] as const;
const EASTER = 65;

/** All 52 weeks of 2027, coloured by the part of the New Testament. */
export function YearMap({
  weeks,
  current,
}: {
  weeks: Week[];
  current?: number;
}) {
  const { t, tl } = useApp();
  return (
    <section className="year-map" aria-labelledby="year-map-title">
      <h2 id="year-map-title">
        {t("한 해 말씀 지도", "The year at a glance")}
      </h2>
      <p className="muted">
        {t(
          "칸 하나가 한 주입니다. 누르면 그 주로 갑니다.",
          "Each tile is one week. Choose one to open it.",
        )}
      </p>
      <div className="year-parts">
        {PARTS.map((part, i) => {
          const from = i ? PARTS[i - 1].until : 52;
          const list = weeks.filter(
            (w) => w.number > from && w.number <= part.until,
          );
          return (
            <div key={part.id} className={`year-part ${part.id}`}>
              <h3>{t(part.ko, part.en)}</h3>
              <div>
                {list.map((w) => (
                  <Link
                    key={w.number}
                    href={`/week/${w.number}`}
                    className={current && w.number < current ? "past" : ""}
                    aria-current={w.number === current ? "true" : undefined}
                    aria-label={`WEEK ${weekNo(w.number)} · ${tl(w.reference)}`}
                    title={`${tl(w.reference)} · ${tl(w.title)}`}
                  >
                    {w.number === EASTER ? "🌅" : weekNo(w.number)}
                  </Link>
                ))}
              </div>
            </div>
          );
        })}
      </div>
      <p className="muted year-note">🌅 {t("부활절 주간", "Easter week")}</p>
    </section>
  );
}

/** Stepping stones from Monday to the Sunday rest day. */
export function DayPath({ week }: { week: number }) {
  const { t, uiLang } = useApp();
  const icons = getStudyAid(week)?.visual?.dayIcons || [];
  const names = [
    t("월", "MON"),
    t("화", "TUE"),
    t("수", "WED"),
    t("목", "THU"),
    t("금", "FRI"),
    t("토", "SAT"),
  ];
  return (
    <nav
      className="day-path"
      aria-label={t("하루에 한 걸음", "One step a day")}
    >
      <h3>{t("하루에 한 걸음", "One step a day")}</h3>
      <ol>
        {names.map((name, i) => {
          const plan = getStudyDay(week, i + 1);
          return (
            plan && (
              <li key={name}>
                <Link href={dailyStudyHref(week, i + 1)}>
                  <span aria-hidden="true">{icons[i] || "📖"}</span>
                  <strong>{name}</strong>
                  <small>{studyDayTitle(plan, week, uiLang !== "ko")}</small>
                </Link>
              </li>
            )
          );
        })}
        <li className="rest">
          <Link href={dailyStudyHref(week, 7)}>
            <span aria-hidden="true">☀️</span>
            <strong>{t("일", "SUN")}</strong>
            <small>{t("쉼", "Rest")}</small>
          </Link>
        </li>
      </ol>
    </nav>
  );
}

export function PeopleMap({
  visual,
  week,
}: {
  visual: AidVisual;
  week: number;
}) {
  const { t, uiLang } = useApp();
  const person = (p: AidPerson, child = false) => (
    <div className={child ? "person child" : "person"} key={p.name.ko}>
      <span aria-hidden="true">{p.icon}</span>
      <strong>{aidText(p.name, uiLang)}</strong>
      <small>{aidText(p.note, uiLang)}</small>
    </div>
  );
  return (
    <section className="people-map">
      <h3>{t("이번 주에 만날 사람들", "People you will meet")}</h3>
      {visual.hub && (
        <>
          <p className="hub-title">{aidText(visual.hub.title, uiLang)}</p>
          <div className="hub-center">{person(visual.hub.center, true)}</div>
          <ul className="hub">
            {visual.hub.around.map((p) => (
              <li key={p.name.ko}>
                <Link href={dailyStudyHref(week, p.day)}>{person(p)}</Link>
              </li>
            ))}
          </ul>
        </>
      )}
      {visual.families && (
        <div className="families">
          {visual.families.map((f) => (
            <div className="family" key={f.title.ko}>
              <h4>{aidText(f.title, uiLang)}</h4>
              <div className="couple">
                {person(f.people[0])}
                <em>{aidText(f.bond, uiLang)}</em>
                {person(f.people[1])}
              </div>
              <i className="stem" aria-hidden="true" />
              {person(f.child, true)}
            </div>
          ))}
        </div>
      )}
      {visual.kinship && (
        <p className="kinship">🔗 {aidText(visual.kinship, uiLang)}</p>
      )}
    </section>
  );
}

export function StoryLine({
  visual,
  week,
}: {
  visual: AidVisual;
  week: number;
}) {
  const { t, uiLang } = useApp();
  return (
    <section className="story-line">
      <h3>{t("이야기의 흐름", "How the story unfolds")}</h3>
      <ol>
        {visual.scenes.map((s) => (
          <li key={s.ref.ko}>
            <Link href={dailyStudyHref(week, s.day)}>
              <span aria-hidden="true">{s.icon}</span>
              <div>
                <small>{aidText(s.when, uiLang)}</small>
                <strong>{aidText(s.title, uiLang)}</strong>
                <em>{aidText(s.ref, uiLang)}</em>
              </div>
            </Link>
          </li>
        ))}
      </ol>
    </section>
  );
}
