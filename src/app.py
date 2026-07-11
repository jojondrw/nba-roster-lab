import json
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

from analysis import (cari_twins, diagnosa_tim, hitung_headroom,
                      kandidat_untuk, benchmark_recent, audit_roster)

BASE_DIR = Path(__file__).resolve().parent
ARTIFACT_DIR = BASE_DIR / "artifacts"

# Harus jadi perintah Streamlit paling pertama
st.set_page_config(page_title="NBA Roster Lab", layout="wide")


@st.cache_data
def load_data():
    df = pd.read_csv(ARTIFACT_DIR / "players.csv")
    X_scaled = np.load(ARTIFACT_DIR / "X_scaled.npy")
    roster = pd.read_csv(ARTIFACT_DIR / "roster.csv")
    with open(ARTIFACT_DIR / "team_names.json", encoding="utf-8") as f:
        names = json.load(f)
    return df, X_scaled, roster, names


@st.cache_data
def get_benchmark(_roster):
    return benchmark_recent(_roster)


df, X_scaled, roster, names = load_data()

st.title("NBA Roster Lab")

menu = st.sidebar.radio(
    "Menu", ["Player Explorer", "Team Doctor", "Roster Builder", "League Trends"])


# Player Explorer
if menu == "Player Explorer":
    st.header("Player Explorer")

    player = st.selectbox("Select a player", sorted(df["player"].unique()))

    # Ambil musim terakhir pemain itu
    row = df[df["player"] == player].sort_values("season").iloc[-1]

    st.subheader(f"{player} — {row['archetype']}")
    st.caption(f"{row['team']} · {row['pos']} · {int(row['season'])} season")
    if pd.notna(row["secondary"]):
        st.caption(f"Secondary tendency: {row['secondary']}")

    # Key statistics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("PTS", f"{row['pts_per_game']:.1f}")
    c2.metric("3PA rate", f"{row['x3p_ar']:.2f}")
    c3.metric("Usage", f"{row['usg_percent']:.1f}")
    c4.metric("Win Shares", f"{row['ws']:.1f}")

    # Statistical twins
    st.markdown("**Most similar players (statistical twins)**")
    twins = cari_twins(df, X_scaled, player, n=5)
    twins = twins.rename(columns={
        "player": "Player", "season": "Season", "archetype": "Archetype",
        "ws": "Win Shares", "mirip": "Similarity %"})
    st.dataframe(twins, hide_index=True, use_container_width=True)


# Team Doctor
elif menu == "Team Doctor":
    st.header("Team Doctor")

    col1, col2 = st.columns(2)
    team = col1.selectbox(
        "Team", sorted(roster["team"].unique()),
        format_func=lambda a: f"{a} - {names.get(a, a)}")
    seasons = sorted(roster[roster["team"] == team]["season"].unique(), reverse=True)
    season = col2.selectbox("Season", seasons)

    mode = st.radio(
        "Analysis mode",
        ["Missing pieces (weak teams)", "Upgrade targets (contenders)"],
        horizontal=True)

    if mode.startswith("Missing"):
        diag = diagnosa_tim(roster, team, season)
        tampil = diag.reset_index()
        tampil.columns = ["Archetype", "Team %", "Winning avg %", "Gap"]
        st.markdown("**Roster composition vs winning teams of the era**")
        st.dataframe(tampil, hide_index=True, use_container_width=True)

        # Tampilkan target untuk tiap celah yang berarti (gap < -3)
        celah = diag[diag["gap"] < -3].head(3)
        if celah.empty:
            st.success("No significant gaps versus winning teams.")
        for arch, r in celah.iterrows():
            cand = kandidat_untuk(roster, arch, season, team).rename(columns={
                "player": "Player", "team": "Team", "archetype": "Archetype", "ws": "Win Shares"})
            st.markdown(f"**{arch}** (gap {r['gap']:.1f}). Players to target:")
            st.dataframe(cand, hide_index=True, use_container_width=True)
    else:
        headroom = hitung_headroom(df, team, season)
        hr = headroom.round(1).reset_index()
        hr.columns = ["Archetype", "Headroom to elite"]
        st.markdown("**How far each position is from elite level**")
        st.dataframe(hr, hide_index=True, use_container_width=True)

        # Target elite untuk headroom > 2, minimal top 1 kalau tidak ada yang lewat
        upgrade = headroom[headroom > 2].head(3)
        if upgrade.empty and headroom.iloc[0] > 0:
            upgrade = headroom.head(1)
        if upgrade.empty:
            st.success("Every position is already at or above elite level.")
        for arch, gap in upgrade.items():
            cand = kandidat_untuk(df, arch, season, team).rename(columns={
                "player": "Player", "team": "Team", "archetype": "Archetype", "ws": "Win Shares"})
            st.markdown(f"**{arch}** (headroom {gap:.1f}). Elite players to target:")
            st.dataframe(cand, hide_index=True, use_container_width=True)


