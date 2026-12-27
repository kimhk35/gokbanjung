import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { skyAt } from "../src/lib/sky";

test("the sky follows the hour in Korea", () => {
  const at = (hour: number) =>
    skyAt(new Date(Date.UTC(2027, 0, 4, (hour + 15) % 24)));
  assert.deepEqual([4, 5, 8, 9, 15, 16, 19, 20, 23, 0].map(at), [
    "night",
    "dawn",
    "dawn",
    "day",
    "day",
    "dusk",
    "dusk",
    "night",
    "night",
    "night",
  ]);
});

test("light skies keep text on the scenery readable", () => {
  const luminance = (hex: string) =>
    [1, 3, 5]
      .map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
      .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
      .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
  const css = readFileSync("src/app/awe.css", "utf8");
  const skies = [
    ...css.matchAll(
      /data-sky="\w+"\]:not[^}]*?\.scene \{\s*background: ([^;]+);/g,
    ),
  ];
  assert.equal(skies.length, 3);
  for (const [, gradient] of skies)
    for (const [stop] of gradient.matchAll(/#[0-9a-f]{6}/g))
      for (const text of ["#4d5955", "#84500c"]) {
        const ratio = (luminance(stop) + 0.05) / (luminance(text) + 0.05);
        assert.ok(ratio >= 4.5, `${text} on ${stop}: ${ratio.toFixed(2)}`);
      }
});
