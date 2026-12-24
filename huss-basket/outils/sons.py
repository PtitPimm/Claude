#!/usr/bin/env python3
"""Fabrique tous les sons du jeu : bruitages (calcul + percussions échantillonnées), jingles et musique.

Avant la première fois : sudo apt install ffmpeg fluidsynth musescore-general-soundfont python3-numpy
Usage : python3 outils/sons.py            tout refaire, puis mesurer
        python3 outils/sons.py mesurer    seulement mesurer les fichiers déjà faits
Écrit sons/huss_effets.ogg, sons/huss_musique.ogg, sons/huss_zones.ogg et la table des positions dans src/Sons.luau.
La musique est écrite dans sons_musique.py, les outils communs sont dans sons_outils.py.
"""
import multiprocessing, pathlib, re, subprocess, sys
import numpy as np
sys.dont_write_bytecode = True
import sons_musique as M
from sons_outils import *

ICI = pathlib.Path(__file__).resolve().parent.parent
DOSSIER = ICI / "sons"
MARGE = 0.5  # secondes de musique répétées avant et après chaque boucle des zones : pas de trou si Roblox boucle un peu tard

# le niveau de chaque son DANS LE JEU (LUFS du moment le plus fort). Le volume est calculé à partir de là.
# Mesuré sur les anciens sons, qui étaient bien dosés ; les ambiances ont baissé car la musique des zones s'y ajoute.
CIBLE = dict(rebond=-28.5, crissement=-28.5, lancer=-22.5, fusee=-18.5, arceau=-21.5, planche=-22, filet=-20.5, panier=-18, quete=-16.5, piece=-20, achat=-18, clic=-32.5, ouvrir=-27.5,
             tic=-37, stop=-22, rate=-18, explosion=-12.5, charge=-18.5, legendaire=-14, montee=-19, gain_Commun=-18, gain_Rare=-17, gain_Epique=-16, gain_Secret=-13.5,
             foule_joie=-18.5, foule_rate=-20, zone_Jardin=-27, zone_Toits=-28, zone_Montagne=-28, zone_Nuages=-27, zone_Lune=-26)
JINGLES = ("panier", "quete", "legendaire", "rate", "gain_Commun", "gain_Rare", "gain_Epique", "gain_Secret")
MEMES = {"gain_Legendaire": "legendaire"}  # deux noms pour le même extrait
# la charge de chaque rareté dure Config.TempsApparition x 0,68 : une montée faite pour chacune, le jeu prend la plus proche
MONTEES = [round(.68 * t, 3) for t in (3, 4, 5, 6.5, 8)]


# ---------- les bruitages. Une liste = plusieurs variantes, tirées au sort dans le jeu ----------
def rebond(k=0):
    d = .34
    t = temps(d)
    h = (1, .94, 1.05, .98, 1.09, .91)[k]
    q = R.uniform(.85, 1.15, 6)
    corps = np.sin(glisse(78 * h + 95 * np.exp(-t / (.018 * q[0])))) * env(d, .002, .06 * q[1])
    # l'air enfermé dans le ballon « sonne » un peu après le choc
    air = sum(a * np.sin(2 * np.pi * f * h * t + 1) * env(d, .0015, c) for f, a, c in ((410, .33 * q[2], .024), (655, .12, .02), (905, .2 * q[3], .013), (1430, .07, .01)))
    claque = filtre(bruit(d), 500, 3800) * env(d, .0008, .009 * q[4]) * .5 * q[5]
    parquet = filtre(bruit(d), 110, 420, 3) * env(d, .001, .03) * .35
    return echo(corps + air + claque + parquet, .4, .17)

def crissement(k=0):
    d = (.2, .15, .26, .17)[k]
    t = temps(d)
    base, saut = ((1500, 700), (1750, 480), (1380, 850), (1900, -420))[k]
    grain = 95 + 12 * k
    f = base + saut * np.sin(np.pi * t / d) + 60 * np.sin(2 * np.pi * grain * t)
    x = np.tanh(2.2 * np.sin(glisse(f))) * (.6 + .4 * np.sin(2 * np.pi * grain * t))
    return echo((filtre(x, 900, 6500) + .22 * filtre(bruit(d), 2000, 7500)) * np.sin(np.pi * t / d) ** .7, .3, .1)

