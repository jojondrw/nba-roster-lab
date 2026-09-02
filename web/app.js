// Foto cutout transparan dari CDN NBA (pakai id NBA)
const NBA_PHOTO = (id) => `https://cdn.nba.com/headshots/nba/latest/1040x760/${id}.png`;

// Siluet cadangan kalau pemain tidak punya id NBA
const FALLBACK =
  "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='210' height='210'%3E%3Ccircle cx='105' cy='82' r='42' fill='%23ffffff' opacity='.35'/%3E%3Crect x='45' y='130' width='120' height='100' rx='46' fill='%23ffffff' opacity='.35'/%3E%3C/svg%3E";

const photo = (rec) => (rec.nba_id ? NBA_PHOTO(rec.nba_id) : FALLBACK);

// warna + nama tiap tim untuk banner
const TEAMS = {
  ATL: ["Atlanta Hawks", "#C8102E", "#FDB927"], BOS: ["Boston Celtics", "#007A33", "#BA9653"],
  BRK: ["Brooklyn Nets", "#1a1a1a", "#ffffff"], CHO: ["Charlotte Hornets", "#1D1160", "#00788C"],
  CHA: ["Charlotte Bobcats", "#1D1160", "#F26532"], CHI: ["Chicago Bulls", "#CE1141", "#1a1a1a"],
  CLE: ["Cleveland Cavaliers", "#6F263D", "#FFB81C"], DAL: ["Dallas Mavericks", "#002B5E", "#0053BC"],
  DEN: ["Denver Nuggets", "#0E2240", "#FEC524"], DET: ["Detroit Pistons", "#C8102E", "#1D42BA"],
  GSW: ["Golden State Warriors", "#1D428A", "#FFC72C"], HOU: ["Houston Rockets", "#CE1141", "#C4CED4"],
  IND: ["Indiana Pacers", "#002D62", "#FDBB30"], LAC: ["LA Clippers", "#C8102E", "#1D428A"],
  LAL: ["Los Angeles Lakers", "#552583", "#FDB927"], MEM: ["Memphis Grizzlies", "#12173F", "#5D76A9"],
  MIA: ["Miami Heat", "#98002E", "#F9A01B"], MIL: ["Milwaukee Bucks", "#00471B", "#EEE1C6"],
  MIN: ["Minnesota Timberwolves", "#0C2340", "#78BE20"], NOP: ["New Orleans Pelicans", "#0C2340", "#C8102E"],
  NYK: ["New York Knicks", "#006BB6", "#F58426"], OKC: ["Oklahoma City Thunder", "#007AC1", "#EF3B24"],
  ORL: ["Orlando Magic", "#0077C0", "#C4CED4"], PHI: ["Philadelphia 76ers", "#006BB6", "#ED174C"],
  PHO: ["Phoenix Suns", "#1D1160", "#E56020"], POR: ["Portland Trail Blazers", "#E03A3E", "#1a1a1a"],
  SAC: ["Sacramento Kings", "#5A2D81", "#63727A"], SAS: ["San Antonio Spurs", "#1a1a1a", "#C4CED4"],
  TOR: ["Toronto Raptors", "#CE1141", "#1a1a1a"], UTA: ["Utah Jazz", "#002B5C", "#F9A01B"],
  WAS: ["Washington Wizards", "#002B5C", "#E31837"], SEA: ["Seattle SuperSonics", "#00653A", "#FFC200"],
  NJN: ["New Jersey Nets", "#002A60", "#CD1041"], VAN: ["Vancouver Grizzlies", "#00B2A9", "#E43C40"],
};
const teamInfo = (abbr) => {
  const t = TEAMS[abbr];
  return t
    ? { name: t[0], color: t[1], color2: t[2] }
    : { name: abbr, color: "#2a3242", color2: "#94a2b8" };
};

// id tim NBA untuk logo (abbrev BBRef -> id NBA)
const LOGO_ID = {
  ATL: 1610612737, BOS: 1610612738, BRK: 1610612751, CHO: 1610612766,
  CHI: 1610612741, CLE: 1610612739, DAL: 1610612742, DEN: 1610612743,
  DET: 1610612765, GSW: 1610612744, HOU: 1610612745, IND: 1610612754,
  LAC: 1610612746, LAL: 1610612747, MEM: 1610612763, MIA: 1610612748,
  MIL: 1610612749, MIN: 1610612750, NOP: 1610612740, NYK: 1610612752,
  OKC: 1610612760, ORL: 1610612753, PHI: 1610612755, PHO: 1610612756,
  POR: 1610612757, SAC: 1610612758, SAS: 1610612759, TOR: 1610612761,
  UTA: 1610612762, WAS: 1610612764,
};
const teamLogo = (abbr) =>
  LOGO_ID[abbr] ? `https://cdn.nba.com/logos/nba/${LOGO_ID[abbr]}/global/L/logo.svg` : null;

