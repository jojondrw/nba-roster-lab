import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from data_ingestion import DATA_DIR
from clustering import NAMA_ARCHETYPE

ARCHE_LIST = list(NAMA_ARCHETYPE.values())


# Statistical Twins
def cari_twins(df, X_scaled, nama_pemain, musim=None, n=5):
    # Default: musim terakhir pemain itu
    if musim is None:
        musim = df.loc[df['player'] == nama_pemain, 'season'].max()

    # Posisi baris pemain di X_scaled 
    pos = np.flatnonzero((df['player'].values == nama_pemain) &
                         (df['season'].values == musim))[0]
    
    # Kemiripan cosine ke semua pemain
    sim = cosine_similarity(X_scaled[pos:pos + 1], X_scaled)[0]
    hasil = df.assign(mirip=(sim * 100).round(1))
    hasil = hasil[hasil['player'] != nama_pemain]
    hasil = hasil.sort_values('mirip', ascending=False).drop_duplicates('player')
    return hasil[['player', 'season', 'archetype', 'ws', 'mirip']].head(n)


# Team Doctor
def build_roster(df):
    # Gabung tiap pemain dengan jumlah menang timnya, buang pemain trade (2TM)
    roster = df[~df['team'].str.endswith('TM')].copy()
    menang = pd.read_csv(DATA_DIR / "Team Summaries.csv")[['season', 'abbreviation', 'w']].dropna()
    roster = roster.merge(menang, left_on=['season', 'team'],
                          right_on=['season', 'abbreviation'], how='inner')
    return roster


def _komposisi(sub):
    # Share (%) tiap archetype dalam satu roster
    s = sub['archetype'].value_counts(normalize=True)
    return pd.Series({a: s.get(a, 0.0) * 100 for a in ARCHE_LIST})


def diagnosa_tim(roster, team, season, window=2, min_menang=55):
    # Mode 1: bandingkan komposisi tim dengan tim menang di era yang sama
    tim = roster[(roster['team'] == team) & (roster['season'] == season)]
    komp = _komposisi(tim)
    era = roster[(roster['season'] >= season - window) & (roster['season'] <= season + window)]
    menang_key = era.groupby(['season', 'team'])['w'].first().reset_index()
    menang_key = menang_key[menang_key['w'] >= min_menang][['season', 'team']]
    bench = _komposisi(era.merge(menang_key, on=['season', 'team']))
    hasil = pd.DataFrame({'tim_%': komp, 'benchmark_%': bench, 'gap': komp - bench}).round(1)
    return hasil.sort_values('gap')


def kandidat_untuk(data, archetype, season, exclude_team, n=5):
    # Pemain terbaik dari archetype tertentu, musim sama, dari tim lain
    kandidat = data[(data['archetype'] == archetype) &
                    (data['season'] == season) &
                    (data['team'] != exclude_team) &
                    (~data['team'].str.endswith('TM'))]
    return (kandidat.sort_values('ws', ascending=False)
            .drop_duplicates('player')[['player', 'team', 'archetype', 'ws']].head(n))


def team_name_map():
    # Peta kode tim ke nama lengkap (pakai nama terbaru tiap kode)
    ts = pd.read_csv(DATA_DIR / "Team Summaries.csv")[['abbreviation', 'team', 'season']].dropna()
    ts = ts.sort_values('season').drop_duplicates('abbreviation', keep='last')
    return dict(zip(ts['abbreviation'], ts['team']))


def hitung_headroom(df, team, season):
    # Mode 2: seberapa jauh pemain terbaik tim dari level elite tiap archetype
    liga = df[df['season'] == season]
    elite = liga.groupby('archetype')['ws'].quantile(0.90)
    tim = df[(df['team'] == team) & (df['season'] == season)]
    terbaik = tim.groupby('archetype')['ws'].max()
    return (elite - terbaik).dropna().sort_values(ascending=False)


def benchmark_recent(roster, s_min=2022, s_max=2026):
    # Komposisi archetype rata-rata tim menang era terbaru
    recent = roster[(roster['season'] >= s_min) & (roster['season'] <= s_max)]
    mk = recent.groupby(['season', 'team'])['w'].first().reset_index()
    mk = mk[mk['w'] >= 55][['season', 'team']]
    return _komposisi(recent.merge(mk, on=['season', 'team']))


def audit_roster(df, nama_list, bench):
    # Rakit roster (musim terakhir tiap pemain), hitung skor + banding ke benchmark
    baris = [df[df['player'] == p].sort_values('season').iloc[-1]
             for p in nama_list if (df['player'] == p).any()]
    ros = pd.DataFrame(baris)
    komp = _komposisi(ros)
    banding = pd.DataFrame({'roster_%': komp, 'winning_%': bench,
                            'gap': komp - bench}).round(1).sort_values('gap')
    return ros, ros['ws'].sum(), banding
