"""Remet le code de src/ dans un fichier Roblox, sans toucher au reste.
Usage : python3 construire.py ancien.rbxlx nouveau.rbxlx"""
import pathlib
import re
import sys

ancien, nouveau = sys.argv[1:3]
src = pathlib.Path(__file__).resolve().parent.parent / "src"
codes = {f.name.split(".")[0]: f.read_text(encoding="utf-8") for f in src.glob("*.luau")}
texte = pathlib.Path(ancien).read_bytes().decode("utf-8")
faits = []


def remplacer(m):
    nom = re.search(r'<string name="Name">([^<]*)</string>', m[0])[1]
    if nom not in codes:
        sys.exit(f"Script inconnu dans src/ : {nom}")
    faits.append(nom)
    code = codes[nom].replace("]]>", "]]]]><![CDATA[>")
    return re.sub(
        r'(<ProtectedString name="Source">).*?(</ProtectedString>)',
        lambda s: s[1] + "<![CDATA[" + code + "]]>" + s[2], m[0], count=1, flags=re.S,
    )


texte = re.sub(r'<Item class="(?:Module|Local)?Script" .*?</Properties>', remplacer, texte, flags=re.S)
if sorted(faits) != sorted(codes):
    sys.exit(f"Scripts absents ou en double : {sorted(set(codes) ^ set(faits))}")
places = len(re.search(r"Config\.PlacesTir = \{([^}]*)\}", codes["Config"])[1].split(","))
texte, n = re.subn(r'(<int name="MaxPlayersInternal">)\d+', rf"\g<1>{places}", texte)
assert n == 1
# Lumière : style réaliste et ombres (visible aussi dans Studio, sans lancer le jeu)
for motif, valeur in (
    (r'(<token name="LightingStyle">)\d+', "0"),
    (r'(<bool name="GlobalShadows">)\w+', "true"),
):
    texte, n = re.subn(motif, rf"\g<1>{valeur}", texte)
    assert n == 1, motif
pathlib.Path(nouveau).write_bytes(texte.encode("utf-8"))
print(f"{len(faits)} scripts, {places} joueurs maximum : {nouveau}")
