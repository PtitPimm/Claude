"""Bande-son du court : `python histoire_son.py DOSSIER sortie.wav`. Voix de synthèse (Kokoro, licence Apache 2.0) ; musique et bruitages entièrement calculés ici, aucun son emprunté."""
import sys, json, wave, numpy as np
from pathlib import Path
from scipy.signal import resample_poly, fftconvolve
import trailer_musique as tm; from trailer_musique import FE, corde, lame, nappe, basse, caisse, clap, maracas, souffle, filtre, hz, note
from histoire import fiches
r = np.random.default_rng(11); tps = lambda d: np.arange(int(FE * d)) / FE; env = lambda t, a, d: np.minimum(1, t / a) * np.exp(-t * d)
balaye = lambda f: 2 * np.pi * np.cumsum(f) / FE

def boing(f=300, d=.42): t = tps(d); k = f * (1 + 1.1 * (1 - np.exp(-t * 7))) * (1 + .05 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 5)); p = balaye(k); return (np.sin(p) + .35 * np.sin(2 * p) + .12 * np.sin(3 * p)) * env(t, .004, 8)
def pouf(d=.3, f=70): t = tps(d); return np.sin(balaye(f * (1 + 1.6 * np.exp(-t * 40)))) * np.exp(-t * 16) + .5 * filtre(r.normal(0, 1, len(t)), 900) * np.exp(-t * 34)
def cloche(f=262, d=3.2): t = tps(d); return sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * q) for k, a, q in ((.5, .5, .9), (1, .9, 1.4), (1.19, .55, 1.9), (1.5, .35, 2.2), (2, .6, 2.4), (2.52, .25, 3.4), (2.74, .22, 4), (3.76, .16, 6), (4.6, .12, 9), (6.1, .08, 14))) * np.minimum(1, t / .002) * .5
def gronde(d): t = tps(d); x = filtre(r.normal(0, 1, len(t)), (24, 105), 'band') * 5; return np.tanh(x * (1 + .5 * np.sin(2 * np.pi * 11 * t))) * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .2)
def vague(d): t = tps(d); x = r.normal(0, 1, len(t)); return (filtre(x, (200, 1400), 'band') * 1.3 + filtre(x, 2600, 'high') * .6 * np.minimum(1, t / d) ** 2) * np.sin(np.pi * np.minimum(1, t / d) ** .8) ** 1.4 * .7
def cot(f=520, d=.13, m=1.): t = tps(d); k = f * (1 + .55 * m * np.sin(np.pi * t / d)); p = balaye(k); x = sum(np.sin(h * p) / h ** .7 for h in range(1, 14)); return (filtre(x, (850, 1500), 'band') + .8 * filtre(x, (2300, 3300), 'band') + .25 * x) * np.sin(np.pi * t / d) ** .6 * .5
def caquet(): x = np.zeros(int(FE * 1.)); [x.__setitem__(slice(int(o * FE), int(o * FE) + len(c)), x[int(o * FE):int(o * FE) + len(c)] + c) for o, c in ((0, cot(430, .09)), (.14, cot(440, .09)), (.28, cot(520, .42, 1.3) * 1.3))]; return x
def appel(d=2.6): t = tps(d); u = t / d; k = 62 + 30 * np.sin(np.pi * np.minimum(1, u * 1.5)) - 18 * u + 1.6 * np.sin(2 * np.pi * 5 * t); p = balaye(k); x = sum(np.sin(h * p + .8 * np.sin(p * .5)) / h ** .85 for h in range(1, 22)); f = filtre(x, (170, 420), 'band') * 1.5 + filtre(x, (520, 900), 'band') * (.4 + .8 * np.sin(np.pi * u)) + filtre(x, 160) * .8; return np.tanh(f * 1.2) * np.minimum(1, t / .22) * np.minimum(1, (d - t) / .8)
def choc(d=1.9): t = tps(d); return np.sin(balaye(34 + 95 * np.exp(-t * 9))) * np.exp(-t * 2.6) * 1.3 + filtre(r.normal(0, 1, len(t)), 2600) * np.exp(-t * 13) * .8
def tic(f=2100): t = tps(.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 160) + .4 * filtre(r.normal(0, 1, len(t)), 5000, 'high') * np.exp(-t * 300)
def grappe(ms, d): t = tps(d); return sum(np.sin(2 * np.pi * hz(m) * h * t) / h ** 1.3 * np.exp(-t * (1.6 + .5 * h)) for m in ms for h in range(1, 8)) * np.minimum(1, t / .004) / len(ms)
def salle(d=1.9): t = tps(d); q = r.normal(0, 1, (len(t), 2)) * np.exp(-t * 3.4)[:, None]; return np.stack([filtre(q[:, c], 4200) for c in (0, 1)], 1) / 60

