#!/usr/bin/env python3
"""Fabrique les sons du jeu par calcul (aucun enregistrement, donc aucun droit d'auteur).

Usage : python3 outils/sons.py    (demande numpy et ffmpeg)
Écrit sons/huss_effets.ogg, sons/huss_musique.ogg, et la table des positions dans src/Sons.luau.
"""
import pathlib, re, subprocess
import numpy as np

SR = 44100
ICI = pathlib.Path(__file__).resolve().parent.parent
R = np.random.default_rng(7)


# ---------- briques ----------
def temps(d):
    return np.arange(int(d * SR)) / SR

def bruit(d):
    return R.standard_normal(int(d * SR))

def filtre(x, bas=0, haut=22050, pente=4):
    """garde les fréquences entre bas et haut"""
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9
    g = 1 / np.sqrt(1 + (f / haut) ** (2 * pente))
    if bas:
        g *= 1 / np.sqrt(1 + (bas / f) ** (2 * pente))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))

def bosses(x, liste):
    """renforce des zones de fréquence : (centre, largeur, gain)"""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = sum(a * np.exp(-0.5 * ((f - c) / l) ** 2) for c, l, a in liste)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))

def env(d, attaque, chute):
    t = temps(d)
    return np.minimum(t / attaque, 1) * np.exp(-np.maximum(t - attaque, 0) / chute)

def glisse(f):
    """onde dont la fréquence suit le tableau f : renvoie la phase"""
    return 2 * np.pi * np.cumsum(f) / SR

def fondu(x, a=0.004, b=0.02):
    x = x.copy()
    n, m = int(a * SR), int(b * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-m:] *= np.linspace(1, 0, m) ** 2
    return x

def norme(x, pic=0.9):
    return x / (np.abs(x).max() + 1e-9) * pic

def melange(d, *couches):
    """couches = (instant, son, volume)"""
    y = np.zeros(int(d * SR))
    for t, s, v in couches:
        i = int(t * SR)
        n = min(len(s), len(y) - i)
        if n > 0:
            y[i:i + n] += s[:n] * v
    return y

def echo(x, d=0.5, force=0.25, clair=5000):
    """petite salle : le son se mélange à un souffle qui s'éteint"""
    r = filtre(bruit(d) * np.exp(-temps(d) / (d / 4)), 200, clair)
    r /= np.sqrt((r ** 2).sum())
    n = len(x) + len(r)
    return np.concatenate([x, np.zeros(len(r))]) + force * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(r, n), n)

def note(n):
    return 440 * 2 ** ((n - 69) / 12)

def cloche(f, d, chute=0.35, eclat=3.0):
    t = temps(d)
    return (np.sin(2 * np.pi * f * t + eclat * np.exp(-t / 0.08) * np.sin(2 * np.pi * f * 2 * t)) + 0.3 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t / 0.1)) * env(d, 0.003, chute)

def cuivre(f, d):
    t = temps(d)
    vib = f * (1 + 0.005 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(t / 0.3, 1))
    p = glisse(vib)
    ouvre = np.minimum(t / 0.06, 1)
    x = sum(np.sin(p * k) / k * ouvre ** (k * 0.5) * np.exp(-k * 0.13) for k in range(1, 14))
    return x * np.minimum(t / 0.02, 1) * np.minimum((d - t) / 0.08, 1).clip(0)


# ---------- les effets ----------
E = {}

def rebond(sol=1.0):
    d = 0.32
    t = temps(d)
    corps = np.sin(glisse(78 + 95 * np.exp(-t / 0.018))) * env(d, 0.002, 0.06)
    peau = np.sin(2 * np.pi * 410 * t) * env(d, 0.001, 0.022) * 0.35 + np.sin(2 * np.pi * 905 * t) * env(d, 0.001, 0.012) * 0.2
    claque = filtre(bruit(d), 500, 3800) * env(d, 0.0008, 0.009) * 0.5
    return echo(corps + peau + claque * sol, 0.35, 0.16)
E["rebond"] = rebond()