let byName = {};
let allNames = [];

const searchEl = document.getElementById("search");
const sugEl = document.getElementById("suggestions");

// 1. Ambil data JSON, simpan per nama
fetch("data/players.json")
  .then((r) => r.json())
  .then((players) => {
    players.forEach((p) => (byName[p.player] = p));
    allNames = players.map((p) => p.player).sort();
    showEmpty();
  });

// 2. Saat mengetik, tampilkan saran yang cocok (maksimal 8)
searchEl.addEventListener("input", () => {
  const q = searchEl.value.trim().toLowerCase();
  if (!q) return closeSuggestions();
  const hits = allNames.filter((n) => n.toLowerCase().includes(q)).slice(0, 8);
  if (hits.length === 0) return closeSuggestions();
  sugEl.innerHTML = hits
    .map((n) => {
      const p = byName[n];
      return `<div class="suggestion" data-name="${n}"><span>${n}</span><span class="s-team">${p.team} &middot; ${p.pos}</span></div>`;
    })
    .join("");
  sugEl.classList.add("open");
});

// 3. Pilih pemain dari saran, render kartunya
sugEl.addEventListener("click", (e) => {
  const item = e.target.closest(".suggestion");
  if (!item) return;
  searchEl.value = item.dataset.name;
  closeSuggestions();
  render(byName[item.dataset.name]);
});

document.addEventListener("click", (e) => {
  if (!e.target.closest(".search")) closeSuggestions();
});

function closeSuggestions() {
  sugEl.classList.remove("open");
}

function stat(label, value) {
  return `<div class="stat"><div class="label">${label}</div><div class="value" data-target="${value}">0</div></div>`;
}

// animasi angka stat naik dari 0 ke nilainya
function animateStats() {
  document.querySelectorAll(".stat .value").forEach((el) => {
    const raw = el.dataset.target;
    const target = parseFloat(raw);
    const dec = (String(raw).split(".")[1] || "").length;
    const t0 = performance.now();
    const dur = 700;
    function tick(t) {
      const k = Math.min((t - t0) / dur, 1);
      const eased = 1 - Math.pow(1 - k, 3);
      el.textContent = (target * eased).toFixed(dec);
      if (k < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
}

function twinCard(t) {
  const src = t.nba_id ? NBA_PHOTO(t.nba_id) : FALLBACK;
  return `
    <div class="twin">
      <img src="${src}" alt="" onerror="this.src='${FALLBACK}'" />
      <div class="name">${t.player}</div>
      <div class="sub">${t.archetype} &middot; ${t.season}</div>
      <div class="sim">${t.sim}% match</div>
    </div>`;
}

// 4. Susun kartu pemain gaya NBA (banner warna tim + foto) + twins
function render(p) {
  const team = teamInfo(p.team);
  const secondary = p.secondary
    ? `<span class="badge secondary">${p.secondary}</span>`
    : "";

  document.getElementById("card").innerHTML = `
    <div class="player-card">
      <div class="banner" style="--team:${team.color}; --team2:${team.color2}">
        <span class="abbr-mark">${p.team}</span>
        <i class="stripe s1"></i><i class="stripe s2"></i>
        <i class="spotlight"></i>
        <img class="cutout" src="${photo(p)}" alt="" onerror="this.src='${FALLBACK}'" />
        <div class="banner-text">
          <p class="team-line">${team.name} &middot; ${p.pos} &middot; ${p.season}</p>
          <h2>${p.player}</h2>
          <div class="badges"><span class="badge">${p.archetype}</span>${secondary}</div>
        </div>
        ${teamLogo(p.team) ? `<img class="team-logo" src="${teamLogo(p.team)}" alt="" />` : ""}
      </div>
      <div class="stats">
        ${stat("PTS", p.pts)}${stat("3PA rate", p.x3par)}${stat("Usage", p.usg)}${stat("Win Shares", p.ws)}
      </div>
    </div>`;
  animateStats();

  document.getElementById("twins").innerHTML = `
    <h3 class="section-title">Statistical twins</h3>
    <div class="twins-grid">${p.twins.map(twinCard).join("")}</div>`;
}

function showEmpty() {
  document.getElementById("card").innerHTML =
    `<div class="empty">Search for a player to see their archetype and closest matches.</div>`;
}

// ---- Ticker (share archetype musim terakhir + arah 5 musim) ----
fetch("data/trends.json")
  .then((r) => r.json())
  .then((d) => {
    const last = d.seasons.length - 1;
    const items = Object.keys(d.archetypes)
      .map((a) => {
        const now = d.archetypes[a][last];
        const before = d.archetypes[a][Math.max(0, last - 5)];
        const up = now >= before;
        return `<span class="tick"><b>${a}</b> ${now}% <i class="${up ? "up" : "down"}">${up ? "&#9650;" : "&#9660;"}</i></span>`;
      })
      .join("");
    document.getElementById("ticker").innerHTML = items + items;
  });

// ---- Navigasi antar view ----
document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("view-" + btn.dataset.view).classList.add("active");
    if (btn.dataset.view === "trends") drawTrends();
  });
});

