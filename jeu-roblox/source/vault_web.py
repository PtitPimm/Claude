"""Le vault en page web interactive : `python vault_web.py DOSSIER_SORTIE [avant.jpg apres.jpg] [trailer.mp4]`.
Les notes de `vault/` restent la seule source : cette page se régénère, elle ne se modifie pas à la main."""
import sys, re, json, html, unicodedata, shutil, numpy as np
from pathlib import Path
from markdown_it import MarkdownIt
from PIL import Image

ICI = Path(__file__).resolve().parent; VAULT = ICI.parent / 'vault'; MD = MarkdownIt('commonmark', {'html': True, 'breaks': True}).enable(['table', 'strikethrough'])
PASTILLES = {'🟢': ('lu', 'lu', 'Source lue directement'), '🟡': ('resume', 'résumé', 'Résumé de recherche web, page non ouverte'), '🟠': ('avis', 'avis', 'Avis de la communauté, non officiel'), '🧭': ('deduit', 'déduit', 'Déduction ou choix, sans source')}
SIGNES = {'✅': '<b class="ok">✓</b>', '➡️': '→', '\ufe0f': ''}

def cle(nom): s = unicodedata.normalize('NFD', nom.replace('œ', 'oe')).encode('ascii', 'ignore').decode().lower(); return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
def ech(s): return html.escape(s, quote=True)

class Vault:
    def __init__(s):
        s.notes = {p.stem: p for p in sorted(VAULT.glob('**/*.md'))}; s.cite = {n: set() for n in s.notes}; s.taille = {p.name: Image.open(p).size for p in (VAULT / 'images').glob('*.jpg')}; s.sceaux = {}
    def lien(s, nom, cible):
        cible, _, texte = cible.partition('|'); cible, _, partie = cible.partition('#')
        if cible.endswith('.canvas'): return ech(texte or cible)
        s.cite[cible].add(nom); return f'<a class="note" href="#{cle(cible)}">{ech(texte or cible)}</a>'
    def image(s, nom, legende=''): w, h = s.taille[nom]; alt = re.sub('<[^>]+>', '', legende) or nom[:-4].lstrip('0123456789-').replace('-', ' '); return f'<figure><button class="zoom" aria-label="Agrandir l’image"><img src="images/{nom}" width="{w}" height="{h}" loading="lazy" alt="{ech(alt)}"></button>{f"<figcaption>{legende}</figcaption>" if legende else ""}</figure>'
    def rendre(s, nom, md):
        """Markdown d'Obsidian -> HTML : encadrés, liens entre notes, images, cases à cocher, schémas."""
        lignes, sortie, i = md.split('\n'), [], 0; blocs = {}
        def garde(h): k = f'BLOC{len(blocs)}FIN'; blocs[k] = h; sortie.extend(['', k, ''])
        while i < len(lignes):
            l = lignes[i]
            if l.startswith('```'):
                j = next(q for q in range(i + 1, len(lignes)) if lignes[q].startswith('```')); code = '\n'.join(lignes[i + 1:j]); garde(f'<div class="schema scroll" data-m="{ech(code)}"></div>' if l[3:] == 'mermaid' else f'<div class="code"><button class="copier">Copier</button><pre><code>{ech(code)}</code></pre></div>'); i = j + 1; continue
            if l.startswith('>'):
                j = i
                while j < len(lignes) and lignes[j].startswith('>'): j += 1
                Q = [re.sub(r'^> ?', '', q) for q in lignes[i:j]]; m = re.match(r'\[!(\w+)\][-+]?\s*(.*)', Q[0])
                if m: garde(f'<aside class="{m[1]}"><p class="titre">{s.ligne(nom, MD.renderInline(m[2] or m[1].capitalize()))}</p>{s.rendre(nom, chr(10).join(Q[1:]))}</aside>')
                else: garde('<blockquote>' + s.rendre(nom, '\n'.join(Q)) + '</blockquote>')
                i = j; continue
            sortie.append(l); i += 1
        h = s.ligne(nom, MD.render('\n'.join(sortie))); h = h.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
        for k, b in blocs.items(): h = h.replace(f'<p>{k}</p>', b)
        return h
    def ligne(s, nom, h):
        h = re.sub(r'<p>!\[\[([^\]|]+)[^\]]*\]\](?:<br ?/?>\s*<em>(.*?)</em>)?</p>', lambda m: s.image(m[1], m[2] or ''), h, flags=re.S)
        h = re.sub(r'!\[\[([^\]|]+)[^\]]*\]\]', lambda m: '</p>' + s.image(m[1]) + '<p>', h)
        h = re.sub(r'\[\[([^\]]+)\]\]', lambda m: s.lien(nom, html.unescape(m[1])), h); h = re.sub(r'<a href="(https?:[^"]+)">', r'<a href="\1" target="_blank" rel="noopener">', h)
        def tache(m): s.n += 1; return f'<li class="tache"><label><input type="checkbox" id="{cle(nom)}-{s.n}"><span>'
        h = re.sub(r'<li>(?:\n?<p>)?\[ \] ', tache, h); h = re.sub(r'(<li class="tache">.*?)(</p>)?\n?</li>', r'\1</span></label></li>', h, flags=re.S)
        for e, (c, t, d) in PASTILLES.items(): h = h.replace(e, f'<span class="src {c}" title="{d}">{t}</span>')
        for e, t in SIGNES.items(): h = h.replace(e, t)
        return h
    def tout(s):
        R = []
        for nom, p in s.notes.items():
            s.n = 0; md = re.sub(r'^---\n.*?\n---\n', '', p.read_text(), flags=re.S); md = re.sub(r'^\s*# .*\n', '', md, count=1); dos = p.parent.name if p.parent != VAULT else ''
            R.append(dict(nom=nom, id=cle(nom), dossier=dos, html=s.rendre(nom, md)))
        return R

