export type Sky = "dawn" | "day" | "dusk" | "night";

/** The hour in Korea decides which sky is behind the pages. */
export function skyAt(now: Date): Sky {
  const hour = (now.getUTCHours() + 9) % 24;
  if (hour >= 5 && hour < 9) return "dawn";
  if (hour >= 9 && hour < 16) return "day";
  if (hour >= 16 && hour < 20) return "dusk";
  return "night";
}
