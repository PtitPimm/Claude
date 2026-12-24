#!/usr/bin/env python3
"""Maquettes de l'interface de Huss Basket (style « studs »). Usage : python3 build.py  -> *.html

Méthode : skill roblox-ui-maker (kit.css et styles/stud.css en viennent).
Scène de 1920 x 1080 pixels. Rien ici n'est encore dans le jeu : on valide d'abord les images.
stud.png : texture « Stud texture » de https://ui-resources.com. Sans elle, une texture provisoire est dessinée.
Icônes : provisoires, reprises de src/Kit.luau (en attendant un pack d'icônes).
"""
import html, math, os, re
ICI = os.path.dirname(os.path.abspath(__file__))

# ---------- icônes : lues dans Kit.luau ----------
KIT = open(os.path.join(ICI, '../src/Kit.luau'), encoding='utf-8').read()
def hexa(e):
    m = re.match(r'rgb\((\d+), (\d+), (\d+)\)', e)
    return '#%02x%02x%02x' % tuple(map(int, m.groups())) if m else COUL[e]
COUL = {'BLANC': '#ffffff', 'BLEU': '#468cff', 'VERT': '#42be69', 'ORANGE': '#ff842a', 'ROUGE': '#ec4e57', 'VIOLET': '#9a62ff', 'OR': '#ffc23a', 'SOMBRE': '#231c37', 'METAL': '#d0d6ec'}
for n, r in re.findall(r'^local ([A-Z]+) = (?:Color3\.from)?(rgb\([^)]*\)|RGB\([^)]*\))', KIT, re.M):
    COUL[n] = hexa(r.replace('RGB', 'rgb'))

class Icone:
    def __init__(s): s.o = []
    def f(s, x, y, w, h, c, r=0, a=0):
        w, h, x, y = w * 100, h * 100, x * 100, y * 100
        q = min(w, h) * (0.5 if r >= 1 else r / 2)
        s.o.append(f"<rect x='{x - w / 2:.1f}' y='{y - h / 2:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{q:.1f}' fill='{c}' transform='rotate({a} {x:.1f} {y:.1f})'/>")
    def t(s, m, x, y, k, c):
        s.o.append(f"<text x='{x * 100}' y='{y * 100 + k * 34}' font-size='{k * 95:.0f}' text-anchor='middle' font-family='Montserrat,DejaVu Sans' font-weight='800' fill='{c}'>{m}</text>")
    def a(s, x, y, w, h, c, e):
        s.o.append(f"<rect x='{(x - w / 2) * 100:.1f}' y='{(y - h / 2) * 100:.1f}' width='{w * 100:.1f}' height='{h * 100:.1f}' rx='{min(w, h) * 50:.1f}' fill='none' stroke='{c}' stroke-width='{e * 100:.1f}'/>")

