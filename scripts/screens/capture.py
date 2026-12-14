"""Capture the three tour steps in both schemes with the real app on macOS."""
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

# These are GPUI input events in points. Capture the initial state, split
# the second hunk into a parent, then review it in the resulting stack.
program = ";".join([
    "resize=1200,656", "wait-for=Run trams through midnight", "move=870,628", "wait=900",
    "shot=graph.png", "click=245,88", "key=x", "wait=400", "click=628,198",
    "type=Pad single-digit minutes", "scroll=780,505,0,-510", "move=270,565", "wait=600",
    "click=466,502", "move=196,580", "wait=600", "shot=split.png", "click=1122,296",
    "move=195,560", "wait=2000", "key=cmd-shift-r", "wait=500", "click=1101,146",
    "click=497,174", "move=190,560", "wait=600", "shot=review.png", "quit",
])
encode = """
const sharp = require("sharp");
const [input, output] = process.argv.slice(1);
sharp(input).webp({ lossless: true }).toFile(output).then(({width, height}) => {
  if (width !== 2400 || height !== 1312) throw Error("Expected a 2x capture");
});
"""

env = {k: v for k, v in os.environ.items() if not k.startswith(("JIJI_", "JJ_", "GIT_"))}
env.update(JJ_CONFIG=str(here / "jjconfig.toml"), JIJI_OFFLINE="1", JIJI_HEADLESS="1")
with tempfile.TemporaryDirectory(prefix="jiji-tour-") as scratch:
    work = Path(scratch).resolve()
    subprocess.run([sys.executable, here / "metro.py", work / "metro"], env=env, check=True)
    for mode in ("light", "dark"):
        run = work / mode
        repo = run / "metro"
        profile = run / "profile"
        profile.mkdir(parents=True)
        shutil.copytree(work / "metro", repo)
        prefs = {"theme": {"mode": mode, "dark": "midnight", "light": "paper"},
                 "pane.graph": 410, "diff.font_size": 14}
        (profile / "prefs.json").write_text(json.dumps(prefs))
        subprocess.run([binary], cwd=run, check=True, timeout=90,
                       env=dict(env, JIJI_OPEN_PATH=str(repo), JIJI_DATA_DIR=str(profile),
                                JIJI_SCRIPT=program))
        parent = subprocess.check_output(
            ["jj", "log", "--no-graph", "-r", "@-", "-T", "description.first_line()"],
            env=env, cwd=repo, text=True,
        )
        if parent.strip() != "Pad single-digit minutes":
            raise RuntimeError("The app did not split the expected hunk. Check the input coordinates.")
        for step in ("graph", "split", "review"):
            subprocess.run(["node", "-e", encode, run / (step + ".png"), out / f"{step}-{mode}.webp"],
                           cwd=site, check=True)
