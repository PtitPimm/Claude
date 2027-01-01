# Maître Bâtisseur (mod Fabric, Minecraft 26.3)

La référence est `SPEC.md`. Les croquis sont dans `docs/croquis/`.

## Règles
- Coder la V1 étape par étape, dans l'ordre de « Étapes de développement » de `SPEC.md`. S'arrêter à la fin de chaque étape.
- À chaque fin d'étape : lancer `./gradlew build`, corriger les erreurs, puis expliquer en français simple quoi tester en jeu.
- Ne passer à l'étape suivante que quand l'utilisateur dit que le test est bon.
- Vérifier chaque classe et méthode de Minecraft dans les sources 26.3 décompilées. Ne rien écrire de mémoire.
- N'ajouter aucune fonction absente de `SPEC.md`. Si un point est flou, poser la question.

## Code
- Noms officiels de Minecraft, sans Yarn ni remap. Pas de codes GLFW : passer par `InputConstants`.
- `src/main` : serveur et logique commune, aucune classe client. `src/client` : affichage et envoi des actions.
- Le serveur décide de tout (reconnaissance, score, qualité, XP).
- Logique pure dans des classes sans dépendance au jeu, avec tests JUnit.
- Mixins limités au four et à l'enclume.
- Textures toutes originales.

## Commandes (Java 25)
- `./gradlew build` : compile, le `.jar` est dans `build/libs/`
- `./gradlew runClient` : lance le jeu avec le mod
- `./gradlew runServer` : lance un serveur dédié
- `./gradlew genSources` : décompile les sources de Minecraft

## Avancement
- Étape 0 (projet) : fichiers créés, test en jeu à faire.