def dessiner(nom):
    i = Icone(); f, t, a = i.f, i.t, i.a; C = COUL
    if nom == 'balle':
        f(.5, .5, .92, .92, C['ORANGE'], 1); f(.36, .32, .26, .16, '#ffb068', 1, -35); f(.5, .5, .055, .9, C['SOMBRE']); f(.5, .5, .9, .055, C['SOMBRE']); a(.5, .5, .44, .86, C['SOMBRE'], .055)
    elif nom == 'argent':
        f(.5, .54, .9, .9, '#ce861a', 1); f(.5, .48, .9, .9, C['OR'], 1); f(.5, .48, .68, .68, '#ffde7a', 1); t('$', .5, .48, .66, '#b06810')
    elif nom == 'force':
        f(.5, .5, .7, .12, C['METAL'], 0, -28); c, d = math.cos(math.radians(-28)), math.sin(math.radians(-28))
        for s in (-1, 1):
            f(.5 + s * .24 * c, .5 + s * .24 * d, .16, .62, C['BLEU'], .35, -28); f(.5 + s * .38 * c, .5 + s * .38 * d, .13, .42, '#7eb8ff', .35, -28)
    elif nom == 'niveau':
        for k in (0, 1):
            for s in (-1, 1): f(.5 + s * .17, .36 + k * .3, .52, .17, C['ORANGE'] if k else C['OR'], .4, s * 42)
    elif nom == 'banc':
        for x, y, e, c in ((.2, .42, .8, C['BLEU']), (.8, .42, .8, C['VERT']), (.5, .34, 1, C['ORANGE'])):
            f(x, y + .36 * e, .42 * e, .4 * e, c, .4); f(x, y, .3 * e, .3 * e, '#ffdcba', 1)
        f(.5, .93, 1, .14, '#b07046', .4)
    elif nom == 'boutique':
        a(.5, .3, .36, .44, C['METAL'], .075); f(.5, .62, .84, .64, C['ORANGE'], .16); f(.5, .42, .84, .2, '#ffaa60', .3); f(.32, .45, .09, .09, C['SOMBRE'], 1); f(.68, .45, .09, .09, C['SOMBRE'], 1)
    elif nom == 'index':
        f(.52, .5, .76, .92, '#683ec4', .12); f(.56, .5, .68, .84, '#faf4e6', .08); f(.5, .47, .72, .9, C['VIOLET'], .12); f(.2, .47, .09, .9, '#7446d6', .2); t('★', .55, .45, .5, C['OR'])
    elif nom == 'jeux':
        f(.5, .5, .58, .98, C['METAL'], .2); f(.5, .47, .48, .76, '#302a68', .1); f(.5, .92, .12, .06, C['SOMBRE'], 1); f(.5, .36, .26, .26, C['ORANGE'], 1); f(.5, .68, .32, .1, C['VERT'], 1)
    elif nom == 'cadenas':
        a(.5, .36, .38, .5, C['METAL'], .1); f(.5, .66, .68, .52, C['OR'], .2); f(.5, .66, .12, .22, '#925610', 1)
    elif nom == 'trainee':
        f(.36, .64, .66, .14, '#ffd678', 1, -38); f(.28, .46, .4, .08, C['ORANGE'], 1, -38); f(.54, .76, .4, .08, C['ORANGE'], 1, -38); f(.7, .32, .46, .46, C['ORANGE'], 1)
    elif nom == 'musique':
        o = '#ffffff'; f(.3, .76, .32, .24, o, 1, -18); f(.76, .68, .32, .24, o, 1, -18); f(.42, .47, .08, .58, o); f(.88, .39, .08, .58, o); f(.65, .17, .54, .16, o, .1, -10)
    elif nom == 'cible':
        for k, d in enumerate((.96, .72, .48, .22)): f(.5, .5, d, d, C['BLANC'] if k % 2 else C['ROUGE'], 1)
    return i.o

def ic(nom, w, style=''):
    """icône avec un contour sombre épais, comme le texte"""
    p = ''.join(dessiner(nom))
    return (f"<svg class='ico' viewBox='-7 -7 114 114' style='width:{w}px;height:{w}px;overflow:visible;flex:none;{style}'><use href='#c'/>"
            f"<g filter='url(#bord)'>{p}</g></svg>")

# ---------- briques ----------
def T(texte, px, cls='', fill='', style=''):
    t = html.escape(str(texte), quote=True)
    return f"<span class='ot {cls} {fill}' data-t='{t}' style='font-size:{px}px;{style}'>{t}</span>"
def boite(x, y, w, h, dedans='', cls='', style=''):
    return f"<div class='abs {cls}' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}'>{dedans}</div>"
def ligne(x, y, w, h, dedans, cale='flex-start', ecart=12):
    return boite(x, y, w, h, dedans, '', f'display:flex;align-items:center;justify-content:{cale};gap:{ecart}px')
def plaque(x, y, w, h, coul, texte='', cls='', style='', ls=''):
    return f"<div class='plate c-{coul} {cls}' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}'><div class='lbl' style='{ls}'>{texte}</div></div>"
def barre(x, y, w, h, part, grad):
    return f"<div class='bar' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px'><i class='{grad}' style='width:{part * 100:.0f}%'></i></div>"
