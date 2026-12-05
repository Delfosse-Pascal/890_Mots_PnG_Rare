# 890 Mots PnG Rare — Site hors-ligne

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « 890_Mots_PnG_Rare »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/890_Mots_PnG_Rare/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 1 · code : 1 · sous-dossiers (non versionnés) : 2 |
| `image/` | HTML : 1 · sous-dossiers (non versionnés) : 3 |
| `musique/` | HTML : 1 · audio : 7 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Site statique navigable depuis le système de fichiers (`file://`). HTML/CSS/JS pur, sans framework, sans dépendance Internet bloquante.

## Ouverture locale

Double-cliquer sur `index.html` à la racine. Le navigateur (Chrome, Firefox, Edge récent) ouvre le hub d'accueil.

## Structure

```
890_Mots_PnG_Rare/
├── index.html                          ← accueil racine (hub)
├── README.md
├── image/
│   ├── index.html                      ← hub des collections d'images
│   ├── 330_Mots_PnG_A/
│   │   ├── index.html                  ← galerie page 1
│   │   ├── page-2.html
│   │   ├── page-3.html
│   │   ├── page-4.html
│   │   └── page-5.html                 ← 230 PNG / 5 pages
│   ├── 330_Mots_PnG_B/
│   │   ├── index.html  …  page-7.html  ← 330 PNG+JPG / 7 pages
│   └── 330_Mots_PnG_C/
│       ├── index.html  …  page-7.html  ← 330 PNG / 7 pages
└── musique/
    └── index.html                      ← 7 MP3 (lecteur HTML5)
```

## Fonctionnalités

- **Trois menus** centrés sur chaque page (triple-verrouillage CSS `!important` + `style=""` + JS `setProperty` au `DOMContentLoaded`) :
  - Menu principal : 11 entrées vers les sections du site Pascal Delfosse.
  - Menu social : Pinterest, Flickr, Tumblr, X, YouTube.
  - Barre d'outils : Musique, Police, Accueil, Mode clair/sombre.
- **Lightbox** : clic sur une image ouvre une visionneuse plein écran. Flèches gauche/droite pour naviguer. Échap pour fermer.
- **Persistance** (`localStorage`) :
  - Thème clair/sombre (`theme`).
  - Police courante parmi 5 (`font-idx`) : Calligraphique, Courier, Georgia, Trebuchet, Verdana.
- **Lecteur musique** : ouvre `musique/index.html` dans une fenêtre séparée nommée (`lecteurMusique`, 480×380). La fenêtre nommée est réutilisée d'une page à l'autre — l'audio persiste entre navigations.
- **Pagination** : galeries paginées par 50 médias max. Précédent / numéros / Suivant. Page courante non cliquable.
- **Variation de mise en page** : tuiles de formes différentes (cercle, hexagone, losange, trapèze, rectangle, carré), dégradés et motifs d'arrière-plan déterministes par page.
- **Mode hors-ligne** : aucune ressource externe requise. Tout le CSS et JS critique est inliné. Les feuilles distantes (filedn.eu) sont chargées en bonus avec `onerror="this.remove()"` — leur indisponibilité n'altère pas l'expérience.

## Notes sur ressources externes

- `style.css`, `basedusite.css` : enrichissement visuel optionnel. Tombent silencieusement si pas de réseau.
- `script.js` (distant) : **exclu** — il installe un `MutationObserver` non borné sur `document.documentElement` (audit §4), ce qui viole les règles dures JS du cahier des charges (boucle de re-déclenchement). Son équivalent (menu social statique) est inliné.
- `menu.js` : **exclu** par décision du cahier des charges (il écrasait `<header>` et détruisait la barre d'outils).

## Compatibilité

Chrome, Firefox, Edge récents (≥ 2 ans). Le site fonctionne en `file://`, aucun serveur HTTP n'est nécessaire.

## Récapitulatif chiffré

- **Médias indexés** : 897 (890 PNG/JPG + 7 MP3).
- **Pages HTML produites** : 22 (1 racine + 1 hub `image/` + 5+7+7 galeries d'images + 1 musique).
- **Collections** : 4 dossiers média (`330_Mots_PnG_A`, `330_Mots_PnG_B`, `330_Mots_PnG_C`, `musique`).
- **Hub intermédiaire** : 1 (`image/`).

## Curseurs

Pas de curseurs (`.cur`, `.ani`) détectés dans cette arborescence. Pour mémoire, si des curseurs étaient ajoutés, l'installation Windows se ferait via :
*Paramètres → Périphériques → Souris → Options de souris supplémentaires → Pointeurs → Parcourir.*

## Régénération

Le site est entièrement statique. Toute modification de l'arborescence média nécessite une régénération via le script (supprimé après livraison). Le générateur garantit l'idempotence : deux exécutions consécutives sur la même arborescence produisent un résultat strictement identique.
