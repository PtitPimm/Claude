"""La musique du jeu : do majeur, 120 à la minute (une mesure = 2 s pile). Jouée par de vrais instruments échantillonnés.

Le motif, « mi - sol - DO ! » (deux petites notes qui rebondissent puis une longue qui s'envole),
revient partout : thème, zones, suspense et jingles.
Les 5 zones jouent la même mélodie sur les mêmes accords : on passe de l'une à l'autre sans casser la phrase.
"""
import numpy as np
from sons_outils import SR, instruments, stereo, filtre, reverbe, lufs, melange, echo

PAS = 60 / 120 / 4   # une double croche
MESURE = 16 * PAS

# ---------- l'écriture. (position en doubles croches, hauteur, durée) par mesure ----------
CHANT_A = [
    [(0, 76, 2), (2, 79, 2), (4, 84, 5), (10, 83, 2), (12, 79, 4)],
    [(0, 74, 2), (2, 79, 2), (4, 83, 5), (10, 81, 2), (12, 79, 4)],
    [(0, 72, 2), (2, 76, 2), (4, 81, 5), (10, 79, 2), (12, 76, 4)],
    [(0, 77, 3), (3, 76, 3), (6, 77, 2), (8, 81, 4), (12, 79, 4)],
    [(0, 76, 2), (2, 79, 2), (4, 84, 5), (10, 83, 2), (12, 79, 4)],
    [(0, 74, 2), (2, 79, 2), (4, 83, 5), (10, 84, 2), (12, 86, 4)],
    [(0, 86, 3), (3, 84, 3), (6, 81, 2), (8, 83, 3), (11, 81, 3), (14, 79, 2)],
    [(0, 84, 6), (8, 79, 2), (10, 84, 3)],
]
CHANT_B = [
    [(0, 81, 6), (6, 79, 2), (8, 77, 4), (12, 76, 4)],
    [(0, 74, 6), (6, 76, 2), (8, 79, 8)],
    [(0, 79, 6), (6, 77, 2), (8, 76, 4), (12, 74, 4)],
    [(0, 72, 6), (6, 74, 2), (8, 76, 8)],
    [(0, 77, 3), (3, 76, 3), (6, 77, 2), (8, 81, 8)],
    [(0, 79, 3), (3, 77, 3), (6, 79, 2), (8, 83, 8)],
    [(0, 84, 4), (4, 83, 4), (8, 79, 4), (12, 76, 4)],
    [(0, 72, 6), (6, 74, 2), (8, 71, 7)],
]
# accords : (position, basse, notes)
DO, SOL_SI, LA, FA = (36, (60, 64, 67, 72)), (35, (59, 62, 67, 71)), (33, (60, 64, 67, 69)), (41, (60, 65, 69, 72))
RE, SOL, MI, FA7, SOL4 = (38, (60, 65, 69, 74)), (43, (59, 62, 67, 71)), (40, (59, 62, 64, 67)), (41, (60, 64, 65, 69)), (43, (60, 62, 67, 72))
ACCORDS_A = [[(0, DO)], [(0, SOL_SI)], [(0, LA)], [(0, FA)], [(0, DO)], [(0, SOL_SI)], [(0, RE), (8, SOL)], [(0, DO), (12, SOL)]]
ACCORDS_B = [[(0, FA7)], [(0, SOL)], [(0, MI)], [(0, LA)], [(0, RE)], [(0, SOL)], [(0, DO)], [(0, SOL4), (8, SOL)]]
ACCORDS_C = [[(0, LA)], [(0, LA)], [(0, FA)], [(0, SOL)], [(0, FA)], [(0, SOL)], [(0, LA)], [(0, SOL4), (8, SOL)]]

def ligne(chant, mesure=0, force=100, octave=0, lie=.95):
    """la mélodie, avec des appuis comme un vrai joueur : fort sur les longues"""
    return [(mesure * 16 + 16 * m + p, h + 12 * octave, d * lie, force + (8 if d >= 4 else 0) - (6 if p % 4 else 0)) for m, notes in enumerate(chant) for p, h, d in notes]