def grillons(d):
    t = tps(d); x = np.zeros(len(t))
    for f, v, p in ((4350, 2.1, 0), (4720, 1.7, .4), (3980, 2.6, .9)): u = (t * v + p) % 1; x += np.sin(2 * np.pi * f * t) * (u < .42) * np.sin(np.pi * np.minimum(1, u / .42)) * (.5 + .5 * np.sin(2 * np.pi * 34 * t)) ** 2
    return x * .3 * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .4)
def toc(): t = tps(.22); return (np.sin(2 * np.pi * 185 * t) + .6 * np.sin(2 * np.pi * 412 * t) + .3 * np.sin(2 * np.pi * 930 * t)) * np.exp(-t * 34) + .5 * filtre(r.normal(0, 1, len(t)), 3000) * np.exp(-t * 160)
def haleine(d): t = tps(d); x = r.normal(0, 1, len(t)); return (filtre(x, (140, 520), 'band') * 2.2 + filtre(x, (900, 2200), 'band') * .25) * np.sin(np.pi * np.minimum(1, t / d)) ** 1.6
def grince(d=.7, f=170): t = tps(d); k = f * (1 + .5 * t / d) + 26 * np.sin(2 * np.pi * 9 * t); p = balaye(k); x = np.sign(np.sin(p)) * (np.sin(p * .5) > -.2); return filtre(x, (500, 2400), 'band') * np.sin(np.pi * t / d) ** .7 * .6
def bebe(d=.55, f=520, m=1.): t = tps(d); u = t / d; k = f * (1 + .42 * m * np.sin(np.pi * u) + .03 * np.sin(2 * np.pi * 11 * t)); p = balaye(k); return (np.sin(p) + .45 * np.sin(2 * p) + .22 * np.sin(3 * p) + .1 * np.sin(4 * p)) * np.sin(np.pi * np.minimum(1, u)) ** .7 * .6
def coeur(): x = np.zeros(int(FE * .5)); a = pouf(.2, 52); b = pouf(.2, 46); x[:len(a)] += a; i = int(.17 * FE); x[i:i + len(b)] += b * .7; return x
def oiseau(): t = tps(.16); return np.sin(balaye(3100 + 900 * np.sin(2 * np.pi * 13 * t))) * np.sin(np.pi * t / .16) * .5