def pastille(x, y, t='!'):
    return f"<div class='badge' style='left:{x}px;top:{y}px'>{T(t, 28, 'xs')}</div>"
def monde(sombre=0):
    return "<img class='abs fill' src='monde.jpg' style='width:1920px;height:1080px'>" + (f"<div class='abs fill' style='background:rgba(4,8,20,{sombre})'></div>" if sombre else '')
def fenetre(titre, coul, icone, corps, x=330, y=130, w=1260, h=850, argent='$128.5K'):
    tete = f"<div class='plate c-{coul} head' style='width:{w}px'><div class='lbl'>{ic(icone, 74)}{T(titre, 56, 'l')}</div></div>"
    porte = boite(w - 400, 12, 270, 62, '', 'glass', 'border-width:4px;border-radius:18px;box-shadow:none') + ligne(w - 392, 12, 262, 62, ic('argent', 46) + T(argent, 36, 's', 'f-green'))
    croix = f"<div class='plate c-red closeb'><div class='lbl'>{T('X', 50, 'l')}</div></div>"
    return f"<div class='panel' style='left:{x}px;top:{y}px;width:{w}px;height:{h}px'>{tete}{porte}{croix}<div class='abs' style='left:0;top:97px;right:0;bottom:0'>{corps}</div></div>"

# ---------- écran de jeu ----------
def bouton_menu(x, y, coul, icone, nom, alerte=False, c=150):
    d = plaque(x, y, c, c, coul, '', '', '--rad:28px')
    d += ic(icone, int(c * .72), f'position:absolute;left:{x + int(c * .14)}px;top:{y - 6}px')
    d += ligne(x - 20, y + c - 56, c + 40, 44, T(nom, int(c * .23), 's'), 'center')
    return d + (pastille(x + c - 34, y - 14) if alerte else '')
def objectif(x=610, y=24, w=700, grand=1):
    d = plaque(10, 10, 86, 86, 'orange', ic('balle', 56), 'sm') + ligne(114, 10, 420, 44, T('Marque 25 paniers', 32, 's'))
    d += ligne(w - 220, 10, 196, 44, T('+$2.0K', 32, 's', 'f-green'), 'flex-end') + barre(114, 60, w - 250, 32, 18 / 25, 'g-gold') + ligne(w - 126, 56, 102, 40, T('18/25', 28, 'xs', 'f-yellow'), 'flex-end')
    return boite(x, y, w, 116, d, 'glass')