// ---- Team Doctor ----
let doctor = {};
let docMode = "missing";
const teamSel = document.getElementById("doc-team");
const seasonSel = document.getElementById("doc-season");

fetch("data/teamdoctor.json")
  .then((r) => r.json())
  .then((d) => {
    doctor = d;
    const teams = {};
    Object.keys(d).forEach((k) => {
      const [s, t] = k.split("|");
      (teams[t] = teams[t] || { name: d[k].team_name, seasons: [] }).seasons.push(+s);
    });
    window._docTeams = teams;
    Object.keys(teams)
      .sort((a, b) => teams[a].name.localeCompare(teams[b].name))
      .forEach((t) => teamSel.add(new Option(teams[t].name, t)));
    fillSeasons();
  });

function fillSeasons() {
  const seasons = window._docTeams[teamSel.value].seasons.sort((a, b) => b - a);
  seasonSel.innerHTML = "";
  seasons.forEach((s) => seasonSel.add(new Option(s, s)));
  renderDoctor();
}

teamSel.addEventListener("change", fillSeasons);
seasonSel.addEventListener("change", renderDoctor);
document.querySelectorAll(".mode-btn").forEach((b) =>
  b.addEventListener("click", () => {
    document.querySelectorAll(".mode-btn").forEach((x) => x.classList.remove("active"));
    b.classList.add("active");
    docMode = b.dataset.mode;
    renderDoctor();
  })
);

function recPlayers(players) {
  return players
    .map((p) => {
      const src = p.nba_id ? NBA_PHOTO(p.nba_id) : FALLBACK;
      const sub = p.team ? `${p.team} &middot; ${p.ws} WS` : `${p.ws} WS`;
      return `<div class="rec"><img src="${src}" alt="" onerror="this.src='${FALLBACK}'" />
        <div class="rec-name">${p.player}</div><div class="rec-sub">${sub}</div></div>`;
    })
    .join("");
}

function renderDoctor() {
  const e = doctor[`${seasonSel.value}|${teamSel.value}`];
  if (!e) return;
  const rows = e.composition
    .map((c) => `<tr><td>${c.archetype}</td><td>${c.team}%</td><td>${c.winning}%</td>
      <td class="${c.gap < 0 ? "neg" : "pos"}">${c.gap > 0 ? "+" : ""}${c.gap}</td></tr>`)
    .join("");

  const list = docMode === "missing" ? e.missing : e.upgrade;
  const label = docMode === "missing" ? "gap" : "headroom";
  let recs;
  if (list.length === 0) {
    recs = `<p class="empty">${docMode === "missing"
      ? "No significant gaps versus winning teams."
      : "Every position is already near elite level."}</p>`;
  } else {
    recs = list
      .map((m) => `<div class="rec-group"><h4>${m.archetype}
        <span>(${label} ${docMode === "missing" ? m.gap : m.headroom})</span></h4>
        <div class="rec-row">${recPlayers(m.players)}</div></div>`)
      .join("");
  }

  const rosterHtml = e.roster
    .map((p) => {
      const src = p.nba_id ? NBA_PHOTO(p.nba_id) : FALLBACK;
      return `<div class="rp"><img src="${src}" alt="" onerror="this.src='${FALLBACK}'" />
        <div class="rp-name">${p.player}</div>
        <div class="rp-sub">${p.pos} &middot; ${p.archetype}</div>
        <div class="rp-ws">${p.ws} WS</div></div>`;
    })
    .join("");

  document.getElementById("doctor-result").innerHTML = `
    <h3 class="section-title">${e.team_name} roster</h3>
    <div class="roster-grid">${rosterHtml}</div>
    <div class="doctor-grid">
      <div class="comp-card">
        <table class="comp-table">
          <thead><tr><th>Archetype</th><th>Team</th><th>Winning</th><th>Gap</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
      <div class="rec-card">${recs}</div>
    </div>`;
}

