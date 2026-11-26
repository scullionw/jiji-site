# Screenshots

The images in `public/screens/`, the window in `public/og.png`, and
`docs/images/workbench-{dark,light}.png` in the app repo all come from one
pair of captures of the real app. The app runs headless (its window is never
shown), so this can be done while you work.

From the app repo, build the headless app once:

```bash
cargo build -p jiji-desktop --features headless
```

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
swift $HERE/og.swift public/og.png $W/site-dark.png $W/og.png
```

`site-*.png` go to `public/screens/workbench-*.png`, `readme-*.png` to the
app repo's `docs/images/workbench-*.png`, and `og.png` to `public/og.png`.

- `demo.py` writes small real edits to jj's source as "Sam Rivera" and ages
  them with `JJ_TIMESTAMP`. Its anchors are lines of jj's source, so one may
  need updating when jj moves on; the script says which.
- A headless window has no title bar controls, so `frame.swift` draws the
  three where the app places them, and adds the corners and shadow to the
  README copy.
- Keep the Operations view out of screenshots taken on a real repository: jj
  records the user and host name on every operation. `jjconfig.toml` sets
  both for the demo clone.
