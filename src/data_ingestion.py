from pathlib import Path
import pandas as pd

# Folder
BASE_DIR = Path(__file__).resolve().parent # folder src/
DATA_DIR = BASE_DIR.parent / "data" # folder data/

# File mentah
PER_GAME_FILE = DATA_DIR / "Player Per Game.csv"
ADVANCED_FILE = DATA_DIR / "Advanced.csv"


def ingest_data():
    # Baca dua file mentah
    df_player = pd.read_csv(PER_GAME_FILE)
    df_advanced = pd.read_csv(ADVANCED_FILE)

    # Validasi dasar
    assert not df_player.empty, "Player Per Game kosong"
    assert not df_advanced.empty, "Advanced kosong"

    print(f"[OK] Ingest: player {df_player.shape}, advanced {df_advanced.shape}")
    return df_player, df_advanced


if __name__ == "__main__":
    ingest_data()