def souffle(d, f0, f1, pointe=.35, largeur=.5):
    """whoosh : du bruit dont la hauteur glisse"""
    t = temps(d)
    x = np.zeros(len(t))
    n = 24
    for i in range(n):  # tranches qui se recouvrent
        c = i / (n - 1)
        f = f0 * (f1 / f0) ** c
        x += filtre(bruit(d), f * (1 - largeur), f * (1 + largeur), 2) * np.exp(-.5 * ((t / d - c) / (.6 / n)) ** 2)
    a = np.where(t / d < pointe, t / d / pointe, 1 - (t / d - pointe) / (1 - pointe)).clip(0)
    return x * a ** 1.4

def lancer(k=0):
    d, a, b = ((.38, 500, 2400), (.34, 560, 2750), (.42, 450, 2150))[k]
    mains = filtre(bruit(.06), 300, 2500) * env(.06, .001, .012)
    return melange(.55, (0, norme(souffle(d, a, b)), 1), (0, mains, .5), (.03, norme(souffle(d * .8, a * 2, b * 2.2, .3)), .22))

def fusee():
    d = 1.8
    t = temps(d)
    grave = np.sin(glisse(60 + 90 * np.exp(-t / .25))) * env(d, .01, .35)
    flamme = filtre(bruit(d), 90, 900, 2) * env(d, .008, .4)
    ailes = [norme(souffle(d, 260 * q, 1500 * q, .15, .6)) for q in (1, 1.04)]  # large : différent à gauche et à droite
    return np.stack(ailes) + .6 * grave + .4 * norme(flamme)

def arceau(k=0):
    d = 1.4
    t = temps(d)
    h = (1, 1.035, .97)[k]
    x = np.zeros(len(t))
    for f, a, c in ((287, .7, .3), (521, 1, .34), (873, .8, .26), (1290, .65, .2), (1734, .5, .15), (2411, .4, .1), (3380, .28, .06), (4620, .14, .035)):
        # chaque mode est double, presque accordé : le cercle d'acier vibre
        a *= R.uniform(.7, 1.25)
        x += a * (.65 * np.sin(2 * np.pi * f * h * t) + .35 * np.sin(2 * np.pi * f * h * 1.006 * t + 1)) * np.exp(-t / c)
    x += 1.2 * np.sin(glisse(120 + 90 * np.exp(-t / .02))) * np.exp(-t / .05)
    x = x * np.minimum(t / .001, 1) + filtre(bruit(d), 1500, 7000) * env(d, .0005, .008)
    for q, v in zip((.07, .13, .18, .22), (.35, .25, .16, .08)):  # l'anneau qui grelotte
        q *= R.uniform(.85, 1.2)
        s = temps(.12)
        x = melange(d, (0, x, 1), (q, (np.sin(2 * np.pi * 1290 * h * s) + .4 * np.sin(2 * np.pi * 2411 * h * s)) * env(.12, .001, .03), v))
    return echo(x, .5, .12)

def planche(k=0):
    d = .6
    t = temps(d)
    h = (1, .95, 1.06)[k]
    x = sum(a * R.uniform(.85, 1.15) * np.sin(2 * np.pi * f * h * t) * np.exp(-t / c) for f, a, c in ((112, 1.2, .09), (196, .9, .07), (334, .6, .05), (612, .35, .03), (1480, .16, .05)))
    x = x * np.minimum(t / .001, 1) + filtre(bruit(d), 300, 3000) * env(d, .0008, .014) * .7
    for q, v in ((.045, .16), (.08, .1), (.12, .05)):  # le panneau tremble dans son cadre
        x = melange(d, (0, x, 1), (q * R.uniform(.9, 1.15), filtre(bruit(.05), 500, 2600) * env(.05, .001, .008), v))
    return echo(x, .5, .2)