def suite(o):
    """Deuxième partie : l'enquête, la nuit, le bébé, midi."""
    pose, mus, bru, t0, fin, rit, b, total = (o[k] for k in ('pose', 'mus', 'bru', 't0', 'fin', 'ritournelle', 'b', 'total')); ac = lambda M, t, d, g=1., a=.06: pose(mus, nappe([note(m) for m in M], d, a), t, g, 0, .45)
    def notes(L, t, pas, g=.3, f=corde, d=.6): [pose(mus, f(note(m), d, .2) if f is corde else f(note(m), d), t + k * pas, g, .25 * (-1) ** k, .3) for k, m in enumerate(L) if m]
    # le lendemain : tout le monde saute, puis l'œil
    a = t0('encore'); rit(a + .13, t0('compte') - .05, 0, 1.); pose(bru, cloche(262), a, .35, 0, .4); [pose(bru, pouf(), a + t, .7, 0, .1) for t in (.31, 1.35, 2.38)]; [pose(bru, pouf(.25, 95), a + t + d, .28, p, .1) for t in (.31, 1.35, 2.38) for d, p in ((.015, -.5), (.03, .5))]
    a = t0('compte'); ac(('C2', 'G2', 'C#3'), a, 2.2, .9, .2); pose(bru, choc(1.2), a, .5, 0, .3); [pose(bru, pouf(.3, 48), a + t, .7, 0, .1) for t in (.05, .28, 1.02)]; pose(bru, lame(note('E6'), 1.6), a + .62, .5, 0, .5); pose(bru, lame(note('B5'), 1.6), a + .72, .4, 0, .5)
    # l'enquête : la ritournelle s'arrête net quand le boulanger ne sourit plus
    rit(t0('qui'), t0('boul2') + .90, 0, .85); a = t0('boul2'); pose(bru, boing(260), a + .12, .38, 0, .2); pose(bru, pouf(), a + .74, .5, 0, .1); pose(bru, souffle(.2, False), a + .90, .5, 0, .2); pose(mus, grappe([note(x) for x in ('C2', 'C#3', 'F#3')], 1.6), a + 1.0, .55, 0, .5)
    a = t0('pech2'); notes(('C4', None, 'C4', 'C#4', None, 'D4'), a + .05, .17, .3); pose(bru, boing(330), a + 1.10, .5, 0, .2); pose(bru, souffle(.7), a + 1.25, .4, 0, .2); pose(bru, vague(.9), a + 1.96, 1.1, -.2, .3); pose(bru, pouf(.4, 60), a + 1.98, .7, 0, .2)
    a = t0('poule2'); pose(bru, cot(430, .09), a + .10, .4); pose(bru, cot(440, .09), a + .26, .4); pose(bru, cot(300, .5, .4), a + .62, .45, 0, .3); notes(('E4', 'D#4', 'D4', 'C#4'), a + .9, .22, .25)
    a, z = t0('vieux2'), t0('lundi'); ac(('C2', 'F#2'), a, z - a + .2, .9, .5); [pose(bru, tic(1500 if k % 2 else 2100), t, .17, .3 * (-1) ** k, .3) for k, t in enumerate(np.arange(a + .3, z - .1, .3))]; pose(mus, grappe([note(x) for x in ('C2', 'C#3', 'F#3', 'G3')], 1.4), a + 2.2, .5, 0, .5)
    a = t0('lundi'); notes(('C4', None, 'Eb4', None, 'G4', None, 'F#4'), a, .2, .24)
    for t, M in ((a + 1.5, ('C2', 'G3', 'C4', 'Eb4')), (t0('mardi'), ('C2', 'Ab3', 'C4', 'F4')), (t0('mercredi'), ('C2', 'C#3', 'F#3', 'C4', 'F#4'))): pose(mus, grappe([note(x) for x in M], 1.7), t, .75, 0, .5); pose(bru, choc(1.1), t, .55, 0, .3); pose(bru, souffle(.3), t - .3, .35)
    ac(('C2', 'F#2', 'C#3'), t0('mercredi'), 2.2, .8, .2); a = t0('droit'); pose(bru, grillons(1.2), a + .3, .12); pose(bru, grince(.35, 210), a + .72, .16, .3, .4); pose(bru, toc(), a + 1.18, .30, .3, .4); pose(bru, grince(.3, 160), a + 1.82, .28, .3, .4); pose(bru, toc(), a + 2.06, .40, .3, .4)
    # la nuit
    a, z = t0('traces'), t0('aube'); pose(bru, grillons(t0('debout') - a), a, .16, .2, .1); pose(bru, grillons(z - t0('peur')), t0('peur'), .10, -.2, .1); pose(bru, cloche(131, 3.), a, .30, 0, .6)
    for k, t in enumerate(np.arange(a + .3, t0('porte') + 1.2, .42)): m = ('A4', 'E5', 'C5', 'E5', 'B4', 'E5', 'D5', 'G#4', 'A4', 'C5', 'E5', 'F5')[k % 12]; pose(mus, lame(note(m), 1.1), t, .20, .3 * (-1) ** k, .5); k % 3 == 0 and pose(mus, corde(note(('A2', 'E2', 'F2', 'E2')[k // 3 % 4]), .8, .2), t, .28, 0, .2)
    [pose(bru, pouf(.12, 105), a + t, .30, .2, .05) for t in np.arange(.2, 3.3, .42)]; ac(('A2', 'E3'), a, 3.6, .55, .8); a = t0('porte'); [pose(bru, pouf(.12, 105), a + t, .3, .2, .05) for t in (.2, .6, 1.)]; [pose(bru, toc(), a + t, 1.0, 0, .35) for t in (2.28, 2.50, 2.72)]
    a = t0('respire'); ac(('F2', 'C3', 'F3', 'A3'), a, 1.9, .7, .4); pose(bru, haleine(1.0), a + 1.85, 1.0, 0, .4); pose(bru, haleine(.9) * .8, a + 2.75, .8, 0, .4); pose(bru, grince(.7, 120), a + 1.95, .22, 0, .4); ac(('C2', 'F#2', 'C#3'), a + 1.9, 1.9, .9, .3)
    a = t0('cligne'); [pose(bru, toc(), a + t, .7, p, .3) for t, p in ((.40, 0), (.44, .4), (.76, 0), (.80, .4))]; [pose(bru, coeur(), a + t, .5, 0, .1) for t in (.1, 1.0)]
    a, z = t0('debout'), t0('bebe'); pose(bru, gronde(2.6), a, .95, 0, .1); [pose(bru, grince(.6, f), a + t, .25, p, .3) for t, f, p in ((.2, 110, -.3), (.8, 140, .3), (1.4, 95, 0))]; pose(bru, choc(1.4), a + .5, .7, 0, .3); [pose(mus, corde(note(m), .3, .2), a + .3 + .14 * k, .22 + .015 * k, 0, .2) for k, m in enumerate(('C3', 'C#3', 'D3', 'Eb3', 'E3', 'F3', 'F#3', 'G3', 'Ab3', 'A3', 'Bb3', 'B3', 'C4', 'C#4', 'D4', 'Eb4'))]; ac(('C2', 'F#2', 'B2'), a, z - a, 1., 1.2); pose(bru, boing(200, .3), a + .55, .35, .3, .2)
    a = t0('bebe'); pose(bru, souffle(.5), a + .75, .3); pose(bru, bebe(.6, 470), a + 1.45, .34, 0, .3); notes(('C5', 'E5', 'G5', 'B5', 'C6', 'E6'), a + 1.62, .06, .22, lame, 1.4); ac(('F2', 'C3', 'A3', 'C4', 'E4'), a + 1.7, 2., .9, .15); [pose(bru, tic(1100), a + t, .15) for t in (1.95, 2.2)]
    a, z = t0('coquille'), t0('montre'); D = [('C2', 'G2', 'E3', 'C4'), ('F2', 'C3', 'A3', 'C4'), ('A1', 'E2', 'C3', 'A3'), ('G1', 'D2', 'B2', 'G3')]; pas = (z - a) / 4
    for k, M in enumerate(D): ac(M, a + k * pas, pas + .3, .75, .2); notes([('E5', 'G5', 'C6'), ('F5', 'A5', 'C6'), ('E5', 'A5', 'C6'), ('D5', 'G5', 'B5')][k], a + k * pas + .1, .4, .17, lame, 1.2)
    pose(bru, bebe(.35, 620), a + .9, .2, .1, .3); [pose(bru, pouf(.18, 90), a + t, .35, 0, .1) for t in np.arange(.15, 2.5, .35)]; a = t0('peur'); [pose(bru, pouf(.3, 60), a + t, .28, .5, .5) for t in (.55, .95, 1.35)]; pose(bru, bebe(.7, 430, -.5), a + 1.75, .25, 0, .3); [pose(bru, coeur(), a + t, .5, 0, .1) for t in (.2, .8, 1.4, 2.0)]; pose(bru, bebe(.4, 560), a + 3.25, .22, 0, .3)
    # les essais
    a = t0('montre'); rit(a, t0('essai2') + .92, 0, .9); pose(bru, boing(300), a + .52, .45, -.3, .2); pose(bru, pouf(), a + 1.17, .5, -.3, .1); a = t0('essai1'); pose(bru, boing(150, .3), a + .50, .5, 0, .2); pose(bru, pouf(.35, 50), a + .80, .95, 0, .2); a = t0('essai2'); pose(bru, boing(135, .5), a + .38, .55, 0, .2); pose(bru, choc(1.2), a + .93, 1.0, 0, .3); pose(bru, bebe(.5, 380, -.6), a + 1.25, .35, 0, .3); a = t0('essai91'); [pose(bru, haleine(.7), a + t, .6, 0, .2) for t in (.1, 1.55)]; notes(('G4', None, 'F#4', None, 'F4', None, 'E4'), a + .1, .24, .26); pose(bru, bebe(.8, 330, -.4), a + 1.3, .22, 0, .3)
    a = t0('aube'); ac(('C2', 'G2', 'C3', 'E3', 'G3', 'C4', 'E4'), a, 2., 1.1, .7); [pose(bru, oiseau(), a + t, .16, p, .4) for t, p in ((.1, -.5), (.32, -.4), (.9, .5), (1.1, .5), (1.28, .4))]; notes(('G4', 'C5', 'E5', 'G5'), a + .5, .16, .2, lame, 1.4)
    # midi : tout s'arrête, puis le saut
    a = t0('foule2'); pose(bru, cloche(262), a, .8, 0, .6); ac(('G1', 'D2', 'G2'), a, 5., .7, 1.); [pose(bru, coeur(), t, .55 + .05 * k, 0, .1) for k, t in enumerate(np.arange(a + .45, t0('trois') - .1, .5))]
    for n, m in (('trois', 'G3'), ('deux', 'A3'), ('un', 'B3')): pose(bru, choc(.8), t0(n), .5, 0, .3); pose(mus, grappe([note(m) - 12, note(m), note(m) + 12], 1.), t0(n) + .02, .6, 0, .4); pose(bru, souffle(.2), t0(n) - .2, .3)
    a = t0('saut'); pose(bru, grince(.4, 90), a + .05, .3, 0, .2); pose(bru, boing(95, .8), a + .48, .85, 0, .3); pose(bru, souffle(1.1), a + .62, .7, 0, .3); pose(bru, choc(2.2), a + 1.73, 1.35, 0, .4); pose(bru, pouf(.6, 34), a + 1.73, 1.0, 0, .1); pose(bru, gronde(1.2), a + 1.75, .8, 0, .1); notes(('G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F#5', 'G5'), a + .62, .13, .2, lame, .8); [pose(bru, boing(260 + 50 * k, .4), a + 1.80 + .03 * k, .13, .5 * (-1) ** k, .2) for k in range(7)]; pose(bru, caquet(), a + 1.95, .32, -.3, .2)
    a = a + 1.75; G = [('C2', 'G2', 'E3', 'C4', 'G4'), ('G1', 'D2', 'D3', 'B3', 'G4'), ('A1', 'E2', 'E3', 'C4', 'A4'), ('F1', 'C2', 'F3', 'A3', 'C5')]; z = t0('zero') + 1.45; n = int(round((z - a) / (b * 2))); pas = (z - a) / n; H_ = ['G5', 'C6', 'B5', 'G5', 'A5', 'C6', 'A5', 'F5']
    for k in range(n): M = G[k % 4]; t = a + k * pas; ac(M, t, pas + .3, 1.05 if k * pas < 3.4 else .75, .04); pose(mus, basse(note(M[0]) + 12, .5), t, .5, 0, .05); [pose(mus, caisse(), t + d, .8, 0, .1) for d in (0, pas / 2) if k * pas < 3.4]; k * pas < 3.4 and pose(mus, clap(), t + pas / 2, .35, .1, .2); [pose(mus, lame(note(H_[(2 * k + j) % 8]), 1.), t + j * pas / 2, .24, .2, .35) for j in range(2)]; [pose(mus, corde(note(M[2 + j % 3]) + 12, .4, .2), t + j * pas / 4, .16, .3 * (-1) ** j, .2) for j in range(4)]
    a = t0('sourire'); pose(bru, appel(2.4) * .8, a + .3, .40, 0, .9); pose(bru, vague(2.2), a, .35, 0, .3); a = t0('zero'); ac(('F2', 'C3', 'A3', 'C4', 'E4'), a + 1.45, 1.2, 1., .1); ac(('C2', 'G2', 'C3', 'E4', 'G4', 'C5'), a + 2.5, 1.4, 1.1, .06); notes(('C6', 'E6', 'G6', 'C7'), a + 2.12, .07, .30, lame, 1.6); pose(bru, choc(1.), a + 2.1, .35, 0, .3)
    a = t0('final'); rit(a + .15 - .0, fin('final') - .05, 0, 1.1); pose(bru, cloche(262), a, .35, 0, .4)
    for j in range(4): t = a + (1.04 - .55) + 1.04 * j - .02; t < fin('final') and (pose(bru, pouf(), t, .75, 0, .1), pose(bru, choc(.9), t, .5, 0, .2), pose(bru, boing(120, .4), t + .2, .22, -.2, .2))
    pose(bru, caquet(), a + 1.2, .2, .4, .1)
    # la nuit dernière
    a = t0('fin'); pose(bru, grillons(1.95), a, .2, .2, .1); pose(bru, vague(2.), a, .22, 0, .2); ac(('A2', 'E3'), a, 1.9, .4, .5); notes(('A4', None, 'E4'), a + .1, .4, .16, lame, 1.4); pose(bru, choc(2.4), a + 1.9, 1.3, 0, .7); pose(bru, pouf(.7, 30), a + 1.9, 1.1, 0, .2); pose(bru, gronde(2.2), a + 1.95, .55, 0, .1); pose(bru, vague(2.4), a + 2.1, .6, 0, .4); ac(('C2', 'F#2', 'C#3', 'G3'), a + 2.6, total - a - 2.55, 1.2, .9); pose(mus, grappe([note(x) for x in ('C2', 'C#3', 'F#3', 'G3', 'C#4')], 1.2), a + 3.6, 1., 0, .4); pose(bru, tic(), a + 3.62, .5)
    [pose(bru, souffle(.12), t0(q) - .10, .20, 0, .05) for q in ('qui', 'boul2', 'pech2', 'poule2', 'vieux2', 'droit', 'coquille', 'peur', 'montre', 'essai1', 'essai91', 'vol')]

def composer(dossier):
    P = {p['nom']: p for p in fiches()}; t0 = lambda n: P[n]['debut'] / 60; fin = lambda n: (P[n]['debut'] + P[n]['n']) / 60; total = max(p['debut'] + p['n'] for p in P.values()) / 60; n = int(FE * total); mus, bru, voi = (np.zeros((n + FE * 4, 2)) for _ in range(3)); renvoi = np.zeros((n + FE * 4, 2))
    def pose(bus, y, t, g=1., pan=0., rev=.15): i = int(round(t * FE)); i < 0 and (y := y[-i:]) is not None; i = max(0, i); s = np.c_[y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)] * g * 1.2; e = min(len(bus), i + len(y)); bus[i:e] += s[:e - i]; renvoi[i:e] += s[:e - i] * rev
    # --- musique : pizzicati joueurs, puis plus rien, puis la révélation
    b = .52; dep = .312 - b; stop = t0('midi') + .95; G = [('C3', 'E4', 'G4', 'C5'), ('G2', 'D4', 'G4', 'B4'), ('A2', 'E4', 'A4', 'C5'), ('F2', 'F4', 'A4', 'C5')]; MEL = ['G5', None, 'E5', 'G5', 'A5', None, 'G5', None, 'E5', None, 'C5', 'D5', 'E5', 'D5', 'C5', None, 'C6', None, 'B5', 'A5', 'G5', None, 'E5', None, 'F5', 'E5', 'D5', 'C5', 'D5', None, 'G5', None]
    def ritournelle(a, z, k0=0, fort=1.):
        k = k0; t = a
        while t < z - .02:
            q = k % 8; acc = [note(x) for x in G[(k // 8) % 4]]
            if t >= -.01:
                if q in (0, 4): pose(mus, basse(acc[0] if q == 0 else acc[0] + 7 - 12 * (acc[0] > 45), .3), t, .42 * fort, 0, .03); pose(mus, caisse(), t, .5 * fort, 0, .02)
                if q % 2: [pose(mus, corde(m, .5, .25), t + .006 * j, .20 * fort, .25 * (j - 1), .2) for j, m in enumerate(acc[1:])]
                if q in (2, 6): pose(mus, clap(), t, .26 * fort, .1, .2)
                pose(mus, maracas(.9 if q % 2 else .5), t, .22 * fort, -.4, .05); m = MEL[k % 32]
                if m: pose(mus, lame(note(m), .7), t, .27 * fort, .15, .25); pose(mus, corde(note(m) - 12, .4, .2), t, .20 * fort, -.15, .2)
            k += 1; t += b / 2
    ritournelle(dep, stop)
    suite(dict(pose=pose, mus=mus, bru=bru, t0=t0, fin=fin, ritournelle=ritournelle, b=b, total=total))
    a, z = t0('regards'), t0('choc'); pose(mus, nappe([note('C2'), note('F#2')], z - a + .3, .6), a + .35, 1.0, 0, .4)
    for k, t in enumerate(np.arange(a + .55, t0('tremble'), .26)): pose(bru, tic(1500 if k % 2 else 2100), t, .20, .3 * (-1) ** k, .3)
    for k, t in enumerate(np.arange(t0('course'), t0('choc') - .02, .13)): pose(mus, corde(note(('C3', 'C3', 'Eb3', 'C3', 'F#3', 'C3', 'G3', 'Ab3', 'C4', 'B3', 'C4')[k % 11]), .3, .2), t, .30 + .02 * k, .2 * (-1) ** k, .15); k % 2 == 0 and pose(mus, caisse(), t, .5, 0, .05)
    pose(bru, souffle(1.0), t0('tete') - 1.0, .55, 0, .3); pose(bru, choc(), t0('tete') + .02, 1.05, 0, .5); pose(bru, appel(2.7), t0('tete') + .12, .75, 0, .9)
    a = t0('ile'); acc = [('C2', 'C3', 'G3', 'E4', 'G4', 'C5'), ('Ab1', 'Ab2', 'Eb3', 'C4', 'Ab4', 'C5'), ('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'Bb4')]; pose(bru, choc(1.6), a, .85, 0, .4)
    for k, (c, t, d) in enumerate(zip(acc, (0, .9, 1.55), (1.0, .75, 1.1))): ms = [note(x) for x in c]; pose(mus, nappe(ms[1:], d + .25, .04), a + t, 1.25, 0, .5); pose(mus, basse(ms[0] + 12, d), a + t, .6, 0, .05); pose(mus, caisse(), a + t, .9, 0, .1); [pose(mus, lame(ms[j] + 12, 1.), a + t + .09 * i, .16, .3 * (-1) ** i, .4) for i, j in enumerate((3, 4, 5, 4, 3))]
    a = t0('oeil'); pose(mus, nappe([note('C2'), note('G2')], 1.9, .2), a, .9, 0, .4); [pose(bru, pouf(.3, 48), a + t, .8, 0, .1) for t in (.12, .34, .82)]; pose(bru, filtre(souffle(.5), 900), a + .1, .8, 0, .2); pose(bru, lame(note('E6'), 1.6), a + .95, .55, 0, .5); pose(bru, lame(note('B5'), 1.6), a + 1.05, .45, 0, .5); pose(bru, tic(), a + .95, .5)
    a = t0('saute'); [pose(mus, corde(note(m), .4, .2), a + t, .34, 0, .2) for t, m in ((.10, 'C4'), (.36, 'G3'), (.62, 'C4'), (.9, 'E4'), (1.0, 'F4'), (1.10, 'F#4'), (1.36, 'G4'), (1.62, 'G3'), (1.88, 'C5'))]
    z = t0('encore'); [pose(mus, corde(note(m), .3, .2), z - (6 - k) * b / 4 - (b - .312) + .0, .30 + .03 * k, 0, .2) for k, m in enumerate(('G4', 'A4', 'B4', 'C5', 'D5', 'E5'))]; pose(bru, souffle(.55), z - .55, .5, 0, .1)
    # --- bruitages calés sur les gestes
    pose(bru, cloche(262), .0, .42, 0, .4); [pose(bru, pouf(), t, .75, 0, .1) for t in (.312, 1.352)]; [pose(bru, pouf(.25, 95), t + d, .3, p, .1) for t in (.312, 1.352) for d, p in ((.015, -.5), (.03, .5), (.045, 0))]; [pose(bru, souffle(.3, False), t, .35, 0, .1) for t in (.46, 1.50)]; pose(bru, caquet(), .75, .22, -.5, .1)
    a = t0('sauf'); [pose(bru, pouf(), a + t, .35, 0, .1) for t in (.5, 1.5)]; [pose(bru, tic(900), a + t, .22, 0, .2) for t in (.62,)]
    for nm, f in (('boulanger', 260), ('pecheur', 330)): pose(bru, boing(f), t0(nm) + .16, .42, 0, .2); pose(bru, pouf(), t0(nm) + .76, .6, 0, .1)
    pose(bru, boing(520, .35), t0('poule') + .18, .34, 0, .2); pose(bru, caquet(), t0('poule') + .22, .50, .1, .15); pose(bru, pouf(.2, 110), t0('poule') + 1.0, .4, 0, .1); pose(bru, boing(180, .25), t0('question') + .32, .16, .2, .2)
    a = t0('midi'); pose(bru, cloche(262), a + .55, .75, 0, .6); [pose(bru, boing(240 + 45 * k, .4), a + .80 + .008 * k, .11, .4 * (-1) ** k, .2) for k in range(5)]; [pose(bru, pouf(.3, 60 + 12 * k), a + 1.42 + .012 * k, .45, .4 * (-1) ** k, .15) for k in range(4)]
    a = t0('regards'); pose(bru, souffle(.26, False), a + .40, .8, 0, .2); pose(mus, grappe([note(x) for x in ('C2', 'C#3', 'F#3', 'G3')], 1.8), a + .52, .75, 0, .5)
    a = t0('tremble'); pose(bru, gronde(t0('course') - a + .4), a + .28, .75, 0, .1); [pose(bru, pouf(.25, 80), a + t, .5, 0, .2) for t in (.42, .74, 1.02, 1.28)]; pose(bru, caquet() * .8, a + .75, .35, .4, .1); pose(bru, vague(1.7), t0('plage') - .15, 1.0, 0, .25)
    [pose(bru, pouf(.12, 120), t, .42, 0, .05) for t in np.arange(t0('course') + .06, fin('course') - .05, .185)]; pose(bru, gronde(1.4), t0('choc') - .1, .55, 0, .1); pose(bru, souffle(.5), t0('choc') + .1, .25)
    a = t0('saute'); pose(bru, boing(280), a + .18, .42, 0, .2); pose(bru, pouf(), a + .66, .6, 0, .1); pose(bru, boing(380), a + 1.33, .46, 0, .2); pose(bru, pouf(), a + 1.80, .6, 0, .1); pose(bru, tic(1200), a + .92, .2); pose(bru, tic(1000), a + 1.05, .2)
    [pose(bru, souffle(.12), t0(q) - .10, .22, 0, .05) for q in ('sauf', 'boulanger', 'pecheur', 'poule', 'question', 'ancien', 'course')]
    # --- voix : nette, proche, au-dessus de tout
    for p in P.values():
        for k, d in p['voix']:
            with wave.open(str(dossier / f'voix/{k:02d}.wav')) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.; x = resample_poly(x, 147, 80)
            x = filtre(x, 95, 'high'); x = x + .35 * filtre(x, (2600, 7000), 'band'); e = np.sqrt(fftconvolve(x ** 2, np.ones(900) / 900, 'same') + 1e-7); x = x * np.minimum(3., (.17 / e) ** .45); x = np.tanh(x * 1.5 / np.abs(x).max()) * .8; t = P[p['nom']]['debut'] / 60 + d; pose(voi, x, t, .86, 0, .03)
    R = salle(); hall = np.stack([fftconvolve(renvoi[:, c], R[:, c])[:len(renvoi)] for c in (0, 1)], 1); e = np.abs(voi).max(1); k = int(FE * .12); e = fftconvolve(np.minimum(1, e * 4), np.hanning(2 * k) / k, 'same')[:, None]; duc = 1 - .52 * np.clip(e, 0, 1); x = mus * .80 * duc + bru * .85 * (1 - .28 * np.clip(e, 0, 1)) + hall * 1.1 * duc + voi * 1.05
    y = x[:n]; y[-int(.05 * FE):] *= np.linspace(1, 0, int(.05 * FE))[:, None]
    y = np.tanh(y * 1.12) ; return y / max(1e-9, np.abs(y).max()) * .93

if __name__ == '__main__':
    y = composer(Path(sys.argv[1])); w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(FE); w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close(); print(round(len(y) / FE, 2), 's')