# Roster Builder
elif menu == "Roster Builder":
    st.header("Roster Builder")
    st.caption("Build a full roster (starters plus bench), then see how it compares to recent winning teams.")

    latest = df[df["season"] == df["season"].max()]
    pos_map = dict(zip(latest["player"], latest["pos"]))
    players = sorted(latest["player"].unique())
    fmt = lambda p: p if p == "—" else f"{p} ({pos_map.get(p, '')})"

    # posisi yang boleh mengisi tiap slot starting (fleksibel ke posisi bersebelahan)
    boleh = {
        "PG": ["PG", "SG"],
        "SG": ["PG", "SG", "SF"],
        "SF": ["SG", "SF", "PF"],
        "PF": ["SF", "PF", "C"],
        "C": ["PF", "C"],
    }

    st.markdown("**Starting lineup**")
    starters = []
    for pos in ["PG", "SG", "SF", "PF", "C"]:
        current = st.session_state.get(f"start_{pos}", "—")
        # posisi cocok, dan belum dipakai slot lain (kecuali pilihan slot ini sendiri)
        opsi = [p for p in players
                if pos_map.get(p) in boleh[pos] and (p not in starters or p == current)]
        pick = st.selectbox(pos, ["—"] + opsi, format_func=fmt, key=f"start_{pos}")
        if pick != "—":
            starters.append(pick)

    bench = st.multiselect(
        "Bench", [p for p in players if p not in starters], format_func=fmt,
        max_selections=15 - len(starters))

    roster_names = list(dict.fromkeys(starters + bench))   # gabung, buang duplikat
    st.caption(f"{len(roster_names)} of 15 players selected (a real NBA roster caps at 15)")

    if st.button("Audit roster"):
        if len(roster_names) < 8:
            st.warning("Select at least 8 players (starters plus bench) before auditing.")
        else:
            bench_comp = get_benchmark(roster)
            ros, total_ws, banding = audit_roster(df, roster_names, bench_comp)

            st.metric("Roster score (total Win Shares)", f"{total_ws:.1f}")

            tampil = banding.reset_index()
            tampil.columns = ["Archetype", "Roster %", "Winning avg %", "Gap"]
            st.markdown("**Composition vs recent winning teams**")
            st.dataframe(tampil, hide_index=True, use_container_width=True)

            st.markdown("**Weak spots and players to add**")
            celah = banding[banding["gap"] < -5]
            if celah.empty:
                st.success("This roster is well balanced against winning teams.")
            for arch, r in celah.iterrows():
                cand = kandidat_untuk(
                    df[~df["player"].isin(roster_names)], arch, df["season"].max(), "", n=3)
                st.markdown(f"- **{arch}** (short {abs(r['gap']):.0f} pts): {', '.join(cand['player'])}")


# League Trends
elif menu == "League Trends":
    st.header("League Trends")

    evo = (df.groupby(["season", "archetype"]).size() /
           df.groupby("season").size() * 100).unstack()

    pilih = st.multiselect(
        "Archetypes to show", list(evo.columns), default=list(evo.columns))

    st.markdown("**Archetype share of the league over time (%)**")
    if pilih:
        st.line_chart(evo[pilih])
    st.caption("The 3-Point Specialist share nearly tripled since 2000, "
               "while the Energy Big collapsed.")
