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

def composer(dossier):
    P = {p['nom']: p for p in fiches()}; t0 = lambda n: P[n]['debut'] / 60; fin = lambda n: (P[n]['debut'] + P[n]['n']) / 60; total = fin('boucle'); n = int(FE * total); mus, bru, voi = (np.zeros((n + FE * 4, 2)) for _ in range(3)); renvoi = np.zeros((n + FE * 4, 2))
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
    a, z = t0('regards'), t0('choc'); pose(mus, nappe([note('C2'), note('F#2')], z - a + .3, .6), a + .35, 1.0, 0, .4)
    for k, t in enumerate(np.arange(a + .55, t0('tremble'), .26)): pose(bru, tic(1500 if k % 2 else 2100), t, .20, .3 * (-1) ** k, .3)
    for k, t in enumerate(np.arange(t0('course'), t0('choc') - .02, .13)): pose(mus, corde(note(('C3', 'C3', 'Eb3', 'C3', 'F#3', 'C3', 'G3', 'Ab3', 'C4', 'B3', 'C4')[k % 11]), .3, .2), t, .30 + .02 * k, .2 * (-1) ** k, .15); k % 2 == 0 and pose(mus, caisse(), t, .5, 0, .05)
    pose(bru, souffle(1.0), t0('tete') - 1.0, .55, 0, .3); pose(bru, choc(), t0('tete') + .02, 1.05, 0, .5); pose(bru, appel(2.7), t0('tete') + .12, .75, 0, .9)
    a = t0('ile'); acc = [('C2', 'C3', 'G3', 'E4', 'G4', 'C5'), ('Ab1', 'Ab2', 'Eb3', 'C4', 'Ab4', 'C5'), ('Bb1', 'Bb2', 'F3', 'D4', 'F4', 'Bb4')]; pose(bru, choc(1.6), a, .85, 0, .4)
    for k, (c, t, d) in enumerate(zip(acc, (0, .9, 1.55), (1.0, .75, 1.1))): ms = [note(x) for x in c]; pose(mus, nappe(ms[1:], d + .25, .04), a + t, 1.25, 0, .5); pose(mus, basse(ms[0] + 12, d), a + t, .6, 0, .05); pose(mus, caisse(), a + t, .9, 0, .1); [pose(mus, lame(ms[j] + 12, 1.), a + t + .09 * i, .16, .3 * (-1) ** i, .4) for i, j in enumerate((3, 4, 5, 4, 3))]
    a = t0('oeil'); pose(mus, nappe([note('C2'), note('G2')], 1.9, .2), a, .9, 0, .4); [pose(bru, pouf(.3, 48), a + t, .8, 0, .1) for t in (.12, .34, .82)]; pose(bru, filtre(souffle(.5), 900), a + .1, .8, 0, .2); pose(bru, lame(note('E6'), 1.6), a + .95, .55, 0, .5); pose(bru, lame(note('B5'), 1.6), a + 1.05, .45, 0, .5); pose(bru, tic(), a + .95, .5)
    a = t0('saute'); [pose(mus, corde(note(m), .4, .2), a + t, .34, 0, .2) for t, m in ((.10, 'C4'), (.36, 'G3'), (.62, 'C4'), (.9, 'E4'), (1.0, 'F4'), (1.10, 'F#4'), (1.36, 'G4'), (1.62, 'G3'), (1.88, 'C5'))]
    z = total; [pose(mus, corde(note(m), .3, .2), z - (6 - k) * b / 4 - (b - .312) + .0, .30 + .03 * k, 0, .2) for k, m in enumerate(('G4', 'A4', 'B4', 'C5', 'D5', 'E5'))]; pose(bru, souffle(.55), z - .55, .5, 0, .1)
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
    y = x[:n]; q = min(len(x) - n, n); y[:q] += x[n:n + q] * .8                 # la fin de l'écho retombe au début : la boucle ne s'entend pas
    y = np.tanh(y * 1.12) ; return y / max(1e-9, np.abs(y).max()) * .93

if __name__ == '__main__':
    y = composer(Path(sys.argv[1])); w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(FE); w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close(); print(round(len(y) / FE, 2), 's')