def jeu(tel=False):
    k = 1.2 if tel else 1
    c, p, x0, y0 = int(150 * k), int(172 * k), 34, 270 if not tel else 200
    o = monde()
    for i, (co, ico, nom, al) in enumerate((('blue', 'banc', 'Banc', True), ('yellow', 'boutique', 'Shop', False), ('purple', 'index', 'Index', False), ('green', 'jeux', 'Jeux', False))):
        o += bouton_menu(x0 + i % 2 * p, y0 + i // 2 * int(178 * k), co, ico, nom, al, c)
    o += objectif()
    b = 1080 - int(268 * k)
    bx = 34 if not tel else 560
    o += ligne(bx, b, 700, int(80 * k), ic('argent', int(78 * k)) + T('$128.5K', int(66 * k), 'l', 'f-green') + T('+$342/s', int(30 * k), 's', '', f'margin-top:{int(18 * k)}px'))
    o += ligne(bx, b + int(84 * k), 700, int(70 * k), ic('force', int(74 * k)) + T('48.2K', int(52 * k), 'l', 'f-blue') + T('+45/huss', int(30 * k), 's', '', f'margin-top:{int(12 * k)}px'))
    o += barre(bx, b + int(176 * k), int(470 * k), int(50 * k), 170 / 172, 'g-gold')
    o += ligne(bx + 18, b + int(176 * k), int(436 * k), int(50 * k), T('Niveau 8', int(28 * k), 's') + T('170/172 m', int(28 * k), 's'), 'space-between')
    o += plaque(bx + int(490 * k), b + int(160 * k), int(82 * k), int(82 * k), 'dark', ic('musique', int(44 * k)), 'sm')
    if tel:
        o += "<div class='rbx' style='left:90px;top:680px;width:320px;height:320px'>manette Roblox</div><div class='rbx' style='left:1610px;top:740px;width:230px;height:230px'>saut Roblox</div>"
    return o

# ---------- shop ----------
def onglets(noms, actif):
    w = (1190 - 16 * (len(noms) - 1)) // len(noms)
    return ''.join(plaque(28 + i * (w + 16), 24, w, 84, 'orange' if i == actif else 'dark', (ic(ico, 48) if ico else '') + T(n, 36, 's'), 'sm') for i, (n, ico) in enumerate(noms))
BALLES = [('Classique', '#ff8a2e', 'x1', 'equiper'), ('Pastèque', '#3fb950', 'x1.3', 'equiper'), ('Bois verni', '#a5673a', 'x1.6', 'equiper'), ('Glaçon', '#8fdcff', 'x2', 'mise'),
          ('Galet', '#8f959e', 'x2.5', '$7.0K'), ('Pièce d\'or', '#ffc93a', 'x3', 'cher'), ('???', '', 'x3.7', 'bloque'), ('???', '', 'x4.5', 'bloque')]
def carte_balle(x, y, nom, coul, chance, etat, w=284, h=326):
    sel = etat == 'mise'
    d = boite(50, 16, w - 110, 0)
    if etat == 'bloque': rond = ic('cadenas', 104, 'position:absolute;left:85px;top:26px')
    else: rond = boite(80, 22, 114, 114, '', '', f'border-radius:50%;border:6px solid #0d1114;background:radial-gradient(circle at 34% 28%,#fff 0,transparent 34%),{coul};box-shadow:inset -10px -12px 0 rgba(0,0,0,.18),0 5px 0 rgba(0,0,0,.3)')
    d = rond + ligne(0, 144, w - 10, 44, T(nom, 33, 's'), 'center') + ligne(0, 184, w - 10, 36, T('Chance ' + chance, 26, 'xs', 'f-green' if etat != 'bloque' else 'f-grey'), 'center')
    bx = {'equiper': ('blue', 'Équiper'), 'mise': ('gold', 'Équipée'), 'cher': ('grey', '$45.0K'), 'bloque': ('dark', 'Bloquée')}.get(etat, ('green', etat))
    d += plaque(14, h - 96, w - 38, 76, bx[0], T(bx[1], 34, 's'), 'sm')
    return boite(x, y, w, h, d, 'tile' + (' dim' if etat == 'bloque' else '') + (' sel' if sel else ''))
def shop():
    c = ''.join(carte_balle(40 + i % 4 * 296, 136 + i // 4 * 344, *b) for i, b in enumerate(BALLES))
    corps = onglets([('Améliorer', 'niveau'), ('Balles', 'balle'), ('Traînées', 'trainee')], 1) + boite(24, 122, 1198, 712, '', 'inset') + c
    return jeu() + monde_sombre() + fenetre('Shop', 'yellow', 'boutique', corps, y=86, h=950)
def monde_sombre():
    return "<div class='abs fill' style='background:rgba(4,8,20,.5)'></div>"

# ---------- banc ----------
RARE = {'Commun': ('#c6ccd6', '#8f98a6'), 'Rare': ('#8fc4ff', '#3c82ea'), 'Épique': ('#d5a6ff', '#8f45e6'), 'Légendaire': ('#ffe88a', '#f3a712')}
PERSOS = [('Hibou Vigile OR', 'hibou', 'Épique', '360', 1, 1), ('Abeille Coach', 'abeille', 'Épique', '30', 1, 1), ('Antenne Folle', 'antenne', 'Rare', '15', 1, 1), ('GRAND Pigeon Patron', 'pigeon', 'Commun', '6', 1, 2),
          ('Gnome Turbo', 'gnome', 'Rare', '5', 0, 2), ('Chou Grincheux', 'chou', 'Commun', '1', 0, 4), ('Taupe Pressée', 'taupe', 'Commun', '1', 0, 6)]
def rang(x, y, nom, img, rar, gain, assis, total, w=590, h=150):
    a, b = RARE[rar]
    d = boite(10, 10, 120, 120, f"<img src='avatars/{img}.png' style='height:108px;margin:2px auto'>", '', f'border-radius:16px;border:4px solid #0d1114;background:linear-gradient({a},{b});overflow:hidden')
    d += ligne(146, 8, 270 if len(nom) > 14 else 270, 44, T(nom, 30 if len(nom) < 16 else 24, 's')) + ligne(146, 48, 260, 40, T(f'+${gain}/s', 32, 's', 'f-green')) + ligne(146, 90, 260, 38, T(f'{assis} assis sur {total}', 26, 'xs', 'f-yellow' if assis else 'f-grey'))
    d += plaque(w - 184, 30, 80, 80, 'red' if assis else 'dark', T('-', 50, ''), 'sm') + plaque(w - 98, 30, 80, 80, 'green' if assis < total else 'dark', T('+', 46, ''), 'sm')
    return boite(x, y, w, h, d, 'glass', f'border-color:#0d1114;background:rgba(24,34,52,.96);box-shadow:inset 0 0 0 4px {b},0 4px 0 rgba(0,0,0,.35)')
def banc():
    r = ''.join(rang(32 + i % 2 * 600, 136 + i // 2 * 162, *p) for i, p in enumerate(PERSOS))
    corps = plaque(28, 24, 587, 88, 'green', T('Placer les meilleurs', 38, 's')) + plaque(631, 24, 587, 88, 'red', T('Vendre les autres +$780', 38, 's')) + r
    return jeu() + monde_sombre() + fenetre('Mon banc 4/5', 'blue', 'banc', corps, y=106, h=910)

PAGES = {'jeu': jeu, 'jeu_telephone': lambda: jeu(True), 'shop': shop, 'banc': banc}
JS = """<script>
const m=()=>{const s=Math.min(innerWidth/1920,innerHeight/1080);document.getElementById('wrap').style.transform='scale('+s+')'};addEventListener('resize',m);m();
// textes qui dépassent de leur case
window.verifier=()=>[...document.querySelectorAll('.ot')].filter(e=>{const p=e.closest('.plate,.tile,.glass');if(!p)return 0;const a=e.getBoundingClientRect(),b=p.getBoundingClientRect();return a.left<b.left+4||a.right>b.right-4}).map(e=>e.dataset.t);
</script>"""
if __name__ == '__main__':
    if not os.path.exists(os.path.join(ICI, 'stud.png')): print('stud.png absent : texture provisoire')
    provisoire = '' if os.path.exists(os.path.join(ICI, 'stud.png')) else ":root{--stud-img:url(provisoire.svg)}"
    for nom, f in PAGES.items():
        open(os.path.join(ICI, nom + '.html'), 'w', encoding='utf-8').write(
            f"<!doctype html><html lang=fr><meta charset=utf-8><title>Huss Basket : {nom}</title><link rel=stylesheet href=kit.css><link rel=stylesheet href=styles/stud.css><link rel=stylesheet href=style.css><style>{provisoire}</style>"
            "<svg width=0 height=0 style='position:absolute'><filter id=bord x='-15%' y='-15%' width='130%' height='135%'><feMorphology in=SourceAlpha operator=dilate radius=3.2 result=g />"
            "<feOffset in=g dy=3 result=o /><feMerge result=m><feMergeNode in=g /><feMergeNode in=o /></feMerge><feFlood flood-color='#0d1114'/><feComposite in2=m operator=in /><feMerge><feMergeNode/><feMergeNode in=SourceGraphic /></feMerge></filter></svg>"
            f"<div id=wrap><div id=stage>{f()}</div></div>{JS}</html>")
