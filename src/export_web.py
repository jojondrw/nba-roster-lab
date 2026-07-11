import json
import re
import unicodedata
import numpy as np
import pandas as pd
from pathlib import Path

from nba_api.stats.static import players as nba_players
from analysis import (cari_twins, build_roster, team_name_map, diagnosa_tim,
                      hitung_headroom, kandidat_untuk, benchmark_recent)

BASE_DIR = Path(__file__).resolve().parent
ARTIFACT_DIR = BASE_DIR / "artifacts"
WEB_DATA = BASE_DIR.parent / "web" / "data"


def _norm(s):
    # samakan nama untuk pencocokan (buang aksen, tanda baca, suffix)
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z ]", "", s.lower())
    s = re.sub(r"\b(jr|sr|ii|iii|iv)\b", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _nba_id_map():
    # peta nama -> id NBA (dari daftar lokal nba_api, tidak menembak internet)
    name2id = {}
    for p in nba_players.get_players():
        name2id.setdefault(_norm(p["full_name"]), p["id"])
    return name2id


def export_players():
    df = pd.read_csv(ARTIFACT_DIR / "players.csv")
    X_scaled = np.load(ARTIFACT_DIR / "X_scaled.npy")
    pid_map = dict(zip(df["player"], df["player_id"]))
    nba_id = _nba_id_map()

    latest = df.sort_values("season").groupby("player", as_index=False).tail(1)

    records = []
    for row in latest.itertuples():
        tw = cari_twins(df, X_scaled, row.player, musim=row.season, n=5)
        twins = [{"player": t.player, "player_id": pid_map.get(t.player, ""),
                  "nba_id": nba_id.get(_norm(t.player)),
                  "season": int(t.season), "archetype": t.archetype,
                  "ws": float(t.ws), "sim": float(t.mirip)}
                 for t in tw.itertuples()]
        records.append({
            "player": row.player,
            "player_id": row.player_id,
            "nba_id": nba_id.get(_norm(row.player)),
            "team": row.team,
            "pos": row.pos,
            "season": int(row.season),
            "archetype": row.archetype,
            "secondary": row.secondary if pd.notna(row.secondary) else None,
            "pts": round(float(row.pts_per_game), 1),
            "x3par": round(float(row.x3p_ar), 2),
            "usg": round(float(row.usg_percent), 1),
            "ws": round(float(row.ws), 1),
            "twins": twins,
        })

    WEB_DATA.mkdir(parents=True, exist_ok=True)
    with open(WEB_DATA / "players.json", "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)
    matched = sum(1 for r in records if r["nba_id"])
    print(f"[OK] {len(records)} pemain -> {WEB_DATA / 'players.json'} ({matched} punya foto NBA)")


def export_trends():
    df = pd.read_csv(ARTIFACT_DIR / "players.csv")
    evo = (df.groupby(["season", "archetype"]).size()
           / df.groupby("season").size() * 100).unstack().sort_index().round(1)
    data = {
        "seasons": [int(s) for s in evo.index],
        "archetypes": {a: [None if pd.isna(v) else float(v) for v in evo[a]]
                       for a in evo.columns},
    }
    with open(WEB_DATA / "trends.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"[OK] trends -> {WEB_DATA / 'trends.json'}")


def export_teamdoctor():
    df = pd.read_csv(ARTIFACT_DIR / "players.csv")
    roster = build_roster(df)
    nba_id = _nba_id_map()
    names = team_name_map()

    def cand(data, arch, season, team):
        c = kandidat_untuk(data, arch, season, team, n=3)
        return [{"player": r.player, "nba_id": nba_id.get(_norm(r.player)),
                 "team": r.team, "ws": round(float(r.ws), 1)} for r in c.itertuples()]

    out = {}
    for row in roster[["season", "team"]].drop_duplicates().itertuples():
        season, team = int(row.season), row.team
        tim = roster[(roster.season == season) & (roster.team == team)].sort_values("ws", ascending=False)
        roster_players = [{"player": r.player, "nba_id": nba_id.get(_norm(r.player)),
                           "pos": r.pos, "archetype": r.archetype, "ws": round(float(r.ws), 1)}
                          for r in tim.itertuples()]
        diag = diagnosa_tim(roster, team, season)
        comp = [{"archetype": a, "team": float(r["tim_%"]),
                 "winning": float(r["benchmark_%"]), "gap": float(r["gap"])}
                for a, r in diag.iterrows()]
        missing = [{"archetype": a, "gap": float(r["gap"]), "players": cand(roster, a, season, team)}
                   for a, r in diag[diag["gap"] < -3].head(3).iterrows()]
        hr = hitung_headroom(df, team, season)
        top = hr[hr > 2].head(3)
        if top.empty and len(hr) and hr.iloc[0] > 0:
            top = hr.head(1)
        upgrade = [{"archetype": a, "headroom": round(float(g), 1),
                    "players": cand(df, a, season, team)} for a, g in top.items()]
        out[f"{season}|{team}"] = {"team_name": names.get(team, team), "roster": roster_players,
                                   "composition": comp, "missing": missing, "upgrade": upgrade}

    with open(WEB_DATA / "teamdoctor.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"[OK] teamdoctor -> {len(out)} tim-musim")


def export_rosterbuilder():
    df = pd.read_csv(ARTIFACT_DIR / "players.csv")
    roster = build_roster(df)
    nba_id = _nba_id_map()
    bench = benchmark_recent(roster)

    latest = df[df.season == df.season.max()].sort_values("player")
    players = [{"player": r.player, "nba_id": nba_id.get(_norm(r.player)),
                "pos": r.pos, "archetype": r.archetype, "ws": round(float(r.ws), 1)}
               for r in latest.itertuples()]
    data = {"benchmark": {a: round(float(v), 1) for a, v in bench.items()}, "players": players}
    with open(WEB_DATA / "rosterbuilder.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"[OK] rosterbuilder -> {len(players)} pemain musim terbaru")


if __name__ == "__main__":
    export_players()
    export_trends()
    export_teamdoctor()
    export_rosterbuilder()
