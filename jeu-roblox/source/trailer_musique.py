"""Musique du trailer, entièrement calculée ici (aucun son emprunté) : `python trailer_musique.py sortie.wav [durée]`.
120 battements/min : un temps = 0,5 s = 12 images. Les plans changent aux temps 8, 14, 20, 26, 32, 38, 42, 46 et 52 ; le titre arrive au temps 60."""
import sys, wave, numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve

FE, T = 44100, .5; r = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
NOM = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def note(s): n = NOM[s[0]]; s = s[1:]; d = s.count('#') - s.count('b'); return 12 * (int(s.strip('#b')) + 1) + n + d
filtre = lambda x, f, t='low', o=2: sosfilt(butter(o, f, t, fs=FE, output='sos'), x)

def corde(m, d, dur=.5, doux=.5):
    """Corde pincée (Karplus-Strong) : un ukulélé."""
    n = int(FE * d); p = FE / hz(m) - .5; k = int(p); b = np.zeros(n); e = r.uniform(-1, 1, k); e = np.convolve(np.r_[e, e], np.ones(3) / 3, 'same')[:k]; b[:k] = e * (1 - doux) + np.roll(e, 1) * doux; fr = p - k; g = .5 * .996 ** (1 + 40 / hz(m) * 8 * (1 - dur)); a = np.zeros(k + 3); a[0] = 1; a[k] = -g * (1 - fr) * 1.; a[k + 1] = -g * 1.; a[k + 2] = -g * fr
    y = lfilter([1], a, b); return filtre(y, 5200) * np.minimum(1, (n - np.arange(n)) / (FE * .03))
def lame(m, d, brillant=1.):
    """Lame frappée : marimba dans le grave, glockenspiel dans l'aigu."""
    t = np.arange(int(FE * d)) / FE; f = hz(m); y = np.sin(2 * np.pi * f * t) * np.exp(-t * (3.2 if m > 76 else 5.5)) + .28 * brillant * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 14) + .1 * brillant * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 32); return y * np.minimum(1, t / .002)
def nappe(ms, d, att=.5):
    t = np.arange(int(FE * d)) / FE; y = 0
    for m in ms:
        for dt in (-.07, .0, .08): f = hz(m + dt); ph = r.uniform(0, 6.28); vib = .0025 * np.sin(2 * np.pi * 4.8 * t + ph); y = y + sum(np.sin(2 * np.pi * f * h * (t + vib / 40) + ph * h) / h ** 1.6 for h in range(1, 7))
    return filtre(y, 2400) * np.minimum(1, t / att) * np.minimum(1, (d - t) / .35) / len(ms) / 3
