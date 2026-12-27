"""Controle d'une map : faces confondues encore visibles (elles scintillent dans Roblox, taches noires dans l'apercu).
Usage : python controle.py <couloir|allee>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maps

R = getattr(maps, sys.argv[1])().faces_confondues()
for p, q, ax, sens, aire in R[:20]: print("%s / %s, face %s%s, centre %s, %s studs2, dossier %s" % (p["name"], q["name"], "+" if sens > 0 else "-", "xyz"[ax], tuple(round(v, 1) for v in p["c"]), aire, p["group"]))
print("%s : %d faces confondues visibles" % (sys.argv[1], len(R))); sys.exit(bool(R))
