(() => {
  "use strict";
  const root = document.querySelector("[data-disktrawler]");
  if (!root) return;
  const repo = "https://github.com/StefanNaven/DiskTrawler";
  const required = ["DiskTrawler-windows-x64.zip", "DiskTrawler.exe", "SHA256SUMS.txt"];
  const status = root.querySelector("[data-release-status]");
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 8000);
  fetch("https://api.github.com/repos/StefanNaven/DiskTrawler/releases?per_page=100", {
    signal: controller.signal,
    headers: { Accept: "application/vnd.github+json" },
    cache: "no-cache"
  })
    .then(response => {
      if (!response.ok) throw new Error("Release lookup failed");
      return response.json();
    })
    .then(releases => {
      if (!Array.isArray(releases)) throw new Error("Invalid release list");
      const complete = releases.filter(release =>
        !release.draft && release.published_at &&
        /^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/.test(release.tag_name) &&
        required.every(name => Array.isArray(release.assets) && release.assets.some(asset =>
          asset.name === name && asset.state === "uploaded" && asset.size > 0))
      );
      complete.sort((a, b) => {
        const av = a.tag_name.slice(1).split(".").map(Number);
        const bv = b.tag_name.slice(1).split(".").map(Number);
        for (let i = 0; i < 3; i++) { if (av[i] !== bv[i]) return bv[i] - av[i]; }
        return 0;
      });
      const release = complete[0];
      if (!release) throw new Error("No complete release");
      const version = release.tag_name.slice(1);
      const base = repo + "/releases/download/" + release.tag_name + "/";
      root.querySelector("[data-release-zip]").href = base + required[0];
      root.querySelector("[data-release-exe]").href = base + required[1];
      root.querySelector("[data-release-checksums]").href = base + required[2];
      root.querySelector("[data-release-notes]").href = repo + "/releases/tag/" + release.tag_name;
      root.querySelector("[data-release-badge]").textContent =
        (release.prerelease ? "FÖRHANDSVERSION" : "VERSION") + " · " + version;
      root.querySelector("[data-release-version]").textContent = version;
      root.querySelector("[data-release-kind]").textContent = release.prerelease
        ? "Det här är en förhandsversion för utvärdering." : "Publicerad version för Windows.";
      status.textContent = "Senaste tillgängliga versionen. Nedladdningen hämtas från GitHub.";
    })
    .catch(() => {
      status.textContent = "Kunde inte kontrollera senaste versionen. Knapparna hämtar den tidigare verifierade versionen 0.1.0. Se alla versioner på GitHub för nyare utgåvor.";
    })
    .finally(() => clearTimeout(timeout));
})();
