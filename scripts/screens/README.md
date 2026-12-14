# Workbench captures

## Website tour

On macOS, use the Jiji checkout, Git, jj, Python 3, Node and the site's
installed dependencies. Build from the Jiji checkout, then run the capture
from the site root. Use absolute paths.

```sh
APP=/path/to/jiji
cargo build --manifest-path "$APP/Cargo.toml" --locked -p jiji-desktop --features headless
OUT="$(mktemp -d)"
python3 scripts/screens/capture.py "$APP/target/debug/jiji-desktop" "$OUT"
```

Inspect the six WebP files in `$OUT`. They should show a mixed schedule
and formatting diff, just the formatting hunk checked for a split, and
that hunk marked reviewed in the new parent. Then refresh the page assets
and generate the 1200 × 630 link preview.

```sh
cp "$OUT"/*.webp public/screens/
swift scripts/screens/og.swift public/og.png
bun run build
```

[metro.py](metro.py) creates a temporary local Git and jj repository with
a fictional author. [capture.py](capture.py) drives a separate copy for
each color scheme. It uses the real GPUI event loop, an isolated profile,
offline mode and the headless renderer. It checks the resulting parent
description and encodes each 2× capture losslessly with Sharp. If the
layout changes, update the coordinates in the capture program.

## App README screenshots

The earlier captures of jj itself still appear in `docs/images/` in
the app repository and at the original `/screens/workbench-*.png` URLs.
To reproduce them, start with the same headless binary.

Then, with `HERE` this directory, `APP` the app repo and `W` an empty
scratch directory:

```bash
export JJ_CONFIG=$HERE/jjconfig.toml        # a made-up author, not you

# A clone of jj with nothing but trunk, then five demo workstreams on it.
jj git clone --colocate https://github.com/jj-vcs/jj $W/jj
jj -R $W/jj bookmark forget --include-remotes '~main'
jj -R $W/jj abandon --ignore-immutable '~::(trunk() | tags() | @)'
python3 $HERE/demo.py $W/jj $JJ_CONFIG

# One capture per scheme: the featured change selected, 1440×898 points.
for mode in light dark; do
  mkdir -p $W/data-$mode
  echo "{\"theme\": {\"mode\": \"$mode\", \"dark\": \"midnight\", \"light\": \"paper\"}}" \
    > $W/data-$mode/prefs.json
  JIJI_DATA_DIR=$W/data-$mode JIJI_OFFLINE=1 JIJI_HEADLESS=1 JIJI_OPEN=$W/jj \
  JIJI_SCRIPT="resize=1440,898;wait=5000;click=300,174;wait=2500;move=900,880;wait=300;shot=$W/raw-$mode.png;quit" \
    $APP/target/debug/jiji-desktop
  swift $HERE/frame.swift $W/raw-$mode.png $W/site-$mode.png $W/readme-$mode.png $mode
done
```

`site-*.png` go to `public/screens/workbench-*.png`, `readme-*.png` to the
app repo's `docs/images/workbench-*.png`.

- `demo.py` writes small real edits to jj's source as "Sam Rivera" and ages
  them with `JJ_TIMESTAMP`. Its anchors are lines of jj's source, so one may
  need updating when jj moves on; the script says which.
- A headless window has no title bar controls, so `frame.swift` draws the
  three where the app places them, and adds the corners and shadow to the
  README copy.
- Keep the Operations view out of screenshots taken on a real repository: jj
  records the user and host name on every operation. `jjconfig.toml` sets
  both for the demo clone.