def filet(k=0):
    d = .6
    t = temps(d)
    a, b, m = ((.07, .2, 46), (.06, .18, 52), (.08, .23, 41))[k]
    x = filtre(bruit(d), 1800, 9000) * (np.exp(-.5 * ((t - a) / .035) ** 2) + .55 * np.exp(-.5 * ((t - b) / .07) ** 2))
    x *= 1 + .5 * np.sin(2 * np.pi * (m - 30 * t) * t)  # les mailles qui claquent
    fouet = filtre(bruit(d), 700, 2600) * np.exp(-.5 * ((t - a) / .012) ** 2)
    return echo(x + .4 * fouet + .3 * filtre(bruit(d), 300, 1200) * np.exp(-.5 * ((t - a - .03) / .05) ** 2), .35, .1)

def cloche(f, d, chute=.35, eclat=3.0):
    t = temps(d)
    return (np.sin(2 * np.pi * f * t + eclat * np.exp(-t / .08) * np.sin(2 * np.pi * f * 2 * t)) + .3 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t / .1)) * env(d, .003, chute)

def piece(k=0):
    a, b = ((83, 88), (84, 91))[k]
    return echo(melange(.5, (0, cloche(note(a), .12, .06, 1.5), .8), (.07, cloche(note(b), .42, .16, 1.5), 1), (.07, cloche(note(b + 12), .3, .08, 1), .18)), .3, .08)

def achat():
    c = [(t, filtre(bruit(.05), f, 8500) * env(.05, .001, .012), .5) for t, f in ((0, 2500), (.05, 1500))]  # le tiroir-caisse
    c += [(.1, cloche(note(84), .6, .22), .8), (.1, cloche(note(91), .6, .22), .6), (.17, cloche(note(96), .55, .24), .6)]
    c += [(.2 + .035 * i, filtre(bruit(.03), 5000, 12000) * env(.03, .0005, .006), .12) for i in range(5)]  # les pièces qui tombent
    return echo(melange(.75, *c), .35, .12)

def clic(k=0):
    h = (1, 1.06, .95)[k]
    s = temps(.08)
    return melange(.09, (0, np.sin(glisse(h * (700 + 700 * np.exp(-s / .008)))) * env(.08, .001, .014), 1), (0, filtre(bruit(.03), 2000, 8000) * env(.03, .0005, .003), .25))

def ouvrir():
    return echo(melange(.32, (0, norme(souffle(.24, 500, 1900)), .5), (.05, cloche(note(76), .2, .06, 1), .35), (.1, cloche(note(84), .2, .07, 1), .35)), .25, .1)

def tic():
    return np.sin(2 * np.pi * 1250 * temps(.05)) * env(.05, .0005, .008) + .4 * filtre(bruit(.05), 2500, 9000) * env(.05, .0005, .003)

def stop():
    return echo(melange(.42, (0, norme(planche()[:int(.35 * SR)]), .55), (0, cloche(note(79), .35, .1, 2), .6), (0, filtre(bruit(.05), 1500, 8000) * env(.05, .0005, .008), .35)), .3, .1)

def explosion(vrais, k=0):
    d = 1.9
    t = temps(d)
    x = 1.4 * np.sin(glisse(38 + (120, 105)[k] * np.exp(-t / .06))) * np.exp(-t / .35)
    x = x + filtre(bruit(d), 40, 900, 2) * np.exp(-t / .28) * .9
    cote = np.stack([filtre(bruit(d), 900, 6000) * np.exp(-t / .06) * .6 for _ in range(2)])
    eclats = [(R.uniform(.06, .8) ** 1.2, stereo(filtre(bruit(.05), 1200, 7000) * env(.05, .0005, .007), R.uniform(-.8, .8)), R.uniform(.05, .22)) for _ in range(26)]
    y = np.tanh(1.6 * (x + cote))
    return melange(d, (0, y, 1), (0, norme(vrais["taiko"]), .45), (0, norme(vrais["cymbale"]), .22), *eclats) * np.minimum(t / .001, 1)

def charge(vrais):
    d = 2.4
    t = temps(d) / d
    f = 70 * 2 ** (2.6 * t ** 1.6)
    x = np.tanh(2 * np.sin(glisse(f))) + .6 * np.sin(glisse(f * 1.503)) + .5 * np.sin(glisse(f * 2.01))
    x = filtre(x, 50, 3500, 2) * (.6 + .4 * np.sin(glisse(5 + 26 * t ** 2)))
    vent = np.stack([norme(souffle(d, 300, 5000, .95)) for _ in range(2)])
    y = (x * .6 + vent * .9) * t ** 1.3
    r = vrais["envers"][:, :int(1.45 * SR)]  # une vraie cymbale à l'envers aspire la fin
    return melange(d, (0, y, 1), (d - r.shape[1] / SR, norme(r), .35))

