"""Capture the workbench and PR landing plan in both schemes on macOS."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
site = here.parents[1]
binary = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)

# GPUI input coordinates are window points. Switch from side-by-side to
# unified, then select one deletion and two additions in the same hunk.
title = "Sticky file headers in the diff surface"
workbench = ";".join([
    "resize=1600,950", "wait-for=Virtualize multi-file diff rendering", "wait=1100",
    "shot=graph.png", "click=1544,85", "click=277,89", "key=x", "wait=400",
    "click=660,195", f"type={title}", "click=465,394", "click=465,412", "click=465,430",
    "move=70,970", "wait=750", "shot=split.png", "key=cmd-enter", "wait=1500", "quit",
])
# Publish uses Jiji's offline forge fixture for the two PRs and their checks.
states = [
    ("ready", "land", "Ready to land"),
    ("waiting", "waiting", "Waiting on GitHub"),
    ("failing", "blocked", "Not ready to land"),
]


def landing(state, name, verdict):
    # A failing check adds one line above the two PRs. Expand both rows.
    offset = 20 if state == "failing" else 0
    return ";".join([
        "resize=1600,950", "wait-for=Workstreams", "key=cmd-3", f"wait-for={verdict}",
        "wait=500", f"click=493,{322 + offset}", f"click=545,{259 + offset}",
        "move=70,970", "wait=500", f"shot={name}.png", "quit",
    ])


encode = """
const sharp = require("sharp");
const [input, output] = process.argv.slice(1);
sharp(input).webp({ lossless: true }).toFile(output).then(({width, height}) => {
  if (width !== 3200 || height !== 1900) throw Error("Expected a 2x capture");
});
"""

env = {k: v for k, v in os.environ.items() if not k.startswith(("JIJI_", "JJ_", "GIT_"))}
env.update(JJ_CONFIG=str(here / "jjconfig.toml"), JIJI_OFFLINE="1", JIJI_HEADLESS="1")


def capture(run, mode, program, **options):
    profile = run / "profile"
    profile.mkdir()
    prefs = {"theme": {"mode": mode, "dark": "midnight", "light": "paper"},
             "pane.graph": 408, "diff.layout": "split", "diff.font_size": 12}
    (profile / "prefs.json").write_text(json.dumps(prefs))
    subprocess.run([binary], cwd=run, check=True, timeout=90,
                   env=dict(env, JIJI_DATA_DIR=str(profile), JIJI_SCRIPT=program, **options))


with tempfile.TemporaryDirectory(prefix="jiji-tour-") as scratch:
    work = Path(scratch).resolve()
    subprocess.run([sys.executable, here / "workbench.py", work / "workbench"], env=env, check=True)
    for mode in ("light", "dark"):
        run = work / mode
        repo = run / "workbench"
        shutil.copytree(work / "workbench", repo)
        capture(run, mode, workbench, JIJI_OPEN_PATH=str(repo))
        parent = subprocess.check_output(
            ["jj", "log", "--no-graph", "-r", "@-", "-T", "description.first_line()"],
            env=env, cwd=repo, text=True,
        )
        patch = subprocess.check_output(
            ["jj", "diff", "--git", "-r", "@-"], env=env, cwd=repo, text=True,
        )
        if parent.strip() != title or "+  return Math.max(0, offset);" not in patch or "+  const unit" in patch:
            raise RuntimeError("Expected just the sticky header fix. Check the input coordinates.")

        shots = [run / "graph.png", run / "split.png"]
        for state, name, verdict in states:
            # The mock backend requires JIJI_OPEN, and only a .jj directory.
            mock = run / state
            (mock / "workbench" / ".jj").mkdir(parents=True)
            capture(mock, mode, landing(state, name, verdict), JIJI_OPEN=str(mock / "workbench"),
                    JIJI_MOCK_BACKEND="1", JIJI_MOCK_FORGE=state)
            shots.append(mock / f"{name}.png")

        for shot in shots:
            subprocess.run(["node", "-e", encode, shot, out / f"{shot.stem}-{mode}.webp"],
                           cwd=site, check=True)
