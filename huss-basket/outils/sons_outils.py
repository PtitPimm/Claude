"""Les outils communs aux sons : synthèse, vrais instruments (fluidsynth), mesure du niveau, écriture en ogg."""
import os, pathlib, struct, subprocess, tempfile
import numpy as np

SR = 44100
SOUNDFONT = os.environ.get("SOUNDFONT", "/usr/share/sounds/sf3/MuseScore_General_Full.sf3")
R = np.random.default_rng(7)


# ---------- synthèse (une seule voie, sauf mention contraire) ----------
def temps(d):
    return np.arange(int(d * SR)) / SR

def bruit(d):
    return R.standard_normal(int(d * SR))

def filtre(x, bas=0, haut=22050, pente=4):
    """garde les fréquences entre bas et haut"""
    n = x.shape[-1]
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-9
    g = 1 / np.sqrt(1 + (f / haut) ** (2 * pente))
    if bas:
        g *= 1 / np.sqrt(1 + (bas / f) ** (2 * pente))
    return np.fft.irfft(np.fft.rfft(x) * g, n)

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
    x[..., :n] *= np.linspace(0, 1, n)
    x[..., -m:] *= np.linspace(1, 0, m) ** 2
    return x

def norme(x, pic=0.9):
    return x / (np.abs(x).max() + 1e-9) * pic

def stereo(x, cote=0.0):
    """cote : -1 à gauche, 1 à droite"""
    if x.ndim == 1:
        x = np.stack([x, x])
    return x * np.array([[min(1, 1 - cote)], [min(1, 1 + cote)]])

def melange(d, *couches):
    """couches = (instant, son, volume). Le résultat est en stéréo dès qu'une couche l'est."""
    deux = any(s.ndim == 2 for _, s, _ in couches)
    y = np.zeros((2, int(d * SR)) if deux else int(d * SR))
    for t, s, v in couches:
        i = int(t * SR)
        n = min(s.shape[-1], y.shape[-1] - i)
        if n > 0:
            y[..., i:i + n] += s[..., :n] * v
    return y

def reverbe(d, clair=5000, graine=3):
    """le souffle d'une salle qui s'éteint, différent à gauche et à droite"""
    r = np.random.default_rng(graine).standard_normal((2, int(d * SR))) * np.exp(-temps(d) / (d / 5))
    r = filtre(r, 220, clair, 2)
    return r / np.sqrt((r ** 2).sum(1, keepdims=True))

def echo(x, d=0.5, force=0.25, clair=5000):
    """pose le son dans une salle ; il s'allonge de la durée de la salle"""
    r = reverbe(d, clair)
    if x.ndim == 1:
        r = r[0]
    n = x.shape[-1] + r.shape[-1]
    y = force * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(r, n), n)
    y[..., :x.shape[-1]] += x
    return y

def note(n):
    return 440 * 2 ** ((n - 69) / 12)


# ---------- vrais instruments ----------
def _midi(pistes, ecart):
    """toutes les pistes à la suite dans un seul fichier ; 1 tic = 1 ms"""
    ev = []
    for i, (banque, prog, notes, _) in enumerate(pistes):
        t0 = int(round(i * ecart * 1000))
        canal = 9 if banque == 128 else i % 9
        if banque != 128:
            ev.append((t0, 0, bytes([0xB0 | canal, 0, banque])))
        ev.append((t0, 1, bytes([0xC0 | canal, prog])))
        ev.append((t0, 2, bytes([0xE0 | canal, 0, 64])))
        for n in notes:
            t, h, d, v = n[:4]
            a, b = t0 + int(round(t * 1000)), t0 + int(round((t + d) * 1000))
            ev.append((a, 5, bytes([0x90 | canal, h, int(np.clip(v, 1, 127))])))
            ev.append((b, 4, bytes([0x80 | canal, h, 0])))
            if len(n) > 4:  # la note glisse de n[4] demi-tons (2 au plus) jusqu'à sa fin
                for k in range(1, 21):
                    p = int(np.clip(8192 + 4096 * n[4] * (k / 20) ** 2, 0, 16383))
                    ev.append((a + (b - a) * k // 20, 3, bytes([0xE0 | canal, p & 127, p >> 7])))
                ev.append((b + 300, 2, bytes([0xE0 | canal, 0, 64])))
    ev.sort(key=lambda e: e[:2])
    def longueur(n):
        r = [n & 127]
        while n := n >> 7:
            r.append(n & 127 | 128)
        return bytes(r[::-1])
    corps, avant = b"\0\xff\x51\x03" + (500000).to_bytes(3, "big"), 0
    for t, _, e in ev:
        corps += longueur(t - avant) + e
        avant = t
    corps += longueur(int(len(pistes) * ecart * 1000) - avant) + b"\xff\x2f\0"
    return b"MThd" + struct.pack(">IHHH", 6, 0, 1, 500) + b"MTrk" + struct.pack(">I", len(corps)) + corps

def instruments(pistes, queue=3.0):
    """pistes = (banque, programme, notes, durée). notes = (instant, hauteur, durée, force[, glissé]), en secondes.
    Renvoie un son stéréo par piste, avec sa résonance."""
    ecart = max(p[3] for p in pistes) + queue
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "a.mid").write_bytes(_midi(pistes, ecart))
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-R", "0", "-C", "0", "-r", str(SR), "-O", "float", "-T", "raw", "-F", str(d / "a.raw"),
                        "-o", "synth.dynamic-sample-loading=1", SOUNDFONT, str(d / "a.mid")], check=True, capture_output=True)
        y = np.fromfile(d / "a.raw", "<f4").reshape(-1, 2).T.astype(float)
    sortie = []
    for i, p in enumerate(pistes):
        a, n = int(i * ecart * SR), int((p[3] + queue) * SR)
        s = y[:, a:a + n]
        s = np.pad(s, ((0, 0), (0, n - s.shape[1])))
        assert np.abs(s).max() > 1e-4 or not p[2], f"piste muette : banque {p[0]}, programme {p[1]}"
        sortie.append(fondu(s, 0.0005, 0.2))
    return sortie