def montee(vrais, d):
    """la charge avant l'arrivée d'un personnage : orchestre, air qui monte, grondement ; finit d'un coup"""
    u = temps(d) / d
    vent = np.stack([norme(souffle(d, 250, 4200, .97)) for _ in range(2)])
    sourd = np.sin(glisse(49 * 2 ** (u ** 2))) * (.6 + .4 * np.sin(glisse(4 + 14 * u ** 2))) * u
    r = vrais["envers"][:, :int(1.45 * SR)]
    return melange(d, (0, norme(M.montee(d)), 1), (0, vent, .4), (0, sourd, .16), (d - r.shape[1] / SR, norme(r), .4))

def foule(vrais, d, joie, k):
    """une cinquantaine de voix réparties de gauche à droite : chacune a sa hauteur et son départ, la bouche forme « ouais » ou « oooh »"""
    t = temps(d)
    groupes = np.zeros((2, len(t)))
    for _ in range(52):
        f0 = R.uniform(210, 370) if R.random() < .45 else R.uniform(115, 215)
        t0 = R.uniform(0, .3)
        u = ((t - t0) / (d - t0)).clip(0, 1)
        courbe = (1 + R.uniform(.22, .45) * np.sin(np.pi * u ** .6)) if joie else (1.12 - R.uniform(.3, .48) * u)
        # une vraie voix tremble : lentement, et au hasard
        f = f0 * courbe * (1 + .015 * np.sin(2 * np.pi * R.uniform(4, 7) * t + R.uniform(0, 6)) + .012 * np.interp(t, np.linspace(0, d, 14), R.standard_normal(14)))
        p = glisse(f)
        voix = sum(np.sin(p * h + R.uniform(0, 6)) / h ** .8 for h in range(1, 12))
        voix *= np.minimum(u / .06, 1) * (1 - u) ** (R.uniform(.7, 1.3) if joie else 1.3) * R.uniform(.4, 1)
        c = R.uniform(0, 1)
        groupes += voix * np.array([[np.sqrt(1 - c)], [np.sqrt(c)]])
    y = np.zeros_like(groupes)
    for i in range(2):
        s = bruit(d) * 6 * np.sin(np.pi * (t / d) ** .4) ** 1.2
        if joie:
            y[i] = bosses(groupes[i] + s, ((750, 170, 1), (1300, 220, .8), (2600, 400, .5), (3600, 600, .25)))
        else:
            y[i] = bosses(groupes[i] + s * .5, ((430, 110, 1), (850, 130, .7), (2400, 300, .15)))
    y = norme(y)
    if joie:
        y = melange(d, (0, y, 1), (.08, filtre(norme(vrais["mains"][k]), 500, 9000), .55))  # de vrais applaudissements
        for q, f in (((.35, 2100), (.8, 2450)), ((.25, 2350), (1.05, 2050)))[k]:  # deux sifflets
            s = temps(.45)
            y = melange(d, (0, y, 1), (q, stereo(np.sin(glisse(f + 500 * np.sin(np.pi * s / .45))) * np.sin(np.pi * s / .45), .5 - q), .09))
    return echo(fondu(y, .001, .7), 1, .3)  # tout le monde se calme avant la fin

# --- le décor sonore de chaque zone, avec entrée et sortie en fondu ---
D = 7.0
T = temps(D)
def nappe(x, entree=1.0, sortie=2.5):
    return x * np.minimum(T / entree, 1) * np.minimum((D - T) / sortie, 1).clip(0)

def large(bas, haut, pente=2):
    return np.stack([norme(filtre(bruit(D), bas, haut, pente)) for _ in range(2)])