def basse(m, d): t = np.arange(int(FE * d)) / FE; f = hz(m); return np.tanh(1.4 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5))) * np.minimum(1, t / .006) * np.exp(-t * 1.5) * np.minimum(1, (d - t) / .04)
def caisse(): t = np.arange(int(FE * .34)) / FE; return np.sin(2 * np.pi * (48 * t + 5.2 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11)
def clap(): t = np.arange(int(FE * .24)) / FE; return filtre(r.normal(0, 1, len(t)), (900, 4800), 'band') * (np.exp(-t * 26) + .7 * np.exp(-((t - .012) * 210) ** 2) + .6 * np.exp(-((t - .024) * 210) ** 2)) * .5
def maracas(f=1.): t = np.arange(int(FE * .07)) / FE; return filtre(r.normal(0, 1, len(t)), 6500, 'high') * np.exp(-t * 62) * np.minimum(1, t / .004) * f
def souffle(d, monte=True): n = int(FE * d); t = np.linspace(0, 1, n); x = r.normal(0, 1, n); return (filtre(x, (700, 5200), 'band') * t ** 2.4 if monte else filtre(x, (300, 3600), 'band') * (1 - t) ** 3) * .5
def mer(d): n = int(FE * d); t = np.arange(n) / FE; x = filtre(r.normal(0, 1, n), (180, 1500), 'band'); h = filtre(r.normal(0, 1, n), 3000, 'high') * .25; v = .45 + .55 * np.sin(2 * np.pi * t / 4.6 - 1.3) ** 2; return (x + h * v) * v * .4

ACC = {'D': 'D3 A3 D4 F#4', 'G': 'G3 B3 D4 G4', 'Bm': 'B2 F#3 B3 D4', 'Em': 'E3 G3 B3 E4', 'A': 'A2 E3 A3 C#4', 'D/F#': 'F#3 A3 D4 A4', 'Asus': 'A2 E3 A3 D4'}
GRILLE = [('D', 4), ('G', 4), ('D', 4), ('G', 2), ('A', 2), ('Bm', 4), ('G', 4), ('Em', 4), ('A', 2), ('Bm', 2), ('G', 4), ('D/F#', 4), ('Em', 4), ('Asus', 2), ('A', 2), ('Bm', 2), ('A', 2), ('D', 2), ('D/F#', 2), ('G', 2), ('A', 2), ('D', 8)]
# mélodie : (temps, note, longueur en temps)
CHANT = [(8, 'F#5', 1), (9, 'A5', .5), (9.5, 'B5', .5), (10, 'A5', 1.5), (12, 'B5', .5), (12.5, 'A5', .5), (13, 'G5', .5), (13.5, 'E5', .5), (14, 'C#5', 1), (15, 'E5', 1), (16, 'F#5', 1), (17, 'D5', .5), (17.5, 'E5', .5), (18, 'F#5', 1.5), (20, 'G5', .5), (20.5, 'F#5', .5), (21, 'E5', .5), (21.5, 'D5', .5), (22, 'B4', 1.5),
         (24, 'E5', .5), (24.5, 'F#5', .5), (25, 'G5', .5), (25.5, 'B5', .5), (26, 'A5', 1), (28, 'C#6', 1), (30, 'B5', 1.5), (38, 'A5', 1), (39, 'F#5', 1), (40, 'D5', 1.5), (42, 'G5', 1), (43, 'E5', 1), (44, 'A5', 1.5), (46, 'E5', .5), (46.5, 'F#5', .5), (47, 'G5', .5), (47.5, 'A5', .5), (48, 'B5', .5), (48.5, 'C#6', .5), (49, 'D6', .5), (49.5, 'E6', .5),
         (52, 'F#6', 1), (53, 'E6', .5), (53.5, 'D6', .5), (54, 'A5', 1.5), (56, 'B5', .5), (56.5, 'D6', .5), (57, 'D6', .5), (57.5, 'B5', .5), (58, 'E6', 1), (59, 'C#6', 1), (60, 'D6', 4)]

def compose(duree):
    n = int(FE * duree); sec = np.zeros((n, 2)); hum = np.zeros((n, 2))
    def pose(y, b, g=1., pan=0., rev=.25):
        i = int(b * T * FE); y = y[:max(0, n - i)] * g; s = np.c_[y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)]; sec[i:i + len(y)] += s; hum[i:i + len(y)] += s * rev
    b = 0
    for a, L in GRILLE:
        ms = [note(x) for x in ACC[a].split()]; fort = .55 if b < 8 else (.75 if 32 <= b < 46 else 1.); pose(nappe(ms, L * T + .4, .9 if b < 8 else .25), b, .30 if b < 52 else .42, 0, .5)
        for k in range(int(L * 2)):                                   # arpège au ukulélé, en croches
            if b >= 60 and k > 6: break
            q = [0, 2, 1, 3, 2, 3, 1, 2][k % 8]; pose(corde(ms[q] + 12 * (b >= 52 and k % 4 == 3), 1.3, .7), b + k / 2 + r.uniform(0, .012), .34 * fort * (1.15 if k % 2 == 0 else .85), -.35 + .1 * (k % 2), .22)
            if 8 <= b < 60 and k % 4 == 2 and not 32 <= b < 38: [pose(corde(m + 12, .5, .3), b + k / 2 + j * .018, .15, .4, .2) for j, m in enumerate(ms[1:])]
        if b >= 8:
            g = ms[0] - 12 if ms[0] - 12 >= 33 else ms[0]
            for k in np.arange(0, min(L, 4), 2 if b < 60 else 4): pose(basse(g, (1.6 if b < 60 else 5) * T), b + k, .34, 0, .05); b < 60 and pose(basse(g + 7 if k else g, .4 * T), b + k + 1.5, .22, 0, .05)
        b += L
    for t0, m, L in CHANT: m = note(m); pose(lame(m, 1.6), t0, .23 if t0 < 60 else .3, .22, .5); pose(lame(m - 12, 1.), t0, .20, .1, .3); t0 >= 52 and pose(lame(m + 12, 1.4), t0, .07, -.3, .6)
    for t in np.arange(8, 60, 1.):                                    # percussions ; elles se taisent dans la forêt, puis reviennent
        calme = 32 <= t < 38
        if not calme and t % 2 == 0: pose(caisse(), t, .62, 0, .03)
        if not calme and t >= 14 and t % 2 == 1: pose(clap(), t, .30, .08, .25)
        if t >= 50 and t < 52: [pose(clap(), t + j / 4, .10 + .05 * (t - 50) + .03 * j, 0, .2) for j in range(4)]
        for j in (0, .5): pose(maracas(1. if j else .55), t + j, .16 if calme else .24, .45, .1)
        if t >= 52: [pose(maracas(.5), t + j, .2, -.45, .1) for j in (.25, .75)]
    for t0 in (8, 52, 60): pose(souffle(2 * T * 1.2), t0 - 2.4, .24 if t0 != 8 else .16, 0, .3); pose(souffle(1.5, False), t0, .26, 0, .5); pose(caisse(), t0, .4, 0, .2)
    for j, m in enumerate(('D5', 'F#5', 'A5', 'D6', 'F#6', 'A6')): pose(lame(note(m), 2.4), 60 + j * .125, .13, -.4 + .16 * j, .7)
    m1 = mer(duree); m2 = mer(duree); t = np.arange(n) / FE; v = np.interp(t, [0, .6, 3.4, 5, 12.8, 13.2, 15.6, 16.4, 20.8, 21.3, 22.8, 23.4, 29.5, 31, duree], [0, .3, .26, .04, .04, .13, .13, .03, .03, .12, .12, .03, .03, .12, .16]); sec += np.c_[m1, m2] * v[:, None]
    k = int(FE * 1.9); t = np.arange(k) / FE; ir = np.c_[filtre(r.normal(0, 1, k), 5200), filtre(r.normal(0, 1, k), 5200)] * (np.exp(-t * 3.4) * np.minimum(1, t / .012))[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); mix = sec + .55 * np.c_[[fftconvolve(hum[:, c], ir[:, c])[:n] for c in (0, 1)]].T
    mix = np.c_[filtre(mix[:, 0], 32, 'high'), filtre(mix[:, 1], 32, 'high')]; mix *= .92 / np.percentile(np.abs(mix), 99.95); mix = np.tanh(mix * 1.05) * .89; t = np.arange(n) / FE; return mix * np.clip((duree - t) / 1.6, 0, 1)[:, None]

if __name__ == '__main__':
    d = float(sys.argv[2]) if len(sys.argv) > 2 else 34.; y = compose(d)
    with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(FE); w.writeframes((y * 32767).astype('<i2').tobytes())
    e = [round(float(np.sqrt((y[int(a * FE):int((a + 2) * FE)] ** 2).mean())), 3) for a in np.arange(0, d - 1.9, 2)]; print(f'{d} s, crête {np.abs(y).max():.2f}, niveau par tranche de 2 s : {e}')
