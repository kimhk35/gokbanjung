const cloud =
  "M0 40c0-14 12-22 26-20 6-16 34-22 48-6 14-10 36-4 38 12 16-2 28 6 28 16 0 8-8 12-18 12H18C8 54 0 50 0 40Z";

/** Dawn over layered hills, behind every page. Decorative, drawn in code. */
export function SceneBackground() {
  return (
    <div className="scene" aria-hidden="true">
      <i className="scene-sun" />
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
    </div>
  );
}