def zone_jardin(vrais):
    c = []
    for _ in range(20):
        s = temps(R.uniform(.06, .14))
        b, q, v, ou = R.uniform(2600, 4600), R.uniform(0, D - .8), R.uniform(.12, .45), R.uniform(-.8, .8)
        for k in range(R.integers(2, 6)):
            chant = np.sin(glisse(b + R.uniform(300, 900) * np.sin(np.pi * s / s[-1] * R.choice((1, 2))))) * np.sin(np.pi * s / s[-1])
            c.append((q + k * .12, stereo(chant, ou), v))
    c += [(q, stereo(norme(vrais["oiseau"]), ou), .3) for q, ou in ((.9, -.5), (3.4, .6))]
    vent = large(300, 1500, 1) * (.7 + .3 * np.sin(2 * np.pi * T / 3.3))
    return nappe(melange(D, *c) * .6 + .1 * vent)

def zone_toits():
    voitures = sum(stereo(norme(filtre(bruit(D), 150, 900, 2)) * np.exp(-.5 * ((T - q) / .7) ** 2), ou) for q, ou in ((1.9, -.6), (4.6, .6)))
    s = temps(.3)
    klaxon = lambda f: filtre((np.sign(np.sin(2 * np.pi * f * s)) + np.sign(np.sin(2 * np.pi * f * 1.26 * s))) * np.sin(np.pi * s / .3) ** .3, 200, 2600, 2)
    return nappe(large(60, 500) * .45 + .25 * voitures + echo(melange(D - .8, *[(q, stereo(klaxon(f), ou), .05) for q, f, ou in ((1.2, 370, -.5), (1.6, 370, -.5), (4.1, 311, .6))]), .8, .4)[:, :len(T)])

def zone_montagne():
    vent = np.stack([sum(norme(bosses(bruit(D), ((f, f * .12, 1),))) * (.55 + .45 * np.sin(2 * np.pi * T / p + f + 1.2 * i)) for f, p in ((420, 3.1), (640, 2.3), (980, 4.2))) for i in range(2)])
    return nappe(vent + large(80, 600, 1) * .5)

def accord(notes, clair=2500, bat=.4):
    y = []
    for i in range(2):
        x = np.zeros(len(T))
        for n in notes:
            for dec in (-.004, 0, .005):
                x += sum(np.sin(2 * np.pi * note(n) * (1 + dec) * k * T + R.uniform(0, 6)) / k ** 1.6 for k in range(1, 6))
        y.append(filtre(x, 60, clair, 2) * (1 + bat * np.sin(2 * np.pi * T / 3.5 + .6 * i)))
    return norme(np.stack(y))

def zone_nuages():
    grelots = [(R.uniform(.3, 5.4), stereo(cloche(note(n), 1.4, .5, 1), R.uniform(-.8, .8)), .11) for n in (84, 88, 91, 95, 98, 88, 91, 96)]
    return nappe(accord((60, 67, 72, 76, 79)) * .5 + .3 * large(500, 2500, 1) * (.6 + .4 * np.sin(2 * np.pi * T / 4)) + melange(D, *grelots))

def zone_lune():
    s = temps(1.3)
    signal = lambda n: np.sin(glisse(note(n) * (1 + .02 * np.sin(2 * np.pi * 5 * s)))) * np.sin(np.pi * s / 1.3)
    c = []
    for q, n, ou in ((.8, 84, -.5), (2.6, 79, .4), (4.3, 83, -.2)):
        c += [(q, stereo(signal(n), ou), .09), (q + .35, stereo(signal(n), -ou), .035)]
    return nappe(accord((36, 43, 48, 55, 60, 64), 1500, .5) * .85 + melange(D, *c))

def percussions():
    """les quelques vrais enregistrements mêlés aux bruitages"""
    n = lambda h, d=2.5, v=115: [(0, h, d, v)]
    s = instruments([(0, 116, n(43), 2.5), (128, 0, n(49), 2.5), (0, 119, n(60), 2.5), (0, 126, n(60, 3.2), 3.2), (0, 126, n(63, 3.2), 3.2), (0, 123, n(60, 1), 2.5)], 2)
    s = [x[:, np.argmax(np.abs(x).max(0) > np.abs(x).max() * .02):] for x in s]
    return {"taiko": s[0], "cymbale": s[1], "envers": s[2], "mains": s[3:5], "oiseau": s[5]}