def crissement():
    d = 0.2
    t = temps(d)
    f = 1500 + 700 * np.sin(np.pi * t / d) + 60 * np.sin(2 * np.pi * 95 * t)
    x = np.tanh(2.2 * np.sin(glisse(f))) * (0.6 + 0.4 * np.sin(2 * np.pi * 95 * t))
    return (filtre(x, 900, 6000) + 0.15 * filtre(bruit(d), 2000, 7000)) * np.sin(np.pi * t / d) ** 0.7
E["crissement"] = crissement()

def souffle(d, f0, f1, pointe=0.35, largeur=0.5):
    """whoosh : du bruit dont la hauteur glisse"""
    t = temps(d)
    x = np.zeros(len(t))
    n = 24
    for i in range(n):  # tranches qui se recouvrent
        c = i / (n - 1)
        f = f0 * (f1 / f0) ** c
        x += filtre(bruit(d), f * (1 - largeur), f * (1 + largeur), 2) * np.exp(-0.5 * ((t / d - c) / (0.6 / n)) ** 2)
    a = np.where(t / d < pointe, t / d / pointe, 1 - (t / d - pointe) / (1 - pointe)).clip(0)
    return x * a ** 1.4
E["lancer"] = melange(0.5, (0, norme(souffle(0.38, 500, 2400)), 1), (0, filtre(bruit(0.05), 300, 2500) * env(0.05, 0.001, 0.012), 0.5))
E["fusee"] = norme(souffle(1.7, 260, 1500, 0.15, 0.6)) + 0.6 * np.sin(glisse(60 + 90 * np.exp(-temps(1.7) / 0.25))) * env(1.7, 0.01, 0.35)

def arceau():
    d = 1.3
    t = temps(d)
    x = np.zeros(len(t))
    for f, a, c in ((287, .7, .3), (521, 1, .34), (873, .8, .26), (1290, .65, .2), (1734, .5, .15), (2411, .4, .1), (3380, .28, .06)):
        x += a * np.sin(2 * np.pi * f * t * (1 + 0.0008 * np.sin(2 * np.pi * 7 * t))) * np.exp(-t / c)
    x += 1.2 * np.sin(glisse(120 + 90 * np.exp(-t / 0.02))) * np.exp(-t / 0.05)
    grelot = sum(np.where(t > q, np.sin(2 * np.pi * 1290 * (t - q)) * np.exp(-(t - q) / 0.03), 0) * v for q, v in ((.07, .35), (.13, .25), (.18, .16)))
    return x * np.minimum(t / 0.001, 1) + grelot + filtre(bruit(d), 1500, 7000) * env(d, .0005, .008)
E["arceau"] = arceau()

def planche():
    d = 0.6
    t = temps(d)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / c) for f, a, c in ((112, 1.2, .09), (196, .9, .07), (334, .6, .05), (612, .35, .03), (1480, .16, .05)))
    return echo(x * np.minimum(t / 0.001, 1) + filtre(bruit(d), 300, 3000) * env(d, .0008, .014) * 0.7, 0.4, 0.2)
E["planche"] = planche()

def filet():
    d = 0.55
    t = temps(d)
    x = filtre(bruit(d), 1800, 9000) * (np.exp(-0.5 * ((t - 0.07) / 0.035) ** 2) + 0.55 * np.exp(-0.5 * ((t - 0.2) / 0.07) ** 2))
    x *= 1 + 0.45 * np.sin(2 * np.pi * (46 - 30 * t) * t)  # les mailles qui claquent
    return x + 0.3 * filtre(bruit(d), 300, 1200) * np.exp(-0.5 * ((t - 0.1) / 0.05) ** 2)
E["filet"] = filet()