def prairie():
    """Les carrés d'herbe de l'île, case par case, tels que le script du jeu les pose : pour le simulateur."""
    import prairie as P; B = ICI / 'build'; D = np.load(B / 'terrain.npz'); K = json.load(open(B / 'kit.json')); pr = P.Prairie({k: D[k] for k in ('h', 'eau', 'm')}, json.load(open(B / 'placements.json')), K); noms = [n for n in K if n.startswith(('Gazon', 'Foret_'))]
    brins = dict(Gazon_A=540, Gazon_B=509, Gazon_Petit=140, Gazon_Bord=60, Foret_Bord=32, Gazon_Loin=230, Foret_A=260, Foret_Petit=68, Foret_Loin=120); C = []
    for i in range(-29, 29):
        for k in range(-30, 29):
            q = pr.case(i, k)
            if q: C.append([i, k, round(q[0][1][1]), ''.join(str(noms.index(c[0])) for c in q)])
    return dict(modeles=[[n, brins[n], sum(p['tri'] for p in K[n]['pieces'].values()), int(n in ('Gazon_A', 'Gazon_B', 'Gazon_Petit', 'Foret_A', 'Foret_Petit'))] for n in noms], cases=C)

if __name__ == '__main__':
    out = Path(sys.argv[1]); args = sys.argv[2:]; (out / 'images').mkdir(parents=True, exist_ok=True); V = Vault(); N = V.tout(); page = (ICI / 'vault_web.html').read_text()
    for p in (VAULT / 'images').glob('*.jpg'):
        im = Image.open(p); im.thumbnail((1440, 1440)); im.save(out / 'images' / p.name, quality=84, progressive=True, optimize=True)
    for p, n in zip([a for a in args if a.endswith('.jpg')], ('avant', 'apres')): Image.open(p).convert('RGB').save(out / 'images' / f'{n}.jpg', quality=84, progressive=True, optimize=True)
    for p in args:
        if p.endswith('.mp4'): shutil.copy(p, out / 'trailer.mp4')
    dossiers = sorted({n['dossier'] for n in N if n['dossier']}); titre = lambda d: d.split(' - ')[1]
    vers = lambda n: sorted(V.cite[n['nom']] - {'Accueil', n['nom']}, key=cle)
    arts = '\n'.join(f'<article id="n-{n["id"]}" data-t="{ech(n["nom"])}" data-d="{ech(titre(n["dossier"]))}" hidden><p class="fil">{ech(titre(n["dossier"]))}</p><h1>{ech(n["nom"])}</h1><div class="corps">{n["html"]}</div>' + (f'<p class="cite">Citée dans : {" · ".join(f"""<a class="note" href="#{cle(c)}">{ech(c)}</a>""" for c in vers(n))}</p>' if vers(n) else '') + '</article>' for n in N if n['dossier'])
    somm = ''.join(f'<section><h3>{ech(titre(d))}</h3><ul>' + ''.join(f'<li><a class="note" href="#{n["id"]}">{ech(n["nom"])}</a></li>' for n in N if n['dossier'] == d) + '</ul></section>' for d in dossiers)
    acc = next(n for n in N if n['nom'] == 'Accueil')['html']; ess = re.search(r'<aside class="abstract">.*?(<ol>.*?</ol>)', acc, re.S)[1]
    for a, b in {'<!--ARTICLES-->': arts, '<!--SOMMAIRE-->': somm, '<!--ESSENTIEL-->': ess, '/*PRAIRIE*/null': json.dumps(prairie(), separators=(',', ':')), '<!--NB-->': str(len(N) - 1)}.items(): assert a in page, a; page = page.replace(a, b)
    if not (out / 'trailer.mp4').exists():                               # pas encore de vidéo : ni bloc, ni lien vide
        page = re.sub(r'<section class="bande film" id="trailer">.*?</section>', '', page, flags=re.S).replace('<a href="#trailer">Trailer</a>', '')
    page = ''.join(t if k % 2 else re.sub(r' (?=[:;?!»])|(?<=«) ', '\u00a0', t) for k, t in enumerate(re.split(r'(<(?:script|style|pre|code)\b.*?</(?:script|style|pre|code)>|<[^>]*>)', page, flags=re.S)))      # espaces insécables
    (out / 'index.html').write_text(page); print(len(N) - 1, 'notes,', round(len(page) / 1e3), 'ko ;', sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) // 1000, 'ko en tout')