def effets():
    v = percussions()
    boum = [explosion(v, k) for k in (0, 1)]
    return dict(
        rebond=[rebond(k) for k in range(6)], crissement=[crissement(k) for k in range(4)], lancer=[lancer(k) for k in range(3)], fusee=[fusee()],
        arceau=[arceau(k) for k in range(3)], planche=[planche(k) for k in range(3)], filet=[filet(k) for k in range(3)],
        panier=[M.jingle_panier()], quete=[M.jingle_quete()], piece=[piece(k) for k in (0, 1)], achat=[achat()], clic=[clic(k) for k in range(3)], ouvrir=[ouvrir()], tic=[tic()], stop=[stop()],
        rate=[M.jingle_rate()], explosion=boum, charge=[charge(v)], legendaire=[M.jingle_legendaire(norme(boum[0]))],
        montee=[montee(v, d) for d in MONTEES], gain_Commun=[M.gain_commun()], gain_Rare=[M.gain_rare()], gain_Epique=[M.gain_epique()], gain_Secret=[M.gain_secret(norme(boum[1]))],
        foule_joie=[foule(v, 2.6, True, k) for k in (0, 1)], foule_rate=[foule(v, 1.5, False, k) for k in (0, 1)],
        zone_Jardin=[zone_jardin(v)], zone_Toits=[zone_toits()], zone_Montagne=[zone_montagne()], zone_Nuages=[zone_nuages()], zone_Lune=[zone_lune()])


# ---------- assemblage ----------
def faire_effets():
    E = effets()
    assert set(E) == set(CIBLE), set(E) ^ set(CIBLE)
    morceaux, lignes, pos = [np.zeros((2, int(.25 * SR)))], [], .25
    for nom, variantes in E.items():
        jingle = nom in JINGLES
        # la montée s'arrête net, exprès ; un jingle s'éteint en douceur
        sortie = .25 if jingle else .012 if nom == "montee" else .03
        variantes = [stereo(fondu(filtre(x, 25), .01 if nom.startswith("zone") else .001, sortie)) for x in variantes]
        if jingle:
            variantes = [fondu(master(x, -14), .001, .02) for x in variantes]
        else:  # toutes les variantes d'un son au même niveau, crêtes sous -1,8 dB
            forces = [force(x) for x in variantes]
            variantes = [x * 10 ** ((forces[0] - f) / 20) for x, f in zip(variantes, forces)]
            g = 10 ** (-1.8 / 20) / max(crete(x) for x in variantes)
            variantes = [x * g for x in variantes]
        volume = 10 ** ((CIBLE[nom] - force(variantes[0])) / 20)
        places = []
        for x in variantes:
            duree = x.shape[1] / SR
            places.append(f"{{ {pos:.3f}, {duree:.3f} }}")
            plein = int(np.ceil((duree + .3) * 20)) * SR // 20  # un silence sépare les sons
            morceaux.append(np.pad(x, ((0, 0), (0, plein - x.shape[1]))))
            pos += plein / SR
        for n in (nom, *[a for a, b in MEMES.items() if b == nom]):
            lignes.append(f"	{n} = {{ volume = {volume:.3f}, {', '.join(places)} }},")
    ecrire(DOSSIER / "huss_effets.ogg", np.concatenate(morceaux, 1), 6)
    return "Sons.Planche = {\n" + "\n".join(lignes) + "\n}"

def faire_boucle(nom):
    R.bit_generator.state = np.random.default_rng(len(nom)).bit_generator.state
    balle = [norme(rebond(k)) for k in range(3)]
    if nom == "theme":
        y = M.theme(balle, norme(crissement()))
    elif nom == "suspense":
        y = M.suspense(balle)
    else:
        y = M.ZONES[nom](balle)
    return master(y, -18)

