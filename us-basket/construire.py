"""Assemble src/*.lua en un fichier Roblox Studio : python3 construire.py"""
from pathlib import Path
import xml.etree.ElementTree as ET

ici = Path(__file__).parent
n = 0

def item(classe, nom, proprietes="", enfants="", source=None):
    global n
    n += 1
    if source:
        code = (ici / "src" / source).read_text(encoding="utf-8")
        assert "]]>" not in code
        proprietes += f'<string name="Source"><![CDATA[{code}]]></string>'
    return (f'<Item class="{classe}" referent="{n}"><Properties><string name="Name">{nom}</string>'
            f'{proprietes}</Properties>\n{enfants}</Item>\n')

jeu = '<roblox version="4">\n' + "".join([
    item("Lighting", "Lighting", '<float name="Brightness">2.5</float><float name="ClockTime">14</float>'),
    item("ReplicatedStorage", "ReplicatedStorage", enfants=item("ModuleScript", "Config", source="Config.lua")),
    item("ServerScriptService", "ServerScriptService", enfants=
         item("ModuleScript", "Sauvegarde", source="Sauvegarde.lua")
         + item("Script", "Serveur", '<token name="RunContext">0</token>', source="Serveur.server.lua")),
    item("StarterPlayer", "StarterPlayer", enfants=item("StarterPlayerScripts", "StarterPlayerScripts",
         enfants=item("LocalScript", "Client", source="Client.client.lua"))),
    item("Workspace", "Workspace",
         '<bool name="NeedsPivotMigration">false</bool><bool name="StreamingEnabled">false</bool>'),
]) + "</roblox>\n"
ET.fromstring(jeu)  # vérifie que le XML est valide
(ici / "Us_Basket_v3.rbxlx").write_text(jeu, encoding="utf-8")
print("Us_Basket_v3.rbxlx créé")