E["panier"] = echo(melange(1.1, *[(i * 0.075, cloche(note(n), 0.7, 0.22), 0.7) for i, n in enumerate((72, 76, 79, 84))], (0.3, cloche(note(88), 0.7, 0.3), 0.35)), 0.5, 0.2)
E["quete"] = echo(melange(1.3, *[(i * 0.1, cloche(note(n), 0.8, 0.28), 0.7) for i, n in enumerate((67, 72, 76, 79, 84))], (0.4, cloche(note(91), 0.8, 0.4), 0.4)), 0.5, 0.25)
E["piece"] = melange(0.5, (0, cloche(note(83), 0.12, 0.06, 1.5), 0.8), (0.07, cloche(note(88), 0.42, 0.16, 1.5), 1))
E["achat"] = melange(0.7, (0, filtre(bruit(0.05), 2500, 9000) * env(0.05, .001, .012), 0.5), (0.05, filtre(bruit(0.05), 1500, 7000) * env(0.05, .001, .012), 0.5),
                     (0.1, cloche(note(84), 0.5, 0.2), 0.8), (0.1, cloche(note(91), 0.5, 0.2), 0.6), (0.17, cloche(note(96), 0.5, 0.22), 0.6))
E["clic"] = melange(0.09, (0, np.sin(glisse(700 + 700 * np.exp(-temps(0.08) / 0.008))) * env(0.08, .001, .014), 1), (0, filtre(bruit(0.03), 2000, 8000) * env(0.03, .0005, .003), 0.25))
E["ouvrir"] = melange(0.3, (0, norme(souffle(0.24, 500, 1900)), 0.5), (0.05, cloche(note(76), 0.2, 0.06, 1), 0.35), (0.1, cloche(note(81), 0.2, 0.07, 1), 0.35))
E["tic"] = np.sin(2 * np.pi * 1250 * temps(0.05)) * env(0.05, .0005, .008) + 0.4 * filtre(bruit(0.05), 2500, 9000) * env(0.05, .0005, .003)
E["stop"] = melange(0.4, (0, norme(planche()[:int(0.35 * SR)]), 0.55), (0, cloche(note(79), 0.35, 0.1, 2), 0.6), (0, filtre(bruit(0.05), 1500, 8000) * env(0.05, .0005, .008), 0.35))