# ---------- niveau et mastering ----------
def _oreille(x):
    """la courbe d'écoute de la norme BS.1770 (graves atténués, aigus un peu renforcés)"""
    n = x.shape[-1]
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(n, 1 / SR) / SR)
    def etage(f, q, gain=None):
        k = np.tan(np.pi * f / SR)
        if gain is None:
            a = 1 + k / q + k * k
            return (1 - 2 * z + z * z) / (1 + 2 * (k * k - 1) / a * z + (1 - k / q + k * k) / a * z * z)
        v = 10 ** (gain / 20)
        w = v ** 0.4996667741545416
        a = 1 + k / q + k * k
        return ((v + w * k / q + k * k) + 2 * (k * k - v) * z + (v - w * k / q + k * k) * z * z) / a / (1 + 2 * (k * k - 1) / a * z + (1 - k / q + k * k) / a * z * z)
    h = etage(1681.974450955533, 0.7071752369554196, 3.999843853973347) * etage(38.13547087602444, 0.5003270373238773)
    return np.fft.irfft(np.fft.rfft(x) * h, n)

def _blocs(x):
    x = _oreille(np.pad(stereo(x), ((0, 0), (0, max(0, int(.4 * SR) - x.shape[-1])))))
    c = np.cumsum(np.pad((x ** 2).sum(0), (1, 0)))
    n, p = int(.4 * SR), int(.1 * SR)
    i = np.arange(0, len(c) - n, p)
    return (c[i + n] - c[i]) / n + 1e-15

def lufs(x):
    """niveau moyen, silences exclus"""
    b = _blocs(x)
    b = b[b > 10 ** ((-70 + .691) / 10)]
    if len(b) == 0:
        return -99.0
    b = b[b > b.mean() / 10]
    return -.691 + 10 * np.log10(b.mean())

def force(x):
    """le moment le plus fort (0,4 s) : c'est lui qu'on compare pour des bruits courts"""
    return -.691 + 10 * np.log10(_blocs(x).max())

def crete(x):
    """crête vraie : on regarde aussi entre les échantillons (x4)"""
    x = np.atleast_2d(x)
    pic, pas, bord = 0, 1 << 16, 256
    for a in range(0, x.shape[1], pas):
        m = x[:, max(a - bord, 0):a + pas + bord]
        n = m.shape[1]
        pic = max(pic, np.abs(np.fft.irfft(np.fft.rfft(m), 4 * n) * 4).max())
    return pic

def limite(x, plafond):
    """retient les crêtes trop hautes, en douceur. Tourne en rond : une boucle reste une boucle."""
    B = 64
    n = x.shape[1]
    nb = -(-n // B)
    a = np.abs(np.pad(x, ((0, 0), (0, nb * B - n)))).max(0).reshape(nb, B).max(1)
    g = np.minimum(1, plafond / np.maximum(a, 1e-9))
    g = np.min([np.roll(g, k) for k in range(-9, 10)], 0)
    g = np.mean([np.roll(g, k) for k in range(-8, 9)], 0)
    i = (np.arange(n) - B / 2) / B
    return x * np.interp(i, np.arange(-1, nb + 1), np.concatenate([g[-1:], g, g[:1]]))

def master(x, cible, plafond_db=-1.8):
    """amène le son au niveau voulu (LUFS), crêtes sous le plafond"""
    p = 10 ** (plafond_db / 20)
    for _ in range(4):
        x = x * 10 ** ((cible - lufs(x)) / 20)
        c = crete(x)
        if c > p:
            x = limite(x, p * np.abs(x).max() / c)
    return x

def ecrire(chemin, x, qualite):
    x = np.atleast_2d(x)
    assert np.abs(x).max() < 1, f"{chemin} : le son sature"
    brut = (x.T * 32767 + np.random.default_rng(1).uniform(-.5, .5, x.T.shape)).round().astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", str(len(x)), "-i", "-", "-c:a", "libvorbis",
                    "-q:a", str(qualite), "-map_metadata", "-1", str(chemin)], input=brut, check=True)

def lire(chemin):
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(chemin), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, "<f4").reshape(-1, 2).T.astype(float)