def plaque(accords, mesure, rythme, force=80, octave=0, voix=(0, 1, 2, 3), gratte=0.0):
    """les accords, joués sur un rythme = [(position, durée)]"""
    sortie = []
    for m, a in enumerate(accords):
        for p, d in rythme:
            _, (_, notes) = [x for x in a if x[0] <= p][-1]
            for k, v in enumerate(voix):
                sortie.append(((mesure + m) * 16 + p + k * gratte, notes[v % len(notes)] + 12 * octave, d, force - 3 * k + (6 if p % 8 == 0 else 0)))
    return sortie

def tenue(accords, mesure, force=80, octave=0, voix=(0, 1, 2, 3)):
    sortie = []
    for m, a in enumerate(accords):
        for i, (p, (_, notes)) in enumerate(a):
            fin = a[i + 1][0] if i + 1 < len(a) else 16
            sortie += [((mesure + m) * 16 + p, notes[v] + 12 * octave, fin - p - .1, force) for v in voix]
    return sortie

def arpege(accords, mesure, dessin, pas=2, force=80, octave=1, duree=2):
    sortie = []
    for m, a in enumerate(accords):
        for k in range(16 // pas):
            _, (_, notes) = [x for x in a if x[0] <= k * pas][-1]
            v = dessin[k % len(dessin)]
            if v is not None:
                sortie.append(((mesure + m) * 16 + k * pas, notes[v % 4] + 12 * (v // 4) + 12 * octave, duree, force + (8 if k % 4 == 0 else 0)))
    return sortie

def basse(accords, mesure, dessin, force=95, octave=0):
    """dessin = (position, intervalle, durée)"""
    sortie = []
    for m, a in enumerate(accords):
        for p, q, d in dessin:
            f = [x for x in a if x[0] <= p][-1][1][0] + 12 * octave
            sortie.append(((mesure + m) * 16 + p, f + q, d * .92, force + (6 if p == 0 else 0)))
    return sortie

def coups(mesures, positions, hauteur, force=95):
    """une percussion, un peu plus forte sur les temps 1 et 3"""
    return [(m * 16 + p, hauteur, 1, force + (10 if p in (0, 8) else 0) - (14 if p % 2 else 0)) for m in mesures for p in positions]

def roulement(debut, fin, hauteur, f0, f1, pas=1):
    n = int((fin - debut) / pas)
    return [(debut + i * pas, hauteur, 1, f0 + (f1 - f0) * i / n) for i in range(n)]


# ---------- le mixage : chaque piste a son niveau voulu ; les instruments n'ont pas la même force d'origine ----------
def boucle(mesures, pistes, extra=(), salle=(1.3, .22, 6000)):
    """pistes = (banque, programme, notes, niveau LUFS, côté, part de salle[, grave coupé]).
    Ce qui dépasse la fin (résonances, salle) revient au début : la boucle tourne en rond, sans couture."""
    n = int(round(mesures * MESURE * SR))
    alea = np.random.default_rng(11)
    def humain(notes):
        # personne ne joue au millième de seconde près : 4 ms et un peu de force en plus ou en moins
        return [(max(0, q[0] * PAS + alea.uniform(0, .008) - (.004 if q[0] else 0)), q[1], q[2] * PAS, q[3] + alea.uniform(-5, 5), *q[4:]) for q in notes]
    sons = instruments([(p[0], p[1], humain(p[2]), mesures * MESURE) for p in pistes])
    sec, mouille = np.zeros((2, n)), np.zeros((2, n))
    for p, s in list(zip(pistes, sons)) + [((0, 0, 0) + e[1:], e[0]) for e in extra]:
        s, tour = stereo(s), np.zeros((2, n))
        for a in range(0, s.shape[1], n):
            m = s[:, a:a + n]
            tour[:, :m.shape[1]] += m
        coupe = p[6] if len(p) > 6 else 110
        tour = np.fft.irfft(np.fft.rfft(tour) / np.sqrt(1 + (coupe / (np.fft.rfftfreq(n, 1 / SR) + 1e-9)) ** 4), n)
        tour = stereo(tour * 10 ** ((p[3] - lufs(tour)) / 20), p[4])
        sec += tour
        mouille += tour * p[5]
    r = np.pad(reverbe(salle[0], salle[2], 5), ((0, 0), (0, n)))[:, :n]
    y = sec + salle[1] * np.fft.irfft(np.fft.rfft(filtre(mouille, 180)) * np.fft.rfft(r), n)
    return np.tanh(y * 2) / 2  # un soupçon de chaleur, les crêtes s'arrondissent

def rebonds(balle, mesures, positions, total):
    """le dribble en percussion : la signature du jeu"""
    return melange(total * MESURE + 1, *[(((m * 16 + p) * PAS), balle[i % len(balle)], 1 if p % 4 == 0 else .7) for i, (m, p) in enumerate((m, p) for m in mesures for p in positions)])


# ---------- le thème principal : 32 mesures ----------
def theme(balle, semelle):
    A1, A2, B, C = 0, 8, 16, 24
    vifs = [*range(0, 16)]
    tout = [*range(0, 24)]
    grosse = coups(tout, (0, 6, 8), 36, 100) + coups(range(0, 24, 2), (14,), 36, 88) + coups(range(24, 28), (0, 10), 36) + coups(range(28, 31), (0, 4, 8, 12), 36) + coups([31], (0, 4), 36)
    caisse = coups(tout, (4, 12), 38, 100) + coups((7, 15, 23), (13, 14, 15), 38, 84) + roulement(28 * 16, 31 * 16 + 8, 38, 34, 108) + coups([31], (8, 11), 38, 110)
    mains = coups([*range(8, 24), *range(24, 28)], (4, 12), 39, 100) + coups(range(28, 32), (0, 4, 8), 39, 100)
    charley = coups(vifs, range(0, 16, 2), 42, 84) + coups(range(16, 24), range(16), 42, 72) + coups(range(24, 28), range(2, 16, 4), 42, 80)
    ouvert = coups(range(0, 24), (14,), 46, 74)
    tambourin = coups([*range(8, 16), *range(28, 31)], range(0, 16, 2), 54, 74)
    crash = [(m * 16, 49, 8, 104) for m in (0, 8, 16)] + [(24 * 16, 49, 8, 80)]
    pompe = ((0, 0, 3), (3, 0, 2), (6, 12, 2), (8, 0, 2), (10, 7, 2), (12, 12, 2), (14, 7, 2))
    ronde = ((0, 0, 5), (6, 0, 2), (8, 0, 3), (11, 7, 3), (14, 12, 2))
    grave = basse(ACCORDS_A, A1, pompe) + basse(ACCORDS_A, A2, pompe) + basse(ACCORDS_B, B, ronde) + basse(ACCORDS_C[:4], C, ((0, 0, 2), (3, 0, 1), (6, 0, 2), (10, 10, 2), (12, 12, 2))) + basse(ACCORDS_C[4:7], C + 4, tuple((p, 0, 2) for p in range(0, 16, 2))) + [((C + 7) * 16 + p, 43, 1.8, 104) for p in range(0, 10, 2)]
    guitare = plaque(ACCORDS_A, A1, [(2, 1), (3, 1), (6, 1.4), (10, 1), (11, 1), (14, 1.4)], 78, 0, (1, 2, 3), .06) + plaque(ACCORDS_A, A2, [(2, 1), (3, 1), (6, 1.4), (10, 1), (11, 1), (14, 1.4)], 80, 0, (1, 2, 3), .06) + plaque(ACCORDS_C[:4], C, [(2, 1), (6, 1), (10, 1), (13, 1)], 78, 0, (1, 2, 3), .06)
    piano = plaque(ACCORDS_A, A1, [(0, 5), (6, 2), (12, 3)], 76) + plaque(ACCORDS_A, A2, [(0, 5), (6, 2), (12, 3)], 80) + plaque(ACCORDS_B, B, [(0, 5), (6, 5), (12, 4)], 74) + plaque(ACCORDS_C[4:], C + 4, [(0, 3), (4, 3), (8, 3)], 82)
    cuivres = ligne(CHANT_A, A1, 102)
    trompette = ligne(CHANT_A, A2, 104)
    # la tierce sous la mélodie, à la reprise
    dessous = {71: 67, 72: 67, 74: 71, 76: 72, 77: 74, 79: 76, 81: 77, 83: 79, 84: 79, 86: 83}
    second = [(p, dessous[h], d, f - 14) for p, h, d, f in ligne(CHANT_A, A2, 100)]
    second[-1] = (second[-1][0], 76, second[-1][2], 90)
    marimba = ligne(CHANT_A, A1, 96, 0, .8) + ligne(CHANT_A, A2, 92, 1, .8)
    flute = ligne(CHANT_B, B, 96, 1)
    clochettes = arpege(ACCORDS_B, B, (0, 2, 3, 2, 4, 3, 2, 1), 2, 76, 1)
    # la réponse des cuivres pendant la pause « dribble », puis le motif qui grimpe
    tete = lambda m, d, f: [((C + m) * 16 + p, h + d, q, f) for p, h, q in ((0, 76, 1.6), (2, 79, 1.6), (4, 84, 3))]
    appel = tete(1, 0, 98) + tete(3, 2, 104)
    grimpe = [((C + 4 + m) * 16 + p, h, q, 84 + 7 * m) for m, (a, b, c) in enumerate(((72, 77, 81), (74, 79, 83), (76, 81, 84))) for p, h, q in ((0, a, 1.8), (2, b, 1.8), (4, c, 4), (8, a, 1.8), (10, b, 1.8), (12, c, 3.6))]
    grimpe += [((C + 7) * 16 + p, h, q, 112) for p, h, q in ((0, 79, 1.8), (2, 83, 1.8), (4, 86, 3.6), (8, 79, 2.6), (11, 83, 2.6))]
    cordes = tenue(ACCORDS_A, A2, 72, 1, (0, 2)) + tenue(ACCORDS_B, B, 84, 0, (1, 2, 3)) + tenue(ACCORDS_C[4:], C + 4, 88, 0, (1, 2, 3))
    pistes = [
        (128, 1, grosse, -23, 0, .02, 32), (128, 0, caisse, -25, .05, .25), (128, 0, mains, -30, -.15, .4), (128, 0, charley, -36, .3, .1, 400),
        (128, 0, ouvert, -39, .3, .1, 400), (128, 0, tambourin, -37, -.35, .2, 400), (128, 0, crash, -33, -.2, .4, 300),
        (0, 33, grave, -23, 0, 0, 34), (8, 28, guitare, -31, -.45, .15, 160), (0, 1, piano, -30, .35, .25, 160),
        (0, 61, cuivres, -23, .08, .45), (0, 56, trompette, -23.5, -.08, .45), (0, 61, second, -28, .25, .5), (0, 12, marimba, -28, -.25, .4),
        (0, 73, flute, -24, 0, .5), (0, 9, clochettes, -34, .4, .7, 300), (0, 61, appel + grimpe, -24.5, 0, .5), (0, 48, cordes, -30, 0, .6, 200),
    ]
    passes = [melange(65, (a * MESURE + 11 * PAS, semelle, 1)) for a in (7,)] + [melange(65, ((24 + m) * MESURE + 7 * PAS, semelle, 1)) for m in (0, 2)]
    extra = [(rebonds(balle, range(0, 16), (2, 3, 10), 32), -34, -.35, .25, 60), (rebonds(balle, range(24, 28), (0, 3, 4, 6, 8, 11, 12, 14), 32), -26, -.1, .3, 45), (sum(passes), -41, .4, .3, 400)]
    return boucle(32, pistes, extra)


# ---------- les zones : 8 mesures chacune, même mélodie, autres instruments ----------
HUIT = [*range(8)]
def jardin(balle):
    return boucle(8, [
        (0, 74, ligne(CHANT_A, 0, 98), -23, 0, .5), (0, 12, ligne(CHANT_A, 0, 84, 0, .6), -31, -.3, .4),
        (8, 24, plaque(ACCORDS_A, 0, [(0, 2), (3, 1), (4, 2), (6, 2), (8, 2), (11, 1), (12, 2), (14, 2)], 84, 0, (0, 1, 2, 3), .12), -27, .3, .2, 200),
        (0, 32, basse(ACCORDS_A, 0, ((0, 0, 4), (8, 7, 3), (14, 12, 2))), -24, 0, .1, 40), (0, 45, arpege(ACCORDS_A, 0, (None, 1, None, 2), 2, 86, 0, 1), -31, -.45, .4),
        (128, 0, coups(HUIT, range(0, 16, 2), 82, 80), -36, .4, .2, 400), (128, 0, coups(HUIT, (4, 12), 39, 90), -33, -.2, .4), (128, 40, coups(HUIT, (0, 8, 10), 36, 90), -27, 0, .1, 40),
        (0, 9, arpege(ACCORDS_A, 0, (4, None, None, None, None, None, 6, None), 2, 70, 1), -38, .5, .8, 300)], salle=(1.0, .2, 6500))

def toits(balle):
    funk = ((0, 0, 1.5), (3, 0, 1), (4, 12, 1), (6, 10, 1), (7, 12, 1), (10, 0, 1.5), (12, 7, 1), (14, 12, 1.5))
    return boucle(8, [
        (0, 65, ligne(CHANT_A, 0, 104), -23, 0, .35), (0, 61, [(16 * m + p, h, 1.4, 104) for m in (3, 7) for p in (8, 11) for h in (72, 76 if m == 7 else 77, 79 if m == 7 else 81)], -30, .3, .5),
        (0, 36, basse(ACCORDS_A, 0, funk, 104), -23, 0, 0, 36), (0, 7, plaque(ACCORDS_A, 0, [(1, .7), (3, .7), (6, .8), (9, .7), (11, .7), (14, .8)], 90, 0, (0, 2), 0), -31, -.4, .15, 200),
        (8, 28, plaque(ACCORDS_A, 0, [(p, .6) for p in (2, 4, 5, 8, 10, 12, 13)], 82, 0, (1, 2, 3), .05), -31, .45, .15, 200),
        (128, 1, coups(HUIT, (0, 3, 8, 10), 36, 100), -23, 0, 0, 34), (128, 0, coups(HUIT, (4, 12), 38, 102) + coups((3, 7), (13, 15), 38, 74), -25, 0, .25),
        (128, 0, coups(HUIT, range(16), 42, 78), -36, .3, .1, 400), (128, 0, coups(HUIT, (2, 10), 56, 74), -41, -.3, .3)],
        [(rebonds(balle, HUIT, (6, 7, 14), 8), -33, -.3, .2, 60)], salle=(.7, .16, 5000))

def montagne(balle):
    return boucle(8, [
        (0, 60, ligne(CHANT_A, 0, 108, -1, 1), -22, -.1, .6), (0, 56, ligne(CHANT_A[4:], 4, 88), -28, .2, .6),
        (0, 48, tenue(ACCORDS_A, 0, 88, 0, (0, 1, 2)), -27, 0, .6, 160), (0, 48, arpege(ACCORDS_A, 0, (0, 0, 1, 0, 2, 0, 1, 0), 2, 92, 0, 1.2), -29, -.35, .4, 200),
        (0, 43, basse(ACCORDS_A, 0, ((0, 0, 6), (8, 0, 6))), -25, .2, .3, 36), (0, 47, basse(ACCORDS_A, 0, ((0, 0, 4), (6, 0, 2), (8, 0, 4), (14, 0, 2)), 96), -27, 0, .4, 40),
        (0, 116, coups(HUIT, (0, 3, 6, 8, 12), 43, 98), -26, 0, .4, 36), (0, 75, [(16 * m + p, h, 2, 90) for m in (1, 3, 5) for p, h in ((8, 86), (10, 91), (12, 88))], -33, .5, .9, 300),
        (128, 0, [(0, 49, 8, 90)], -36, -.2, .6, 300)], salle=(2.2, .3, 4500))

def nuages(balle):
    return boucle(8, [
        (0, 10, ligne(CHANT_A, 0, 104, 0, 1.5), -24, 0, .6, 200), (0, 8, ligne(CHANT_A, 0, 84, 1, 1.2), -31, .2, .7, 200),
        (0, 46, arpege(ACCORDS_A, 0, (0, 1, 2, 3, 4, 3, 2, 1), 2, 84, 0, 4), -26, -.3, .6), (0, 52, tenue(ACCORDS_A, 0, 82, 0, (0, 1, 2)), -27, 0, .8, 200),
        (0, 49, tenue(ACCORDS_A, 0, 78, 1, (0, 2)), -30, .1, .7, 200), (0, 35, basse(ACCORDS_A, 0, ((0, 0, 7), (8, 7, 7))), -26, 0, .1, 36),
        (128, 0, coups(HUIT, (4, 12), 81, 60), -42, .4, .8, 500)], salle=(2.6, .34, 6500))

def lune(balle):
    return boucle(8, [
        (0, 80, ligne(CHANT_A, 0, 96, 0, 1), -26, 0, .7), (0, 11, ligne(CHANT_A, 0, 90, 0, 1.6), -27, .2, .6), (0, 89, tenue(ACCORDS_A, 0, 92, 0, (0, 1, 2)), -26, 0, .5, 160),
        (0, 38, basse(ACCORDS_A, 0, ((0, 0, 3), (3, 0, 2), (6, 12, 2), (11, 0, 2), (14, 7, 2)), 96), -24, 0, 0, 34),
        (0, 98, arpege(ACCORDS_A, 0, (0, 2, 4, 6, 7, 6, 4, 2), 2, 76, 0, 1.5), -33, -.4, .7, 300),
        (128, 25, coups(HUIT, (0, 10), 36, 98), -24, 0, .05, 32), (128, 25, coups(HUIT, (8,), 38, 90), -30, 0, .5), (128, 25, coups(HUIT, range(2, 16, 4), 42, 74), -38, .35, .3, 400)],
        salle=(2.8, .32, 4200))

def suspense(balle):
    """4 mesures sur une basse de sol qui n'arrive jamais sur do : c'est le départ du ballon qui libère"""
    coeur = [(16 * m + p, 31, 1.5, f) for m in range(4) for p, f in ((0, 104), (2, 82), (8, 104), (10, 82))]
    pince = [(16 * m + 2 * k, h, 1, 74 + 6 * m + (10 if k % 4 == 0 else 0)) for m in range(4) for k, h in enumerate((67, 71, 74, 71, 69 if m % 2 else 67, 71, 74, 77 if m == 3 else 71))]
    return boucle(4, [
        (0, 47, coeur, -24, 0, .3, 34), (0, 45, pince, -25, -.25, .4), (0, 44, [(0, 55, 31.8, 74), (0, 62, 31.8, 74), (32, 55, 31.8, 84), (32, 65, 31.8, 84)], -29, .2, .5, 150),
        (0, 38, [(p, 31, 1.4, 88) for p in range(0, 64, 2)], -28, 0, 0, 34), (128, 0, coups(range(4), range(0, 16, 2), 42, 76), -36, .3, .15, 400), (128, 0, coups(range(4), (4, 12), 75, 78), -36, -.35, .6)],
        salle=(1.4, .22, 4500))

ZONES = {"Jardin": jardin, "Toits": toits, "Montagne": montagne, "Nuages": nuages, "Lune": lune}


# ---------- les jingles : le même motif, en do ----------
def _jingle(duree, pistes, extra=(), salle=1.2, part=.25):
    sons = instruments([(b, p, [(q[0], q[1], q[2], q[3], *q[4:]) for q in notes], duree) for b, p, notes, _, _ in pistes], 2)
    y = sum(stereo(s * 10 ** ((v - lufs(s)) / 20), c) for s, (_, _, _, v, c) in zip(sons, pistes))
    y = melange(duree, (0, y, 1), *extra)
    return echo(y, salle, part, 6000)[:, :int((duree + .3) * SR)]

def _motif(notes, pas, longue, force=108):
    """les petites notes puis la grande"""
    return [(i * pas, h, pas * .9 if i < len(notes) - 1 else longue, force + (8 if i == len(notes) - 1 else 0)) for i, h in enumerate(notes)]

def jingle_panier():
    p = .085
    return _jingle(1.5, [
        (0, 61, _motif((76, 79, 84), p, .5) + [(2 * p, 72, .5, 100), (2 * p, 76, .5, 100)], -18, 0), (0, 9, _motif((88, 91, 96, 100), p, .8), -21, .25),
        (0, 12, _motif((76, 79, 84, 88), p, .5), -23, -.25), (0, 33, [(2 * p, 36, .5, 110)], -23, 0), (128, 0, [(2 * p, 49, 1, 84)], -31, 0)])

def jingle_quete():
    p = .11
    accord = [(4 * p, h, .8, 106) for h in (72, 76, 79)]
    return _jingle(2.1, [
        (0, 56, _motif((72, 76, 79, 76, 84), p, .85), -18, -.1), (0, 61, accord, -20, .15), (0, 9, _motif((84, 88, 91, 88, 96), p, 1) + [(4 * p + .12 * i, h, .8, 92) for i, h in enumerate((100, 103, 108), 1)], -20, .3),
        (0, 46, [(.02 + i * .032, h, .8, 88) for i, h in enumerate((60, 64, 67, 72, 76, 79, 84, 88, 91, 96))], -23, -.3),
        (0, 47, [(4 * p, 48, .8, 108)], -22, 0), (0, 33, [(4 * p, 36, .7, 108)], -24, 0), (128, 0, [(4 * p, 49, 1.5, 96)], -28, 0)])

def jingle_legendaire(explosion):
    # l'ancienne fanfare « ta - ta - taaa - TAAAA », jouée cette fois par un orchestre
    blocs = ((0, .13, (60, 64, 67, 72)), (.18, .13, (60, 64, 67, 72)), (.36, .3, (65, 69, 72, 77)), (.72, 1.9, (67, 72, 76, 84)))
    tous = lambda f, o=0: [(t, h + o, d, f) for t, d, ns in blocs for h in ns]
    chant = [(t, ns[-1], d, 118) for t, d, ns in blocs]
    sol = [(t, b, d, 112) for (t, d, _), b in zip(blocs, (36, 36, 41, 36))]
    motif = [(1.25, 76, .17, 112), (1.43, 79, .17, 112), (1.61, 84, 1.1, 120)]
    return _jingle(3.9, [
        (0, 61, tous(108), -19, .1), (0, 56, chant[:3] + motif, -19, -.1), (0, 60, tous(108), -22, -.25), (0, 58, sol, -23, 0), (0, 48, [(.72, h, 2.1, 104) for h in (72, 76, 79, 84)], -23, 0), (0, 52, [(.72, h, 2.1, 104) for h in (60, 67, 72, 76)], -23, .1),
        (0, 47, [(t, b + 12 if b < 40 else b, .3, 112) for t, b, _, _ in sol] + [(.5 + i * .028, 43, .05, 60 + 6 * i) for i in range(7)] + [(1.61, 48, 1, 112)], -21, 0),
        (0, 9, [(.72 + i * .06, h, 1.2, 100) for i, h in enumerate((84, 88, 91, 96, 100, 103, 108))] + [(1.61, 96, 1.2, 108), (1.67, 100, 1.2, 100)], -23, .35),
        (0, 46, [(1.3 + i * .03, h, 1, 92) for i, h in enumerate((60, 64, 67, 72, 76, 79, 84, 88, 91, 96, 100))], -26, -.35), (0, 14, [(1.61, 72, 2, 100)], -26, .2),
        (128, 0, [(.72, 49, 2.5, 112), (1.61, 57, 2.5, 100)], -24, 0)],
        [(.7, explosion, .16)], 2.0, .3)

# --- la récompense, de plus en plus grande avec la rareté du personnage ---
def gain_commun():
    p = .085
    return _jingle(1.3, [
        (0, 12, _motif((67, 72, 76, 79), p, .5), -19, -.2), (0, 9, _motif((79, 84, 88, 91), p, .9), -20, .25), (0, 45, [(3 * p, h, .5, 104) for h in (60, 64, 67)], -22, 0), (0, 32, [(3 * p, 36, .5, 104)], -24, 0)])

def gain_rare():
    p = .095
    return _jingle(1.8, [
        (0, 56, _motif((67, 72, 76, 79, 84), p, .8, 104), -19, -.1), (0, 9, _motif((79, 84, 88, 91, 96), p, 1), -20, .3), (0, 48, [(4 * p, h, 1, 100) for h in (60, 67, 72, 76)], -23, 0),
        (0, 46, [(4 * p + i * .035, h, .8, 90) for i, h in enumerate((72, 76, 79, 84, 88, 91, 96))], -23, -.35), (0, 33, [(4 * p, 36, .9, 108)], -23, 0), (128, 0, [(4 * p, 49, 1.5, 90)], -30, 0)])

def gain_epique():
    p = .11
    return _jingle(2.5, [
        (0, 61, _motif((67, 72, 76, 79, 84), p, 1.4, 110) + [(4 * p, h, 1.4, 108) for h in (67, 72, 76)], -18.5, .1), (0, 60, [(4 * p, h, 1.5, 104) for h in (60, 64, 67)], -23, -.25), (0, 48, [(4 * p, h, 1.6, 104) for h in (60, 67, 72, 76, 79)], -22, 0),
        (0, 9, _motif((79, 84, 88, 91, 96), p, 1) + [(4 * p + .5 + i * .07, h, .8, 94) for i, h in enumerate((96, 100, 103, 108))], -21, .35), (0, 47, [(i * p, 43, .08, 84 + 5 * i) for i in range(4)] + [(4 * p, 48, 1.2, 114)], -21, 0),
        (0, 58, [(4 * p, 36, 1.3, 108)], -23, 0), (128, 0, [(4 * p, 49, 2, 106)], -26, 0)], (), 1.6, .28)

def gain_secret(explosion):
    # un départ étrange (des notes qui ne vont pas ensemble), un silence, puis le motif en très grand
    z = 1.05
    vif = [(z, 76, .15, 114), (z + .17, 79, .15, 114), (z + .34, 84, .7, 122), (z + 1.13, 83, .15, 112), (z + 1.3, 86, .15, 112), (z + 1.47, 88, 2, 124)]
    bloc = [(z + .34, h, .7, 112) for h in (60, 65, 69, 72)] + [(z + 1.47, h, 2, 116) for h in (60, 67, 72, 76, 79)]
    return _jingle(4.9, [
        (0, 92, [(0, h, .85, 100) for h in (61, 67, 73, 78)], -23, 0), (0, 10, [(.05 + i * .16, h, .3, 104) for i, h in enumerate((85, 91, 97, 94, 90))], -23, .4),
        (0, 56, vif, -18, -.1), (0, 61, bloc, -19, .15), (0, 60, bloc, -22, -.3), (0, 52, bloc, -21, .1), (0, 48, [(t, h + 12, d, f) for t, h, d, f in bloc], -22, 0),
        (0, 58, [(z + .34, 41, .7, 114), (z + 1.13, 43, .3, 114), (z + 1.47, 36, 2, 118)], -22, 0), (0, 47, [(z - .2 + i * .028, 43, .05, 56 + 8 * i) for i in range(7)] + [(z + .34, 41, .5, 116)] + [(z + 1.1 + i * .028, 43, .05, 70 + 4 * i) for i in range(12)] + [(z + 1.47, 48, 1.4, 122)], -20, 0),
        (0, 9, [(z + 1.47 + i * .06, h, 1.3, 104) for i, h in enumerate((84, 88, 91, 96, 100, 103, 108))] + [(z + 2.3 + i * .09, h, 1, 92) for i, h in enumerate((108, 103, 100, 96, 100, 103, 108))], -23, .35),
        (0, 14, [(z + .34, 65, 1, 104), (z + 1.47, 72, 2.4, 112)], -24, -.2), (128, 0, [(z + .34, 49, 2, 112), (z + 1.47, 57, 3, 116)], -24, 0)],
        [(z + .3, explosion, .12), (z + 1.45, explosion, .16)], 2.2, .32)

def montee(duree):
    """avant l'explosion : le motif tourne de plus en plus vite et de plus en plus haut, sur la basse de sol qui attend.
    Elle s'arrête net : c'est l'explosion, en do, qui libère."""
    notes, t, i = [], 0.0, 0
    while t < duree - .05:
        u = t / duree
        notes.append((t, (55, 59, 62, 67)[i % 4] + 12 * int(2.6 * u), .12, 62 + 60 * u))
        t += .25 * (1 - u) ** 1.2 + .055
        i += 1
    tambour, t = [], 0.0
    while t < duree - .03:
        u = t / duree
        tambour.append((t, 38, .05, 24 + 90 * u ** 1.4))
        t += .125 if u < .5 else .0625
    s = instruments([(0, 45, notes, duree), (0, 12, [(t, h + 12, d, f) for t, h, d, f in notes], duree), (0, 44, [(0, h, duree, 100) for h in (55, 62, 67)], duree),
                     (0, 47, [(k * .25, 43, .2, 60 + 60 * k * .25 / duree) for k in range(int(duree * 4))], duree), (128, 48, tambour, duree)], 1)
    u = np.arange(int(duree * SR)) / SR / duree
    return sum(stereo(x[:, :len(u)] * 10 ** ((v - lufs(x)) / 20), c) * u ** p for x, v, c, p in zip(s, (-20, -24, -23, -22, -25), (-.2, .3, 0, 0, .1), (.5, .7, 1.4, .5, .6)))

def jingle_rate():
    # « ouin, ouin, ouiiin » : la trompette bouchée descend, puis la dernière note glisse
    return _jingle(1.25, [
        (0, 59, [(0, 62, .19, 100), (.22, 61, .19, 100), (.44, 60, .62, 108, -2)], -19, 0), (0, 57, [(0, 50, .17, 84), (.22, 49, .17, 84), (.44, 48, .6, 90, -2)], -24, 0), (0, 45, [(0, 50, .2, 100), (.22, 49, .2, 100), (.44, 48, .4, 108)], -24, 0)], (), .7, .15)
