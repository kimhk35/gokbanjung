export const EFFECTS_EVENT = "ggc:effects";
export const CELEBRATE_EVENT = "ggc:celebrate";
export const celebrate = (big = false) =>
  dispatchEvent(new CustomEvent(CELEBRATE_EVENT, { detail: { big } }));
