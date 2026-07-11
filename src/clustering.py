import numpy as np
from sklearn.cluster import KMeans

# Konstanta clustering
K = 7
RANDOM_STATE = 42
N_INIT = 10
THRESHOLD_SECONDARY = 0.85      

# Nama tiap cluster
NAMA_ARCHETYPE = {
    0: 'Two-Way Wing',
    1: '3-Point Specialist',
    2: 'Pass-First Guard',
    3: 'Primary Creator',
    4: 'Rim-Protecting Big',
    5: 'Scoring Big',
    6: 'Energy Big',
}


def fit_kmeans(X_scaled):
    kmeans = KMeans(n_clusters=K, random_state=RANDOM_STATE, n_init=N_INIT)
    kmeans.fit(X_scaled)
    print(f"[OK] KMeans fit: {K} cluster")
    return kmeans


def assign_archetypes(df, kmeans, X_scaled):
    df = df.copy()

    # Archetype utama = cluster terdekat
    df['cluster'] = kmeans.predict(X_scaled)
    df['archetype'] = df['cluster'].map(NAMA_ARCHETYPE)

    # Archetype sekunder = cluster kedua terdekat, hanya jika masuk threshold
    dist = kmeans.transform(X_scaled)
    urutan = np.argsort(dist, axis=1)
    d1 = np.take_along_axis(dist, urutan[:, [0]], axis=1).ravel()
    d2 = np.take_along_axis(dist, urutan[:, [1]], axis=1).ravel()
    rasio = d1 / d2
    cluster_kedua = [NAMA_ARCHETYPE[c] for c in urutan[:, 1]]
    df['secondary'] = np.where(rasio >= THRESHOLD_SECONDARY, cluster_kedua, None)

    print(f"[OK] Archetype: {df['secondary'].notna().mean() * 100:.1f}% punya secondary")
    return df
