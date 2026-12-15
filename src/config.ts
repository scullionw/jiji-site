// Stable Mac downloads and the rolling prerelease deliberately use different URLs.
export const VERSION = "0.8.1";
export const GITHUB_URL = "https://github.com/scullionw/jiji";
export const RELEASES_URL = GITHUB_URL + "/releases";
export const ALPHA_URL = RELEASES_URL + "/tag/alpha";
export const MAC_URL = RELEASES_URL + "/latest/download/Jiji_darwin_aarch64.dmg";
export const DOCS_URL = GITHUB_URL + "/blob/main/docs";
export const JJ_URL = "https://github.com/jj-vcs/jj";
export const CHANGELOG_URL = GITHUB_URL + "/blob/main/CHANGELOG.md";
export const LICENSE_URL = GITHUB_URL + "/blob/main/LICENSE";
export const ISSUES_URL = GITHUB_URL + "/issues";

function alpha(file: string) {
  const url = RELEASES_URL + "/download/alpha/" + file;
  return { url, signature: url + ".minisig", checksum: url + ".sha256" };
}

export const WINDOWS = alpha("Jiji_alpha_windows_x86_64.zip");
export const LINUX = [
  { arch: "x86-64", deb: alpha("jiji_alpha_amd64.deb"), archive: alpha("Jiji_alpha_linux_x86_64.tar.gz") },
  { arch: "ARM64", deb: alpha("jiji_alpha_arm64.deb"), archive: alpha("Jiji_alpha_linux_aarch64.tar.gz") },
] as const;

// Polar hosted checkout for the two one-time products. The app's
// registration popover links to the same checkouts and validates the
// resulting key against Polar.
export const SOLO_CHECKOUT_URL =
  "https://buy.polar.sh/polar_cl_5MwwECsz2qK0oUEHHLfeXktj9kSxsjlnRWOA60jKFGl";
export const PERSONAL_CHECKOUT_URL =
  "https://buy.polar.sh/polar_cl_2vELWWSZMb7KoKqDjsILXonFNpeHyS1JtwZxg2ixOUw";

export const SUPPORT_EMAIL = "hello@jijiworkbench.com";

export const PRICING = {
  solo: {
    name: "Solo",
    price: "$15",
    devices: "1 device",
    url: SOLO_CHECKOUT_URL,
  },
  personal: {
    name: "Personal",
    price: "$20",
    devices: "Up to 5 devices",
    url: PERSONAL_CHECKOUT_URL,
  },
} as const;
