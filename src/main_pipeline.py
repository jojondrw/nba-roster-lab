import joblib
import json
import numpy as np
from pathlib import Path

from data_ingestion import ingest_data
from preprocessing import clean, scale_features
from clustering import fit_kmeans, assign_archetypes
from analysis import build_roster, team_name_map

BASE_DIR = Path(__file__).resolve().parent
ARTIFACT_DIR = BASE_DIR / "artifacts"


class NBARosterPipeline:
    def run(self):
        # 1. Ingest data
        print("Step 1: Data Ingestion")
        df_player, df_advanced = ingest_data()

        # 2. Preprocessing (clean + scale)
        print("Step 2: Preprocessing")
        df = clean(df_player, df_advanced)
        X_scaled, scaler = scale_features(df)

        # 3. Clustering + penamaan archetype
        print("Step 3: Clustering")
        kmeans = fit_kmeans(X_scaled)
        df = assign_archetypes(df, kmeans, X_scaled)

        # 4. Simpan artifact untuk app
        print("Step 4: Simpan artifact")
        ARTIFACT_DIR.mkdir(exist_ok=True)
        df.to_csv(ARTIFACT_DIR / "players.csv", index=False)
        np.save(ARTIFACT_DIR / "X_scaled.npy", X_scaled)
        joblib.dump(scaler, ARTIFACT_DIR / "scaler.pkl", compress=9)
        joblib.dump(kmeans, ARTIFACT_DIR / "kmeans.pkl", compress=9)

        # Artifact untuk Team Doctor (roster + nama tim), agar app tidak perlu data mentah
        build_roster(df).to_csv(ARTIFACT_DIR / "roster.csv", index=False)
        with open(ARTIFACT_DIR / "team_names.json", "w", encoding="utf-8") as f:
            json.dump(team_name_map(), f, ensure_ascii=False)

        print(f"\nPipeline selesai. Artifact tersimpan di {ARTIFACT_DIR}")
        return df, X_scaled, scaler, kmeans


if __name__ == "__main__":
    pipeline = NBARosterPipeline()
    pipeline.run()