def rate():
    y = melange(1.0)
    for i, (n, d) in enumerate(((62, .2), (61, .2), (60, .5))):
        t = temps(d)
        f = note(n) * (1 - (0.09 * (t / d) ** 2 if i == 2 else 0)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
        x = filtre(np.tanh(1.5 * np.sin(glisse(f))) , 120, 1100, 2) * np.minimum(t / .02, 1) * np.minimum((d - t) / .06, 1)
        y += melange(1.0, (i * 0.22, x, 0.8))
    return y
E["rate"] = rate()

def explosion():
    d = 1.6
    t = temps(d)
    x = 1.4 * np.sin(glisse(38 + 120 * np.exp(-t / 0.06))) * np.exp(-t / 0.35)
    x += filtre(bruit(d), 40, 900, 2) * np.exp(-t / 0.28) * 0.9 + filtre(bruit(d), 900, 6000) * np.exp(-t / 0.06) * 0.6
    return np.tanh(1.6 * x) * np.minimum(t / .001, 1)
E["explosion"] = explosion()

def charge():
    d = 2.4
    t = temps(d) / d
    f = 70 * 2 ** (2.6 * t ** 1.6)
    x = np.tanh(2 * np.sin(glisse(f))) + 0.6 * np.sin(glisse(f * 1.503)) + 0.5 * np.sin(glisse(f * 2.01))
    x = filtre(x, 50, 3500, 2) * (0.6 + 0.4 * np.sin(glisse(5 + 26 * t ** 2)))
    return (x * 0.6 + norme(souffle(d, 300, 5000, 0.95)) * 0.9) * t ** 1.3
E["charge"] = charge()

def legendaire():
    c = []
    for t, d, ns in ((0, .16, (60, 64, 67)), (.18, .16, (60, 64, 67)), (.36, .3, (65, 69, 72)), (.7, 1.5, (67, 72, 76, 84))):
        c += [(t, cuivre(note(n), d), 0.34) for n in ns] + [(t, cuivre(note(ns[0] - 12), d), 0.4)]
    c += [(.7 + i * .07, cloche(note(n), 1.2, .4), .22) for i, n in enumerate((84, 88, 91, 96, 100, 103))]
    c += [(.7, norme(explosion()), .35), (.68, filtre(bruit(1.6), 4000, 14000) * env(1.6, .002, .4), .16)]
    return echo(melange(2.6, *c), 0.9, 0.3)
E["legendaire"] = legendaire()

def foule(d, joie):
    """une trentaine de voix : chacune a sa hauteur et son départ, la bouche forme « ouais » ou « oooh »"""
    t = temps(d)
    x = np.zeros(len(t))
    for _ in range(34):
        f0 = R.uniform(130, 340)
        t0 = R.uniform(0, 0.28)
        u = ((t - t0) / (d - t0)).clip(0, 1)
        courbe = (1 + 0.35 * np.sin(np.pi * u ** 0.6)) if joie else (1.12 - 0.4 * u)
        f = f0 * courbe * (1 + 0.015 * np.sin(2 * np.pi * R.uniform(4, 7) * t + R.uniform(0, 6)))
        p = glisse(f)
        voix = sum(np.sin(p * k) / k ** 0.8 for k in range(1, 11))
        x += voix * np.minimum(u / 0.06, 1) * (1 - u) ** (0.9 if joie else 1.3) * R.uniform(0.5, 1)
    souffl = bruit(d) * 5 * np.sin(np.pi * (t / d) ** 0.4) ** 1.2
    if joie:
        y = bosses(x + souffl, ((750, 170, 1), (1300, 220, .8), (2600, 400, .5), (3600, 600, .25)))
        clap = np.zeros(len(t))
        for _ in range(150):  # applaudissements
            q = int(R.uniform(0.15, d - 0.1) * SR)
            n = int(0.03 * SR)
            clap[q:q + n] += bruit(0.03)[:n] * np.exp(-np.arange(n) / SR / 0.005) * R.uniform(0.3, 1)
        y = norme(y) + 0.5 * norme(filtre(clap, 800, 5000)) * (1 - t / d) ** 0.6
        for q, f in ((0.35, 2100), (0.8, 2450)):  # deux sifflets
            s = temps(0.45)
            y += melange(d, (q, np.sin(glisse(f + 500 * np.sin(np.pi * s / .45))) * np.sin(np.pi * s / .45), .1))
    else:
        y = bosses(x + souffl * 0.5, ((430, 110, 1), (850, 130, .7), (2400, 300, .15)))
    return y
E["foule_joie"] = echo(foule(2.6, True), 0.8, 0.3)
E["foule_rate"] = echo(foule(1.5, False), 0.7, 0.3)

# ambiances : une nappe pour chaque zone traversée, avec entrée et sortie en fondu
def nappe(d, x, entree=1.0, sortie=2.5):
    t = temps(d)
    return x * np.minimum(t / entree, 1) * np.minimum((d - t) / sortie, 1).clip(0)

def oiseaux(d):
    c = []
    for _ in range(22):
        s = temps(R.uniform(.06, .14))
        b = R.uniform(2600, 4600)
        q = R.uniform(0, d - .8)
        for k in range(R.integers(2, 6)):
            c.append((q + k * .12, np.sin(glisse(b + R.uniform(300, 900) * np.sin(np.pi * s / s[-1] * R.choice((1, 2))))) * np.sin(np.pi * s / s[-1]), R.uniform(.15, .5)))
    return melange(d, *c)
D = 7.0
T = temps(D)
E["zone_Jardin"] = nappe(D, oiseaux(D) * 0.6 + 0.1 * filtre(bruit(D), 300, 1500, 1))
E["zone_Toits"] = nappe(D, norme(filtre(bruit(D), 60, 500, 2)) * 0.5 + melange(D, *[(q, (np.sign(np.sin(2 * np.pi * f * temps(.3))) + np.sign(np.sin(2 * np.pi * f * 1.26 * temps(.3)))) * np.sin(np.pi * temps(.3) / .3) ** .3, .05) for q, f in ((1.2, 370), (1.6, 370), (4.1, 311))]))
E["zone_Montagne"] = nappe(D, sum(norme(bosses(bruit(D), ((f, f * .12, 1),))) * (0.55 + 0.45 * np.sin(2 * np.pi * T / p + f)) for f, p in ((420, 3.1), (640, 2.3), (980, 4.2))) + norme(filtre(bruit(D), 80, 600, 1)) * .5)
def accord(notes, clair=2500, bat=0.4):
    x = np.zeros(len(T))
    for n in notes:
        for dec in (-.004, 0, .005):
            x += sum(np.sin(2 * np.pi * note(n) * (1 + dec) * k * T + R.uniform(0, 6)) / k ** 1.6 for k in range(1, 6))
    return filtre(x, 60, clair, 2) * (1 + bat * np.sin(2 * np.pi * T / 3.5)) / len(notes)
E["zone_Nuages"] = nappe(D, norme(accord((60, 67, 71, 74, 79))) * .7 + melange(D, *[(R.uniform(.3, 5.5), cloche(note(n), 1.4, .5, 1), .12) for n in (84, 86, 91, 95, 98, 86, 91, 95)]))
E["zone_Lune"] = nappe(D, norme(accord((33, 40, 45, 52, 59, 63), 1500, .5)) * .85 + melange(D, *[(q, np.sin(glisse(note(n) * (1 + .02 * np.sin(2 * np.pi * 5 * temps(1.3))))) * np.sin(np.pi * temps(1.3) / 1.3), .1) for q, n in ((.8, 83), (2.6, 78), (4.3, 80))]))

# ---------- les gains : un petit thème (sol, do, mi, sol) qui s'enrichit avec la rareté, dans la tonalité de la musique ----------
THEME = (67, 72, 76, 79)

def montee():
    """le roulement avant l'explosion : notes de plus en plus rapides, et l'air qui monte"""
    d = 4.0
    c, t, i = [], 0.0, 0
    while t < d - .06:
        c.append((t, cloche(note(60 + (0, 4, 7, 12)[i % 4] + 12 * int(2 * t / d)), .3, .08, 2), .22 + .3 * t / d))
        t += .26 * (1 - t / d) + .05
        i += 1
    u = temps(d) / d
    sourd = np.sin(glisse(45 * 2 ** (1.5 * u ** 2))) * (.6 + .4 * np.sin(glisse(4 + 14 * u ** 2)))
    return melange(d, *c, (0, norme(souffle(d, 250, 4200, .97)), .45), (0, sourd * u, .4))
E["montee"] = montee()

def gain(rang):
    pas = .085 + .012 * rang
    fin = pas * 4
    long = 1.0 + .42 * rang
    c = [(i * pas, cloche(note(n + 12), .8, .22 + .05 * rang), .6) for i, n in enumerate(THEME)]
    if rang >= 2:  # rare : l'accord se pose
        c += [(fin, cloche(note(n), 1.4, .4), .4) for n in (72, 79, 84)]
    if rang >= 3:  # épique : des cuivres
        c += [(i * pas, cuivre(note(n), pas * .9), .3) for i, n in enumerate(THEME)]
        c += [(fin, cuivre(note(n), long * .55), .26) for n in (60, 67, 72, 76)] + [(fin, cuivre(note(48), long * .55), .35)]
    if rang >= 4:  # légendaire : un second accord, plus haut, et une pluie de cloches
        c += [(fin + .55, cuivre(note(n), long * .5), .28) for n in (65, 69, 72, 77)]
        c += [(fin + 1.0, cuivre(note(n), long * .5), .3) for n in (55, 67, 72, 76, 84)]
        c += [(fin + 1.0 + i * .06, cloche(note(n), 1.2, .4), .2) for i, n in enumerate((84, 88, 91, 96, 100, 103))]
        c += [(fin + 1.0, filtre(bruit(1.6), 4000, 14000) * env(1.6, .002, .45), .14), (fin + 1.0, norme(explosion()), .3)]
    if rang == 5:  # secret : un départ étrange, puis tout éclate
        c = [(0, norme(nappe(1.2, sum(np.sin(2 * np.pi * note(n) * (1 + .003 * np.sin(2 * np.pi * 5 * temps(1.2))) * temps(1.2)) for n in (61, 67, 73, 79)), .1, .5)), .4)] + [(t + .75, x, v) for t, x, v in c]
        long += .9
    return echo(melange(fin + long, *c), .5 + .1 * rang, .2 + .02 * rang)
for i, r in enumerate(("Commun", "Rare", "Epique", "Legendaire", "Secret")):
    E["gain_" + r] = gain(i + 1)

# volume de chaque son dans le jeu
VOLUME = dict(rebond=.32, crissement=.14, lancer=.45, fusee=.45, arceau=.55, planche=.6, filet=.65, panier=.45, quete=.5, piece=.35, achat=.45, clic=.3, ouvrir=.3,
              tic=.25, stop=.5, rate=.22, explosion=.65, charge=.5, legendaire=.7, montee=.4, gain_Commun=.42, gain_Rare=.48, gain_Epique=.56, gain_Legendaire=.66, gain_Secret=.72, foule_joie=.5, foule_rate=.42,
              zone_Jardin=.25, zone_Toits=.3, zone_Montagne=.35, zone_Nuages=.32, zone_Lune=.4)


# ---------- la musique : 24 mesures à 100 à la minute, qui bouclent sans coupure ----------
def musique():
    TEMPS = 60 / 100
    PAS = TEMPS / 4
    MES = TEMPS * 4
    n = int(round(24 * MES * SR))
    y = np.zeros((2, n))
    def poser(t, x, v, cote=0.0):
        i = np.arange(len(x)) + int(round(t * SR))
        for c, g in ((0, 1 - max(cote, 0)), (1, 1 + min(cote, 0))):
            np.add.at(y[c], i % n, x * v * g)  # ce qui dépasse la fin revient au début
    def quand(m, p):  # léger swing sur les doubles croches
        return m * MES + p * PAS + (0.12 * PAS if p % 2 else 0)
    t = temps(.4)
    grosse = np.tanh(1.5 * np.sin(glisse(46 + 110 * np.exp(-t / .025)))) * env(.4, .002, .13)
    t = temps(.25)
    caisse = filtre(bruit(.25), 900, 7500) * env(.25, .001, .055) + .6 * np.sin(glisse(170 + 70 * np.exp(-t / .02))) * env(.25, .001, .05)
    chap = filtre(bruit(.06), 7000, 15000) * env(.06, .0008, .014)
    chap2 = filtre(bruit(.25), 6500, 14000) * env(.25, .001, .07)
    balle, semelle = norme(rebond()), norme(crissement())
    def basse(f, d):
        s = temps(d)
        return (np.sin(2 * np.pi * f * s) + .45 * np.sin(4 * np.pi * f * s) + .16 * np.sin(6 * np.pi * f * s)) * np.minimum(s / .006, 1) * np.exp(-s / .5) * np.minimum((d - s) / .03, 1)
    def piano(f, d):
        s = temps(d)
        return (np.sin(2 * np.pi * f * s + 1.3 * np.exp(-s / .25) * np.sin(2 * np.pi * f * s)) + .12 * np.sin(2 * np.pi * f * 7 * s) * np.exp(-s / .05)) * np.minimum(s / .004, 1) * np.exp(-s / .7) * np.minimum((d - s) / .06, 1)
    def corde(f, d):
        s = temps(d)
        return sum(np.sin(2 * np.pi * f * k * s) / k * np.exp(-s * (2.2 + 2.4 * k)) for k in (1, 2, 3, 4, 5, 7)) * np.minimum(s / .002, 1) * np.minimum((d - s) / .03, 1)
    # accords : basse, puis notes du piano
    A = [(41, (57, 60, 64, 67)), (43, (59, 62, 65, 69)), (40, (55, 59, 62, 67)), (45, (55, 60, 64, 71))]
    B = [(38, (57, 60, 65, 69)), (43, (59, 62, 65, 69)), (36, (55, 59, 64, 67)), (45, (57, 61, 64, 67))]
    chant_a = {0: [(0, 76), (3, 79), (6, 81), (10, 79), (12, 76)], 1: [(0, 74), (3, 76), (6, 79), (11, 74)], 2: [(0, 71), (3, 74), (6, 79), (10, 76), (12, 74)], 3: [(0, 72), (4, 71), (6, 69), (10, 72), (14, 74)]}
    chant_b = {0: [(2, 81), (4, 81), (7, 84), (10, 81)], 1: [(2, 79), (4, 79), (7, 83), (10, 79), (13, 77)], 2: [(2, 76), (4, 79), (7, 83), (10, 79)], 3: [(2, 76), (4, 79), (7, 81), (10, 85), (14, 84)]}
    for m in range(24):
        partie = m // 8
        racine, notes = (B if partie == 1 else A)[m % 4]
        for p in ((0, 7, 10) if m % 2 == 0 else (0, 6, 10, 15)):
            poser(quand(m, p), grosse, .62)
        for p in (4, 12):
            poser(quand(m, p), caisse, .3)
        if m % 4 == 3:
            poser(quand(m, 14), caisse, .16); poser(quand(m, 15), caisse, .2)
        for p in range(16):
            if p % 2 == 0 or (partie > 0 and p % 4 == 3):
                poser(quand(m, p), chap, .11 if p % 4 == 2 else .065, .3)
        poser(quand(m, 14), chap2, .05, .3)
        if partie != 1:  # un dribble en percussion : la signature du jeu
            for p in (2, 3, 9):
                poser(quand(m, p), balle, .13, -.35)
        if m % 8 == 7:
            poser(quand(m, 11), semelle, .035, .4)
        for p, q, d in ((0, 0, 2.6), (3, 0, 1.6), (6, 12, 1.4), (8, 0, 1.8), (11, 7, 1.4), (14, 10 if racine in (38, 43, 45) else 12, 1.6)):
            poser(quand(m, p), basse(note(racine + q), d * PAS), .34)
        for p, d in ((0, 5), (6, 3), (11, 4)):
            for k, x in enumerate(notes):
                poser(quand(m, p) + k * .008, piano(note(x), d * PAS + .1), .075, (k - 1.5) * .22)
        if m >= 4:
            for p, x in (chant_b if partie == 1 else chant_a)[m % 4]:
                for r, v in ((0, .16), (3, .05), (6, .025)):  # avec un écho
                    poser(quand(m, p) + r * PAS, corde(note(x), .8), v, .25 if r % 2 else -.15)
    return np.tanh(y * 1.15) / np.tanh(1.15)


def ecrire(chemin, x, qualite):
    x = np.atleast_2d(x)
    brut = (x.T.clip(-1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", str(len(x)), "-i", "-", "-c:a", "libvorbis", "-q:a", str(qualite), "-map_metadata", "-1", str(chemin)], input=brut, check=True)


def principal():
    morceaux, lignes, pos = [np.zeros(int(.25 * SR))], [], .25
    assert set(E) == set(VOLUME), set(E) ^ set(VOLUME)
    for nom, x in E.items():
        x = fondu(norme(x), 0.0015 if not nom.startswith("zone") else .01)
        lignes.append(f'	{nom} = {{ {pos:.3f}, {len(x) / SR:.3f}, {VOLUME[nom]:g} }},')
        plein = int(np.ceil((len(x) / SR + .3) * 20) / 20 * SR)  # un silence sépare les sons
        morceaux += [x, np.zeros(plein - len(x))]
        pos += plein / SR
    (ICI / "sons").mkdir(exist_ok=True)
    ecrire(ICI / "sons/huss_effets.ogg", np.concatenate(morceaux), 6)
    m = musique()
    ecrire(ICI / "sons/huss_musique.ogg", m / np.abs(m).max() * .85, 6)
    f = ICI / "src/Sons.luau"
    s = f.read_text(encoding="utf-8")
    s, n = re.subn(r"(-- <planche>.*?\n).*?(\n-- </planche>)", lambda q: q[1] + "Sons.Planche = {\n" + "\n".join(lignes) + "\n}" + q[2], s, flags=re.S)
    assert n == 1, "repère <planche> introuvable dans Sons.luau"
    f.write_text(s, encoding="utf-8")
    print(f"{len(E)} effets sur {pos:.1f} s, musique {m.shape[1] / SR:.1f} s")


if __name__ == "__main__":
    principal()