def principal():
    DOSSIER.mkdir(exist_ok=True)
    noms = ["theme", *M.ZONES, "suspense"]
    with multiprocessing.Pool(4) as pool:
        table = pool.apply_async(faire_effets)
        boucles = dict(zip(noms, pool.map(faire_boucle, noms, 1)))
        table = table.get()
    # le thème est seul dans son fichier : il boucle tout entier
    ecrire(DOSSIER / "huss_musique.ogg", boucles["theme"], 6)
    marge = int(MARGE * SR)
    suite, lignes, pos = [], [], 0
    for nom in noms[1:]:
        y = boucles[nom]
        suite += [y[:, -marge:], y, y[:, :marge], np.zeros((2, marge))]
        lignes.append(f"	{nom} = {{ {pos + MARGE:.3f}, {y.shape[1] / SR:.3f} }},")
        pos += y.shape[1] / SR + 3 * MARGE
    ecrire(DOSSIER / "huss_zones.ogg", np.concatenate(suite, 1), 6)
    table += "\n-- les boucles du fichier des zones. { début, durée (secondes) }\nSons.Boucles = {\n" + "\n".join(lignes) + "\n}"
    f = ICI / "src/Sons.luau"
    s, n = re.subn(r"(-- <planche>.*?\n).*?(\n-- </planche>)", lambda q: q[1] + table + q[2], f.read_text(encoding="utf-8"), flags=re.S)
    assert n == 1, "repère <planche> introuvable dans Sons.luau"
    f.write_text(s, encoding="utf-8")


# ---------- vérifications sur les fichiers finis ----------
def couture(x):
    """la cassure du signal entre la fin et le début, comparée aux attaques ordinaires du morceau (moins de 1 = elle ne ressort pas : pas de clic)"""
    saut = np.abs(np.diff(np.concatenate([x[:, -4:], x], 1), 2, axis=1)).max(0)
    return saut[:5].max() / np.percentile(saut, 99.9)

def tempo(x):
    """le tempo, retrouvé dans les attaques"""
    m = np.abs(np.diff(filtre(x.mean(0), 60), prepend=0))
    e = m[:len(m) // 441 * 441].reshape(-1, 441).mean(1)
    a = np.maximum(np.diff(np.log(e + 1e-4)), 0)
    f = np.abs(np.fft.rfft(a - a.mean(), 1 << 17))
    bpm = np.fft.rfftfreq(1 << 17, .01) * 60
    return max((sum(np.interp(b * k, bpm, f) for k in (1, 2, 4)), b) for b in np.arange(80, 170, .1))[1]

def mesurer():
    texte = (ICI / "src/Sons.luau").read_text(encoding="utf-8")
    bon = True
    for nom in ("effets", "musique", "zones"):
        f = DOSSIER / f"huss_{nom}.ogg"
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        i, pic = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1], float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
        x = lire(f)
        bon &= pic <= -1
        print(f"huss_{nom}.ogg : {x.shape[1] / SR:.3f} s, {f.stat().st_size / 1e6:.2f} Mo, {i} LUFS, crête vraie {pic} dBTP{'' if pic <= -1 else ' <<< TROP HAUT'}")
        extrait = lambda a, d: x[:, round(float(a) * SR):round((float(a) + float(d)) * SR)]
        if nom == "effets":
            for n, corps in re.findall(r"^	(\w+) = (\{ volume.*\}),", texte, re.M):
                v = [extrait(a, d) for a, d in re.findall(r"\{ ([\d.]+), ([\d.]+) \}", corps)]
                print(f"   {n:15s} x{len(v)}  {v[0].shape[1] / SR:5.2f} s  {' '.join(f'{lufs(y):.1f}' for y in v)} LUFS  crête {20 * np.log10(max(crete(y) for y in v)):.1f}")
            continue
        boucles = {"theme": x} if nom == "musique" else {n: extrait(a, d) for n, a, d in re.findall(r"^	(\w+) = \{ ([\d.]+), ([\d.]+) \},", texte, re.M)}
        for n, y in boucles.items():
            c, b = couture(y), tempo(y)
            bon &= c < 1
            print(f"   {n:10s} {y.shape[1] / SR:6.3f} s = {y.shape[1] / SR / 2:g} mesures  {lufs(y):.1f} LUFS  crête {20 * np.log10(crete(y)):.1f}  tempo mesuré {b:.1f}  couture {c:.2f}")
    print("Tout est bon." if bon else "ATTENTION : une mesure est mauvaise.")


if __name__ == "__main__":
    if sys.argv[1:] != ["mesurer"]:
        principal()
    mesurer()
