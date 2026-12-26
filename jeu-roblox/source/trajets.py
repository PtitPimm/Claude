"""Temps de marche depuis l'arrivée, à pied et au sec : plus court chemin (8 directions, grille de 2 studs, pente ≤ 45°, ponts compris) à 16 studs/s."""
import json, numpy as np
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from plan import *
B = Path(__file__).resolve().parent / 'build'; D = np.load(B / 'terrain.npz'); h, eau = D['h2'], D['eau2']; o = 262 // PAS; b = slice(MONDE // PAS - o, MONDE // PAS + o); H = h[b, b].copy(); E = eau[b, b]; n = H.shape[0]
g = (np.arange(n) - o + .5) * PAS; X, Z = np.meshgrid(g, g); sec = H > E - 1
for p in json.load(open(B / 'placements.json')):
    if p['o'] in ('Pont_Pierre', 'Ponton'):
        t = np.radians(p['r']); dx, dz = X - p['p'][0], Z - p['p'][2]; long_ = np.abs(-np.sin(t) * dx - np.cos(t) * dz); large = np.abs(np.cos(t) * dx - np.sin(t) * dz)
        k = (large < 4.5) & (long_ < (18 if p['o'] == 'Pont_Pierre' else 14)); sec |= k; H[k] = np.maximum(H[k], p['p'][1] + 1)
i = np.arange(n * n).reshape(n, n); A, C, W = [], [], []
for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a = (slice(0, n - dy), slice(max(0, -dx), n - max(0, dx))); c = (slice(dy, n), slice(max(0, dx), n - max(0, -dx))); d = np.hypot(dy, dx) * PAS; dh = np.abs(H[a] - H[c]); ok = sec[a] & sec[c] & (dh <= d * 1.0 + .2); A.append(i[a][ok]); C.append(i[c][ok]); W.append(np.hypot(d, dh[ok]))
G = coo_matrix((np.concatenate(W), (np.concatenate(A), np.concatenate(C))), (n * n, n * n)).tocsr(); id_ = lambda x, z: i[int((z + 262) // PAS), int((x + 262) // PAS)]
dist = dijkstra(G, directed=False, indices=id_(APPARITION[0], APPARITION[1]))
LIEUX = {'Fontaine (place)': (0, 16), 'Parcelle la plus proche': (-94, 28), 'Port': (146, 5), 'Moulin': (-190, 0), 'Forêt': (-126, -102), 'Ruines': (134, -116), 'Porte du phare': (2, -168), 'Crique': (-138, 132)}
for nom, (x, z) in LIEUX.items(): d = dist[id_(x, z)]; print(f'{nom:26s} {d:6.0f} studs  {d / 16:5.1f} s')