// ---- Roster Builder ----
const RB_ALLOW = {
  PG: ["PG", "SG"], SG: ["PG", "SG", "SF"], SF: ["SG", "SF", "PF"],
  PF: ["SF", "PF", "C"], C: ["PF", "C"],
};
let rb = { benchmark: {}, players: [] };
let rbByName = {};
let bench = [];

let slotPick = { PG: null, SG: null, SF: null, PF: null, C: null };

fetch("data/rosterbuilder.json")
  .then((r) => r.json())
  .then((d) => {
    rb = d;
    d.players.forEach((p) => (rbByName[p.player] = p));
    initPickers();
    updateCount();
  });

// Picker pencarian: tanpa ketikan tampilkan pemain terbaik (urut WS),
// pemain yang sudah dipilih hilang dari semua daftar
function initPickers() {
  document.querySelectorAll("#view-builder .picker").forEach((picker) => {
    const slot = picker.dataset.slot;
    const input = picker.querySelector("input");
    const drop = picker.querySelector(".picker-drop");
    const xBtn = picker.querySelector(".pick-x");

    function eligible(q) {
      const allow = RB_ALLOW[slot];
      const taken = new Set(rosterNames());
      let list = rb.players.filter(
        (p) => !taken.has(p.player) && (!allow || allow.includes(p.pos)));
      if (q) list = list.filter((p) => p.player.toLowerCase().includes(q));
      else list = [...list].sort((a, b) => b.ws - a.ws);
      return list.slice(0, 9);
    }

    function openDrop() {
      if (slot !== "BN" && slotPick[slot] && input.value === slotPick[slot]) return;
      const hits = eligible(input.value.trim().toLowerCase());
      drop.innerHTML = hits.length
        ? hits.map((p) => `<div class="pick-row" data-name="${p.player}">
            <span class="pr-name">${p.player}</span>
            <span class="pr-ws">${p.ws} WS</span>
            <span class="pr-meta">${p.pos} &middot; ${p.archetype}</span></div>`).join("")
        : `<div class="pick-none">No match</div>`;
      drop.classList.add("open");
    }

    input.addEventListener("focus", openDrop);
    input.addEventListener("input", () => {
      // mengetik ulang membatalkan pilihan slot ini
      if (slot !== "BN" && slotPick[slot] && input.value !== slotPick[slot]) {
        slotPick[slot] = null;
        picker.classList.remove("filled");
        updateCount();
      }
      openDrop();
    });
    // mousedown supaya pilihan masuk sebelum input kehilangan fokus
    drop.addEventListener("mousedown", (e) => {
      const row = e.target.closest(".pick-row");
      if (!row) return;
      const name = row.dataset.name;
      if (slot === "BN") {
        if (rosterNames().length < 15) bench.push(name);
        input.value = "";
        renderBenchChips();
      } else {
        slotPick[slot] = name;
        input.value = name;
        picker.classList.add("filled");
      }
      drop.classList.remove("open");
      updateCount();
    });
    if (xBtn) xBtn.addEventListener("click", () => {
      slotPick[slot] = null;
      input.value = "";
      picker.classList.remove("filled");
      updateCount();
    });
    document.addEventListener("click", (e) => {
      if (!picker.contains(e.target)) drop.classList.remove("open");
    });
  });
}

function starterEntries() {
  return Object.entries(slotPick).filter(([, n]) => n);
}
function rosterNames() {
  return [...new Set([...starterEntries().map(([, n]) => n), ...bench])];
}
function updateCount() {
  document.getElementById("roster-count").textContent =
    `${rosterNames().length} of 15 players selected`;
  renderBuiltRoster();
}

// tampilkan roster yang sedang dirakit (starter + bench) dengan foto
function renderBuiltRoster() {
  const out = document.getElementById("built-roster");
  const starters = starterEntries().map(([slot, name]) => ({ slot, name }));
  if (starters.length + bench.length === 0) {
    out.innerHTML = "";
    return;
  }
  const card = (name, slot) => {
    const p = rbByName[name];
    if (!p) return "";
    const src = p.nba_id ? NBA_PHOTO(p.nba_id) : FALLBACK;
    return `<div class="rp"><span class="rp-slot${slot === "BN" ? " bn" : ""}">${slot}</span>
      <img src="${src}" alt="" onerror="this.src='${FALLBACK}'" />
      <div class="rp-name">${p.player}</div>
      <div class="rp-sub">${p.pos} &middot; ${p.archetype}</div>
      <div class="rp-ws">${p.ws} WS</div></div>`;
  };
  out.innerHTML = `
    <h3 class="section-title">Your roster</h3>
    <div class="roster-grid">
      ${starters.map((s) => card(s.name, s.slot)).join("")}
      ${bench.map((n) => card(n, "BN")).join("")}
    </div>`;
}

