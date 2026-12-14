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
        (root / name).write_text(content, encoding='utf-8')
    jj("describe", "-m", text, minutes=minutes)
    if bookmark:
        jj("bookmark", "create", bookmark, "-r", "@", minutes=minutes)


readme = """# Metro

Local timetables for the neighbourhood tram.

## Service hours

Every 10 minutes, from 6 am until 10 pm.
"""
hours = '''const FIRST = 6 * 60;
const LAST = 22 * 60;
const INTERVAL = 10;

export function nextDeparture(minute) {
    if (minute < FIRST) return FIRST;
    if (minute > LAST) return null;
    const wait = (minute - FIRST) / INTERVAL;
    return FIRST + Math.ceil(wait) * INTERVAL;
}

export function timeLabel(minute) {
    const hours = Math.floor(minute / 60);
    const minutes = minute % 60;
    return hours + ":" + minutes;
}
'''
tests = '''import assert from "node:assert/strict";
import { nextDeparture } from "./schedule.js";

assert.equal(nextDeparture(0), 360);
assert.equal(nextDeparture(364), 370);
assert.equal(nextDeparture(1440), null);
'''
stops = "stop,platform\nMuseum,3\nLibrary,1\nHarbour,2\n"

cache = "export const offline = new Map();\n"
colors = "[data-line=green] { color: #26805b; }\n[data-line=red] { color: #b83d42; }\n"
transfer = 'export const transfer = ["Market", "Museum"];\n'

jj("git", "init", "--colocate", ".")
change(None, "Map the tram stops", {"README.md": readme, "stops.csv": stops}, 4310, "main")
change("main", "Add weekend service", {"weekend.csv": stops.replace("Library", "Market")}, 1430)
change("@", "Mark transfer stops", {"transfer.js": transfer}, 630, "weekend")
change("main", "Read arrivals offline", {"cache.js": cache}, 520)
change("@", "Expire old arrivals", {"cache.js": cache + "export const ttl = 60_000;\n"}, 232, "offline")
change("main", "Show line colours", {"routes.css": colors}, 119, "map")
change("main", "Calculate the next departure", {"schedule.js": hours}, 102)
change("@", "Test service hours", {"schedule.test.js": tests}, 67)
change("@", "Run trams through midnight", {
    "README.md": readme.replace("10 pm", "midnight"),
    "schedule.js": hours.replace("22 * 60", "24 * 60").replace(
        "+ minutes;", '+ String(minutes).padStart(2, "0");'
    ),
}, 14)
