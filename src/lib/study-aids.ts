import week53 from "@/data/study-aid-2027-week-01.json";
import type { UiLang } from "./i18n";

/** Newly written study help. Official text is never copied here, only cited. */
export type AidText = { ko: string; en: string };
export type AidSource = "scripture" | "helps" | "note";
export type AidPerson = { icon: string; name: AidText; note: AidText };
export type AidVisual = {
  families: {
    title: AidText;
    people: AidPerson[];
    bond: AidText;
    child: AidPerson;
  }[];
  kinship: AidText;
  scenes: {
    day: number;
    icon: string;
    when: AidText;
    title: AidText;
    ref: AidText;
  }[];
  dayIcons: string[];
};
export type StudyAid = {
  visual?: AidVisual;
  week: number;
  glance: AidText[];
  background: (AidText & { from: string })[];
  principles: { icon?: string; title: AidText; ref: AidText; body: AidText }[];
  words: { word: AidText; meaning: AidText }[];
  discussion: AidText[];
  days: {
    day: number;
    adult: { read: AidText; core: AidText; practice: AidText };
    family: { core: AidText; practice: AidText };
  }[];
};

const aids: Readonly<Record<number, StudyAid>> = { 53: week53 };
export const getStudyAid = (week: number): StudyAid | undefined => aids[week];
export const getDayAid = (week: number, day: number) =>
  aids[week]?.days.find((entry) => entry.day === day);
// Written in Korean and English; other languages read the English text.
export const aidText = (text: AidText, lang: UiLang) =>
  lang === "ko" ? text.ko : text.en;
