// Run with Bun after the static build. --live also checks the release inventory.
import assert from "node:assert/strict";
import { DOCS_URL, GITHUB_URL, VERSION, MAC_URL, LINUX, WINDOWS } from "../src/config.ts";

const links = new Set();
const alphaLinks = [];
const page = await Bun.file("dist/index.html").text();
new HTMLRewriter().on("a[href]", {
  element(node) { links.add(node.getAttribute("href")); },
}).on("#downloads .file a[href]", {
  element(node) {
    const href = node.getAttribute("href");
    if (href.startsWith(GITHUB_URL + "/releases/download/alpha/")) alphaLinks.push(href);
  },
}).transform(page);

const stable = [MAC_URL];
const alphas = [WINDOWS, ...LINUX.flatMap(({ deb, archive }) => [deb, archive])]
  .flatMap(({ url, signature, checksum }) => [url, signature, checksum]);
const downloads = [...links].filter(href => href.startsWith(GITHUB_URL + "/releases/") && href.includes("/download/"));
assert.deepEqual(downloads.sort(), [...stable, ...alphas].sort(), "Missing or unexpected package link");
assert.equal(alphaLinks.length, 15);
for (let i = 0; i < alphaLinks.length; i += 3) {
  const [file, signature, checksum] = alphaLinks.slice(i, i + 3);
  assert.equal(signature, file + ".minisig", "Mismatched signature for " + file);
  assert.equal(checksum, file + ".sha256", "Mismatched checksum for " + file);
}
assert.ok(links.has(DOCS_URL + "/platforms.md#verify-a-download"));
assert.ok(links.has("/jiji-release.pub"));
const publicKey = await Bun.file("dist/jiji-release.pub").text();
// Ed25519 Minisign keys store the eight-byte key ID little-endian after the algorithm.
const keyId = Buffer.from(publicKey.split("\n")[1], "base64").subarray(2, 10).reverse().toString("hex").toUpperCase();
assert.equal(keyId, "368D6BB7A205446E");
assert.ok(page.includes(keyId), "Missing release key ID");
assert.equal(MAC_URL, GITHUB_URL + "/releases/latest/download/Jiji_darwin_aarch64.dmg");
for (const url of alphas) {
  assert.ok(url.startsWith(GITHUB_URL + "/releases/download/alpha/"), "Non-alpha URL: " + url);
}
console.log("Found one regular Mac download, five alpha packages, signatures, checksums and the public key.");

if (process.argv.includes("--live")) {
  const key = await fetch("https://raw.githubusercontent.com" + new URL(GITHUB_URL).pathname + "/main/docs/jiji-release.pub");
  assert.ok(key.ok, "GitHub public key returned " + key.status);
  assert.equal(publicKey, await key.text(), "Public key differs from the app repository");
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
