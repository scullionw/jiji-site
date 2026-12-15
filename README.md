# Jiji website

[jijiworkbench.com](https://jijiworkbench.com) is the static Astro site for
[Jiji](https://github.com/scullionw/jiji). The workbench tour, interactive landing plans,
download links and FAQ work without JavaScript. The theme switcher stores
only the chosen theme in the browser. All screenshots are served locally.

## Development

```sh
bun install --frozen-lockfile
bun run dev
bun run build
bun run check:downloads
bun run preview
```

Cloudflare Pages builds `main` with `bun run build` and serves `dist/`.
Pushing to `main` deploys the site. Cloudflare adds Web Analytics and
email protection to browser requests. Check the live page with and
without JavaScript after changing the FAQ or the contact links.

## Updating the download links

- Set `VERSION` in [src/config.ts](src/config.ts) to the latest regular
  macOS release. The signed Apple Silicon DMG follows GitHub's latest
  release, as does the version link in the header.
- Windows and Linux are alpha only. All five packages, their Minisign
  signatures and their SHA-256 files use the rolling `alpha` tag. Their names match
  [the packaging script](https://github.com/scullionw/jiji/blob/main/scripts/package-alpha.py).
  Wait for the alpha to publish before adding any new links.
- Run `bun run check:downloads --live` after building to compare the rendered
  links with the two public GitHub releases. It checks the key ID on the
  page and compares `public/jiji-release.pub` with the app repository.
  It fetches release metadata and the public key without downloading binaries.
- Keep the regular Mac features, network defaults and platform requirements
  distinct from the alpha. Check them against the tagged README and the
  [alpha install notes](https://github.com/scullionw/jiji/blob/main/docs/platforms.md).

The ten palettes in [tokens.css](src/styles/tokens.css) and the names in
[themes.ts](src/themes.ts) come from `crates/jiji-desktop/src/theme.rs`.
The [screenshot instructions](scripts/screens/README.md) cover the seven-file
diff, split, PR landing states, social card and older jj project captures.
