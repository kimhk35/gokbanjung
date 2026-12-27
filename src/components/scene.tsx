"use client";
import { useEffect } from "react";
import { skyAt } from "@/lib/sky";

const cloud =
  "M0 40c0-14 12-22 26-20 6-16 34-22 48-6 14-10 36-4 38 12 16-2 28 6 28 16 0 8-8 12-18 12H18C8 54 0 50 0 40Z";

/** Layered hills under a sky that follows the hour, behind every page.
 *  Decorative, drawn in code; star positions are fixed for hydration. */
export function SceneBackground() {
  useEffect(() => {
    const set = () => {
      document.documentElement.dataset.sky = skyAt(new Date());
    };
    set();
    const timer = setInterval(set, 60_000);
    return () => clearInterval(timer);
  }, []);
  return (
    <div className="scene" aria-hidden="true">
      <i className="scene-milky" />
      <i className="scene-aurora a0" />
      <i className="scene-aurora a1" />
      <i className="scene-sun" />
      <i className="scene-rays" />
      <div className="scene-stars">
        {Array.from({ length: 64 }, (_, i) => (
          <i
            key={i}
            style={{
              left: `${(i * 61 + 17) % 100}%`,
              top: `${(i * 43 + 5) % 72}%`,
              width: `${1 + (i % 4) * 0.7}px`,
              animationDelay: `${-(i % 9)}s`,
              animationDuration: `${4 + (i % 6)}s`,
            }}
          />
        ))}
      </div>
      <i className="scene-comet" />
      <i className="scene-comet late" />
      {[0, 1, 2, 3].map((n) => (
        <svg key={n} className={`scene-cloud c${n}`} viewBox="0 0 140 56">
          <path d={cloud} />
        </svg>
      ))}
      <svg
        className="scene-land"
        viewBox="0 0 1440 420"
        preserveAspectRatio="none"
      >
        <path
          fill="#e2eae7"
          d="M0 190 180 110 330 175 520 70 720 170 900 95 1110 185 1290 105 1440 165V420H0Z"
        />
        <path
          fill="#d5e5dd"
          d="M0 265C190 175 380 285 600 230S980 180 1160 240 1360 250 1440 215V420H0Z"
        />
        <path
          fill="#c6ddd2"
          d="M0 335C240 265 470 350 760 310S1220 270 1440 325V420H0Z"
        />
      </svg>
      <div className="scene-dust">
        {Array.from({ length: 26 }, (_, i) => (
          <i
            key={i}
            style={{
              left: `${(i * 47 + 3) % 100}%`,
              width: `${4 + (i % 5) * 2}px`,
              animationDelay: `${-((i * 5) % 24)}s`,
              animationDuration: `${17 + (i % 7) * 2}s`,
            }}
          />
        ))}
      </div>
    </div>
  );
}
