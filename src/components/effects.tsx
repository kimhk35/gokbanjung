"use client";
import { useEffect, useRef, useState } from "react";
import { usePathname } from "next/navigation";
import { EFFECTS_EVENT, CELEBRATE_EVENT } from "@/lib/effects";
import { useApp } from "./provider";

const REVEAL =
  "main .page > section, main .page > .panel, main .feature-card, main .week-card, main .rhythm > div, main .aid-day, main .week-aid details, main .page-title, main .year-map, main .people-map, main .story-line li, main .day-path, main .aid-principles article";
const TILT = ".feature-card, .week-card, .desktop-nav a";

/** Decorative motion only. Nothing is hidden unless this script is running, so
 *  the page stays readable without it, with reduced motion, or when turned off. */
export function Effects() {
  const path = usePathname();
  const canvas = useRef<HTMLCanvasElement>(null);
  const bar = useRef<HTMLDivElement>(null);
  const lamp = useRef<HTMLDivElement>(null);
  const layer = useRef<HTMLDivElement>(null);
  const [opening, setOpening] = useState(false);
  const { t } = useApp();

  useEffect(() => {
    const root = document.documentElement;
    const reduce = matchMedia("(prefers-reduced-motion: reduce)");
    const fine = matchMedia("(hover: hover) and (pointer: fine)");
    let stop = () => {};
    const start = () => {
      stop();
      let saved: string | null = null;
      try {
        saved = localStorage.getItem("ggc_effects");
      } catch {}
      const on = saved !== "off" && !reduce.matches;
      root.dataset.effects = on ? "on" : "off";
      stop = on ? run(fine.matches) : () => {};
    };
    const run = (pointer: boolean) => {
      const off = new AbortController();
      const { signal } = off;
      // The first visit of the day opens with light. It never blocks a tap.
      try {
        const today = new Date().toDateString();
        if (localStorage.getItem("ggc_dawn") !== today) {
          localStorage.setItem("ggc_dawn", today);
          setOpening(true);
        }
      } catch {}
      // Slow devices rest the heavy light layers for the rest of the visit.
      let probe = 0;
      const settle = setTimeout(() => {
        let frames = 0;
        const from = performance.now();
        const count = () => {
          const spent = performance.now() - from;
          if (spent < 1500) {
            frames++;
            probe = requestAnimationFrame(count);
          } else if (!document.hidden && frames / (spent / 1000) < 28)
            root.dataset.calm = "";
        };
        if (!document.hidden) probe = requestAnimationFrame(count);
      }, 5000);
      // Sections below the fold rise in once as they are reached.
      const seen = new IntersectionObserver(
        (entries) => {
          for (const e of entries)
            if (e.isIntersecting) {
              (e.target as HTMLElement).dataset.fx = "in";
              seen.unobserve(e.target);
            }
        },
        { rootMargin: "0px 0px -6% 0px" },
      );
      const scan = () => {
        for (const el of document.querySelectorAll<HTMLElement>(REVEAL)) {
          if (el.dataset.fx) continue;
          if (el.getBoundingClientRect().top < innerHeight * 0.94) {
            el.dataset.fx = "in";
            continue;
          }
          el.dataset.fx = "wait";
          const siblings = [...(el.parentElement?.children || [])];
          el.style.setProperty(
            "--fx-delay",
            `${Math.min(siblings.indexOf(el) % 4, 3) * 80}ms`,
          );
          seen.observe(el);
        }
      };
      let queued = 0;
      const changes = new MutationObserver(() => {
        if (!queued)
          queued = requestAnimationFrame(() => {
            queued = 0;
            scan();
          });
      });
      const main = document.getElementById("main");
      if (main) changes.observe(main, { childList: true, subtree: true });
      scan();

      const progress = () => {
        const max = root.scrollHeight - innerHeight;
        if (bar.current)
          bar.current.style.transform = `scaleX(${max > 0 ? Math.min(1, scrollY / max) : 0})`;
      };
      addEventListener("scroll", progress, { passive: true, signal });
      progress();

      // Cards lean toward the pointer and carry a soft light under it.
      let tilted: HTMLElement | null = null;
      const flat = () => {
        tilted?.removeAttribute("data-tilt");
        tilted = null;
      };
      if (pointer) {
        addEventListener(
          "pointermove",
          (e) => {
            if (lamp.current)
              lamp.current.style.transform = `translate(${e.clientX}px, ${e.clientY}px)`;
            const x0 = e.clientX / innerWidth - 0.5;
            const y0 = e.clientY / innerHeight - 0.5;
            root.style.setProperty("--px", x0.toFixed(3));
            root.style.setProperty("--py", y0.toFixed(3));
            const el = (e.target as Element | null)?.closest?.<HTMLElement>(
              TILT,
            );
            if (el !== tilted) flat();
            if (!el) return;
            const r = el.getBoundingClientRect();
            const x = (e.clientX - r.left) / r.width;
            const y = (e.clientY - r.top) / r.height;
            tilted = el;
            el.dataset.tilt = "";
            el.style.setProperty("--rx", `${(0.5 - y) * 7}deg`);
            el.style.setProperty("--ry", `${(x - 0.5) * 9}deg`);
            el.style.setProperty("--mx", `${x * 100}%`);
            el.style.setProperty("--my", `${y * 100}%`);
          },
          { passive: true, signal },
        );
        document.addEventListener("pointerleave", flat, { signal });
      }

      // Press ripple on buttons.
      addEventListener(
        "pointerdown",
        (e) => {
          const el = (e.target as Element | null)?.closest?.<HTMLElement>(
            ".button, .mobile-nav a",
          );
          if (!el) return;
          const r = el.getBoundingClientRect();
          const dot = document.createElement("i");
          dot.className = "fx-ripple";
          dot.style.left = `${e.clientX - r.left}px`;
          dot.style.top = `${e.clientY - r.top}px`;
          dot.addEventListener("animationend", () => dot.remove());
          el.append(dot);
        },
        { passive: true, signal },
      );

      // A burst of light when a reading is recorded; larger when the day ends.
      type Spark = {
        x: number;
        y: number;
        vx: number;
        vy: number;
        life: number;
        size: number;
        color: string;
        lift: number;
      };
      let sparks: Spark[] = [];
      let frame = 0;
      const colors = ["#f6cf7a", "#fff0c4", "#7ed0c6", "#f0b35a", "#ffffff"];
      const draw = () => {
        const c = canvas.current;
        const g = c?.getContext("2d");
        if (!c || !g) return;
        g.clearRect(0, 0, c.width, c.height);
        sparks = sparks.filter((s) => (s.life -= 0.013) > 0);
        for (const s of sparks) {
          s.x += s.vx;
          s.y += s.vy;
          s.vx *= 0.985;
          s.vy = s.vy * 0.985 + s.lift;
          g.globalAlpha = Math.min(1, s.life * 1.6);
          g.fillStyle = s.color;
          g.shadowColor = s.color;
          g.shadowBlur = 10;
          g.beginPath();
          g.arc(s.x, s.y, s.size * s.life, 0, 7);
          g.fill();
        }
        g.globalAlpha = 1;
        frame = sparks.length ? requestAnimationFrame(draw) : 0;
      };
      addEventListener(
        CELEBRATE_EVENT,
        (e) => {
          const c = canvas.current;
          if (!c) return;
          c.width = innerWidth;
          c.height = innerHeight;
          const big = (e as CustomEvent<{ big?: boolean }>).detail?.big;
          for (let i = 0; i < (big ? 130 : 45); i++) {
            const a = -Math.PI / 2 + (Math.random() - 0.5) * (big ? 2.6 : 1.7);
            const v = (big ? 5 : 3.5) + Math.random() * (big ? 9 : 6);
            sparks.push({
              x: innerWidth * (big ? 0.5 : 0.78),
              y: innerHeight - 70,
              vx: Math.cos(a) * v,
              vy: Math.sin(a) * v,
              life: 0.7 + Math.random() * 0.5,
              size: 2 + Math.random() * 4,
              color: colors[i % colors.length],
              lift: 0.045,
            });
          }
          if (big) {
            // Embers rise through a pillar of light when the day is complete.
            for (let i = 0; i < 90; i++)
              sparks.push({
                x: innerWidth * (0.5 + (Math.random() - 0.5) * 0.7),
                y: innerHeight * (0.7 + Math.random() * 0.35),
                vx: (Math.random() - 0.5) * 0.8,
                vy: -1 - Math.random() * 2,
                life: 1.4 + Math.random() * 1.4,
                size: 1 + Math.random() * 2,
                color: colors[i % colors.length],
                lift: -0.03,
              });
            const glory = document.createElement("div");
            glory.className = "fx-glory";
            glory.append(
              document.createElement("i"),
              document.createElement("b"),
            );
            glory.addEventListener("animationend", (end) => {
              if (end.target === glory) glory.remove();
            });
            layer.current?.append(glory);
          }
          if (!frame) frame = requestAnimationFrame(draw);
        },
        { signal },
      );
      return () => {
        off.abort();
        clearTimeout(settle);
        cancelAnimationFrame(probe);
        seen.disconnect();
        changes.disconnect();
        cancelAnimationFrame(queued);
        cancelAnimationFrame(frame);
        flat();
        canvas.current?.getContext("2d")?.clearRect(0, 0, 1e5, 1e5);
        for (const el of document.querySelectorAll<HTMLElement>(
          '[data-fx="wait"]',
        ))
          delete el.dataset.fx;
      };
    };
    start();
    reduce.addEventListener("change", start);
    addEventListener(EFFECTS_EVENT, start);
    return () => {
      stop();
      reduce.removeEventListener("change", start);
      removeEventListener(EFFECTS_EVENT, start);
    };
  }, []);

  return (
    <div className="fx-layer" aria-hidden="true" ref={layer}>
      <div className="fx-lamp" ref={lamp} />
      <div className="fx-progress" ref={bar} />
      <div className="fx-enter" key={path} />
      <canvas ref={canvas} />
      {opening && (
        <div
          className="fx-dawn"
          onAnimationEnd={(e) => {
            if (e.target === e.currentTarget) setOpening(false);
          }}
        >
          <i />
          <b />
          <p>{t("빛이 있으라", "Let there be light")}</p>
        </div>
      )}
    </div>
  );
}

/** Drifting motes and stars over the hero picture. Positions are fixed so the
 *  server and browser render the same markup. */
export function HeroLights() {
  return (
    <div className="hero-lights" aria-hidden="true">
      <b />
      <em className="halo" />
      <em className="comet" />
      {Array.from({ length: 34 }, (_, i) => (
        <i
          key={i}
          className={i % 3 ? "star" : "mote"}
          style={{
            left: `${(i * 37 + 11) % 100}%`,
            top: `${(i * 53 + 7) % 96}%`,
            animationDelay: `${-((i * 7) % 12)}s`,
            animationDuration: `${i % 3 ? 3 + (i % 4) : 11 + (i % 6)}s`,
          }}
        />
      ))}
    </div>
  );
}