function renderBenchChips() {
  document.getElementById("bench-list").innerHTML = bench
    .map((n) => `<span class="chip">${n}<button data-name="${n}">&times;</button></span>`)
    .join("");
}
document.getElementById("bench-list").addEventListener("click", (e) => {
  if (e.target.tagName === "BUTTON") {
    bench = bench.filter((n) => n !== e.target.dataset.name);
    renderBenchChips();
    updateCount();
  }
});

document.getElementById("audit-btn").addEventListener("click", () => {
  const names = rosterNames();
  const out = document.getElementById("builder-result");
  if (names.length < 8) {
    out.innerHTML = `<p class="empty">Select at least 8 players before auditing.</p>`;
    return;
  }
  const arches = Object.keys(rb.benchmark);
  const picked = names.map((n) => rbByName[n]).filter(Boolean);
  const totalWs = picked.reduce((s, p) => s + p.ws, 0);
  const counts = {};
  arches.forEach((a) => (counts[a] = 0));
  picked.forEach((p) => counts[p.archetype]++);
  const gaps = arches
    .map((a) => {
      const share = (counts[a] / picked.length) * 100;
      return { archetype: a, roster: share, winning: rb.benchmark[a] || 0, gap: share - (rb.benchmark[a] || 0) };
    })
    .sort((x, y) => x.gap - y.gap);

  const rows = gaps
    .map((g) => `<tr><td>${g.archetype}</td><td>${g.roster.toFixed(0)}%</td><td>${g.winning}%</td>
      <td class="${g.gap < 0 ? "neg" : "pos"}">${g.gap > 0 ? "+" : ""}${g.gap.toFixed(0)}</td></tr>`)
    .join("");

  const weak = gaps.filter((g) => g.gap < -5).slice(0, 3);
  let recs;
  if (weak.length === 0) {
    recs = `<p class="empty">This roster is well balanced against winning teams.</p>`;
  } else {
    recs = weak
      .map((g) => {
        const cands = rb.players
          .filter((p) => p.archetype === g.archetype && !names.includes(p.player))
          .sort((a, b) => b.ws - a.ws)
          .slice(0, 3);
        return `<div class="rec-group"><h4>${g.archetype} <span>(short ${Math.abs(g.gap).toFixed(0)} pts)</span></h4>
          <div class="rec-row">${recPlayers(cands)}</div></div>`;
      })
      .join("");
  }

  out.innerHTML = `
    <div class="score-card"><div class="label">Roster score (total Win Shares)</div><div class="value">${totalWs.toFixed(1)}</div></div>
    <div class="doctor-grid">
      <div class="comp-card">
        <table class="comp-table">
          <thead><tr><th>Archetype</th><th>Roster</th><th>Winning</th><th>Gap</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
      <div class="rec-card"><h3 class="section-title">Weak spots and players to add</h3>${recs}</div>
    </div>`;
});

// ---- League Trends (Chart.js) ----
const ARCH_COLORS = {
  "3-Point Specialist": "#38a0ef",
  "Primary Creator": "#f9423a",
  "Scoring Big": "#f0a500",
  "Rim-Protecting Big": "#00b894",
  "Two-Way Wing": "#a55eea",
  "Pass-First Guard": "#26d0ce",
  "Energy Big": "#8593a6",
};
let trendsChart = null;

function drawTrends() {
  if (trendsChart) return; // gambar sekali saja
  fetch("data/trends.json")
    .then((r) => r.json())
    .then((d) => {
      const datasets = Object.keys(d.archetypes).map((a) => ({
        label: a,
        data: d.archetypes[a],
        borderColor: ARCH_COLORS[a] || "#888",
        backgroundColor: ARCH_COLORS[a] || "#888",
        tension: 0.3,
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 4,
      }));
      trendsChart = new Chart(document.getElementById("trendsChart"), {
        type: "line",
        data: { labels: d.seasons, datasets },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: "index", intersect: false },
          plugins: {
            legend: { labels: { color: "#f2f6fc", boxWidth: 14, padding: 14 } },
            tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${c.parsed.y}%` } },
          },
          scales: {
            x: { grid: { color: "rgba(255,255,255,.07)" }, ticks: { color: "#99a6ba" } },
            y: { grid: { color: "rgba(255,255,255,.07)" }, ticks: { color: "#99a6ba", callback: (v) => v + "%" } },
          },
        },
      });
    });
}
