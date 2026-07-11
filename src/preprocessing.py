import pandas as pd
from sklearn.preprocessing import StandardScaler

# Konstanta preprocessing
SEASON_MIN = 2000
MIN_MENIT = 10 # menit per game minimal
MIN_GAME = 20 # jumlah game minimal

# Kolom advanced yang diambil
KOLOM_ADVANCED = ['player_id', 'season', 'per', 'ts_percent', 'x3p_ar',
                  'ast_percent', 'trb_percent', 'orb_percent', 'drb_percent',
                  'stl_percent', 'blk_percent', 'tov_percent', 'usg_percent',
                  'ws', 'ws_48', 'bpm', 'vorp']

# Fitur gaya main untuk clustering
FITUR = ['x3p_ar', 'ast_percent', 'orb_percent', 'drb_percent',
         'blk_percent', 'stl_percent', 'usg_percent', 'tov_percent']


def _buang_split_trade(df):
    # gabungan (2TM/3TM), buang pecahan per-tim, agar 1 pemain = 1 baris.
    jml = df.groupby(['player_id', 'season'])['team'].transform('size')
    baris_gabungan = df['team'].str.endswith('TM')
    return df[(jml == 1) | baris_gabungan].copy()


def clean(df_player, df_advanced):
    # 1. Filter era modern
    df_player = df_player[df_player['season'] >= SEASON_MIN].copy()
    df_advanced = df_advanced[df_advanced['season'] >= SEASON_MIN].copy()

    # 2. Rapikan pemain yang di-trade
    df_player = _buang_split_trade(df_player)
    df_advanced = _buang_split_trade(df_advanced)

    # 3. Merge dua file jadi satu tabel
    df = df_player.merge(df_advanced[KOLOM_ADVANCED], on=['player_id', 'season'], how='inner')

    # 4. Buang pemain menit rendah (stat noise)
    df = df[(df['mp_per_game'] >= MIN_MENIT) & (df['g'] >= MIN_GAME)].copy()

    print(f"[OK] Clean: {df.shape[0]} pemain-musim")
    return df


def scale_features(df):
    X = df[FITUR]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    print(f"[OK] Scale: {X_scaled.shape[0]} baris, {X_scaled.shape[1]} fitur")
    return X_scaled, scaler
