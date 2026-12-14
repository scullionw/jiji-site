// Run with Bun after the static build. --live also checks the release inventory.
import assert from "node:assert/strict";
import { GITHUB_URL, VERSION, MAC_URL, LINUX, WINDOWS } from "../src/config.ts";

const links = new Set();
const page = await Bun.file("dist/index.html").text();
new HTMLRewriter().on("a[href]", {
  element(node) { links.add(node.getAttribute("href")); },
}).transform(page);

const stable = [MAC_URL];
const alphas = [WINDOWS, ...LINUX.flatMap(({ deb, archive }) => [deb, archive])]
  .flatMap(({ url, checksum }) => [url, checksum]);
const downloads = [...links].filter(href => href.startsWith(GITHUB_URL + "/releases/") && href.includes("/download/"));
assert.deepEqual(downloads.sort(), [...stable, ...alphas].sort(), "Missing or unexpected package link");
assert.equal(alphas.length, 10);
assert.equal(MAC_URL, GITHUB_URL + "/releases/latest/download/Jiji_darwin_aarch64.dmg");
for (const url of alphas) {
  assert.ok(url.startsWith(GITHUB_URL + "/releases/download/alpha/"), "Non-alpha URL: " + url);
}
console.log("Found one regular Mac download, five alpha packages and five checksums.");

if (process.argv.includes("--live")) {
  const api = "https://api.github.com/repos" + new URL(GITHUB_URL).pathname + "/releases/";
  for (const [endpoint, urls] of [["latest", stable], ["tags/alpha", alphas]]) {
    const response = await fetch(api + endpoint, { headers: { "User-Agent": "jiji-site" } });
    assert.ok(response.ok, "GitHub " + endpoint + " returned " + response.status);
    const release = await response.json();
    assert.equal(release.draft, false);
    assert.equal(release.prerelease, endpoint === "tags/alpha");
    assert.equal(release.tag_name, release.prerelease ? "alpha" : "app-v" + VERSION);
    for (const url of urls) {
      const name = url.split("/").pop();
      const asset = release.assets.find(asset => asset.name === name);
      assert.ok(asset?.state === "uploaded" && asset.size > 0, "Missing release file: " + name);
    }
    console.log(release.name, "published,", urls.length, "links verified");
  }
}
