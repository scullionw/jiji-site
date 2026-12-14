// The palette values live in styles/tokens.css.
export const themes = [
  { id: "midnight", label: "Midnight", scheme: "dark" },
  { id: "graphite", label: "Graphite", scheme: "dark" },
  { id: "abyss", label: "Abyss", scheme: "dark" },
  { id: "moss", label: "Moss", scheme: "dark" },
  { id: "ember", label: "Ember", scheme: "dark" },
  { id: "paper", label: "Paper", scheme: "light" },
  { id: "linen", label: "Linen", scheme: "light" },
  { id: "glacier", label: "Glacier", scheme: "light" },
  { id: "meadow", label: "Meadow", scheme: "light" },
  { id: "dawn", label: "Dawn", scheme: "light" },
] as const;

export const DARK_DEFAULT = "midnight";
export const LIGHT_DEFAULT = "paper";
export const STORAGE_KEY = "jiji-site-theme";
