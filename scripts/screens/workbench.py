"""Make a throwaway, local jj repository for the workbench screenshots."""
from datetime import datetime, timedelta
from pathlib import Path
import os
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
root.mkdir()
config = Path(__file__).with_name("jjconfig.toml")
when = datetime.now().astimezone()


def jj(*args, minutes=1):
    date = (when - timedelta(minutes=minutes)).isoformat(timespec='seconds')
    env = dict(os.environ, JJ_CONFIG=str(config), JJ_TIMESTAMP=date, JJ_OP_TIMESTAMP=date,
               GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
    subprocess.run(["jj", "--quiet", *args], cwd=root, env=env, check=True)


def change(parent, text, files, minutes, bookmark=None):
    if parent:
        jj("new", parent, minutes=minutes)
    for name, content in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(content, encoding='utf-8')
    jj("describe", "-m", text, minutes=minutes)
    if bookmark:
        jj("bookmark", "create", bookmark, "-r", "@", minutes=minutes)


# These two edits correspond to the app's offline Publish fixture (#41, #42).
before = {
    "src/diff/header.ts": """import { rowHeight } from "./layout";

export function headerTop(start: number, scrollTop: number) {
  return start * rowHeight - scrollTop;
}

export function fileLabel(path: string, lines: number) {
  const name = path.split("/").pop();
  return `${name} · ${lines} lines`;
}
""",
    "src/diff/layout.ts": """export const rowHeight = 18;

export function visibleRange(top: number, height: number) {
  const first = Math.floor(top / rowHeight);
  const last = Math.ceil((top + height) / rowHeight);
  return { first, last };
}
""",
    "src/diff/viewport.ts": """import { visibleRange } from "./layout";
import type { Row, Viewport } from "./model";

export function visibleRows(rows: Row[], viewport: Viewport) {
  const range = visibleRange(viewport.top, viewport.height);
  return rows.filter((row, index) => {
    return index >= range.first && index < range.last;
  });
}
""",
    "src/render.ts": """import type { Row } from "./diff/model";
import { renderRow } from "./diff/row";

export function render(view: HTMLElement, rows: Row[]) {
  view.replaceChildren(...rows.map(renderRow));
}
""",
    "src/styles/diff.css": """.file-header {
  position: relative;
  border-bottom: 1px solid var(--divider);
}
""",
    "tests/header.test.ts": """import { headerTop } from "../src/diff/header";

test("file headers", () => {
  expect(headerTop(2, 54)).toBe(-18);
});
""",
    "tests/layout.test.ts": """import { visibleRange } from "../src/diff/layout";

test("visible range", () => {
  expect(visibleRange(0, 180)).toEqual({ first: 0, last: 10 });
});
""",
}
after = {
    "src/diff/header.ts": """import { rowHeight } from "./layout";

export function headerTop(start: number, scrollTop: number) {
  const offset = start * rowHeight - scrollTop;
  return Math.max(0, offset);
}

export function fileLabel(path: string, lines: number) {
  const unit = lines === 1 ? "line" : "lines";
  return `${path} · ${lines} ${unit}`;
}
""",
    "src/diff/layout.ts": """export const rowHeight = 18;
const overscan = 8;

export function visibleRange(top: number, height: number) {
  const start = Math.floor(top / rowHeight);
  const end = Math.ceil((top + height) / rowHeight);
  return {
    first: Math.max(0, start - overscan),
    last: end + overscan,
  };
}
""",
    "src/diff/viewport.ts": """import { visibleRange } from "./layout";
import type { Row, Viewport } from "./model";

export function visibleRows(rows: Row[], viewport: Viewport) {
  const { first, last } = visibleRange(
    viewport.top,
    viewport.height,
  );
  return rows.slice(first, last);
}
""",
    "src/render.ts": """import type { Row } from "./diff/model";
import { renderRow } from "./diff/row";
import { visibleRows } from "./diff/viewport";

export function render(view: HTMLElement, rows: Row[]) {
  const { scrollTop: top, clientHeight: height } = view;
  const visible = visibleRows(rows, { top, height });
  view.replaceChildren(...visible.map(renderRow));
}
""",
    "src/styles/diff.css": """.file-header {
  position: sticky;
  top: 0;
  z-index: 1;
  background: var(--surface);
  border-bottom: 1px solid var(--divider);
}
""",
    "tests/header.test.ts": """import { headerTop } from "../src/diff/header";

test("pin the active file header to the top", () => {
  expect(headerTop(2, 54)).toBe(0);
  expect(headerTop(2, 18)).toBe(18);
});
""",
    "tests/layout.test.ts": """import { visibleRange } from "../src/diff/layout";

test("overscan both edges", () => {
  expect(visibleRange(0, 180)).toEqual({ first: 0, last: 18 });
  expect(visibleRange(180, 180)).toEqual({ first: 2, last: 28 });
});
""",
}

jj("git", "init", "--colocate", ".")
change(None, "Render the change graph", before, 7200)
change("@", "Draw lanes for parallel stacks", {"src/graph.ts": "export const laneWidth = 16;\n"}, 6020, "main")

# Parallel branches make the relationship between graph, bookmarks and files visible.
change("main", "Index command names", {"src/search.ts": "export const commands = new Map();\n"}, 4310)
change("@", "Rank fuzzy matches", {"src/rank.ts": "export const penalty = 0.1;\n"}, 2920, "search")
change("main", "Expose the operation log", {"src/log.ts": "export const limit = 100;\n"}, 2820)
change("@", "Group operations by day", {"src/date.ts": "export const day = 86400;\n"}, 1520, "op-log")
change("main", "Cache the syntax tree", {"src/syntax.ts": "export const trees = new Map();\n"}, 1360)
change("@", "Reuse unchanged line tokens", {"src/tokens.ts": "export const tokens = new Map();\n"}, 710)
change("@", "Measure parser throughput", {"bench.ts": "console.time('parse');\n"}, 380, "parser")
change("main", "Remember the active pane", {"src/focus.ts": "export const focus = 'diff';\n"}, 350)
change("@", "Restore tabs on launch", {"src/tabs.ts": "export const tabs = [];\n"}, 223, "tabs")
change("main", "Track the selected file", {"src/files.ts": "export let selected = 0;\n"}, 172)
change("@", "Jump to the next hunk", {"src/keys.ts": "export const nextHunk = ']';\n"}, 93, "keys")
change("main", "Extract the diff row model", {
    "src/diff/model.ts": """export type Row = { text: string };
export type Viewport = { top: number; height: number };
""",
}, 67)
change("@", "Render rows by file", {
    "src/diff/row.ts": """import type { Row } from "./model";

export function renderRow(row: Row) {
  const line = document.createElement("div");
  line.textContent = row.text;
  return line;
}
""",
}, 42)
change("@", "Virtualize multi-file diff rendering", after, 8)
