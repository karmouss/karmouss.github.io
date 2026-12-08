# Guide d'écriture — scripts sourcés « Physique du Quotidien »

Ce dépôt alimente l'usine à Shorts de PhysiqueDuQuotidien. Chaque jour, l'usine télécharge `index.json`,
contrôle chaque sujet avec ses propres portes (science, éthique, accroches, scènes) et produit les Shorts.
**Un sujet refusé ne sera jamais produit** : mieux vaut 4 sujets impeccables que 8 approximatifs.

## 1. Le travail d'un lot (session quotidienne)

1. Lire ce guide, `tools/rules.yaml`, et 1 ou 2 exemples dans `examples/`.
2. Choisir **4 nouvelles questions** dans la réserve (section 7) ou en proposer d'autres du même esprit.
   Vérifier qu'elles ne sont pas déjà traitées : `content/` et `tools/known_topics.yaml`.
   Varier les domaines d'un lot à l'autre (optique, chaleur, mécanique, sons, eau, météo, astronomie, électricité).
3. Pour chaque question : **rechercher les sources en ligne** (recherche web puis lecture de la page).
   Chaque chiffre et chaque affirmation doivent être lus dans la source, jamais tirés de la mémoire.
4. Écrire le lot dans `examples/lot<N>.py` avec `tools/topic_lib.py` (fonctions `S`, `C`, `B`, `write`), puis l'exécuter :
   `python3 examples/lot<N>.py` (écrit `content/physique-du-quotidien/<id>/*.yaml`).
5. Valider : `python3 tools/validate.py` → **tous les sujets doivent être OK**. Corriger sinon.
6. Reconstruire l'index : `python3 tools/build_index.py`.
7. Commit (`Lot <N> : 4 sujets sourcés`) et push sur `main`. GitHub Pages publie l'index en quelques minutes.

Identifiants : `NNN-mots-cles` (3 chiffres, à la suite du plus grand numéro existant, minuscules, tirets, sans accents).

## 2. Politique scientifique (non négociable)

- Sources acceptées, par ordre de préférence : organismes publics (NASA, NOAA, NWS, USGS, FDA, EPA, Météo-France, CNRS,
  ESA), manuels universitaires ouverts (OpenStax), universités, encyclopédies reconnues (Britannica), articles relus par
  des pairs. Presse et vulgarisation seulement en complément. Wikipédia : en appui, jamais seule pour un chiffre.
- **Jamais** de source, d'étude, de DOI, d'auteur ou de chiffre inventé. Si une affirmation n'est pas trouvée, on la retire.
- Affirmation surprenante : 2 sources indépendantes quand c'est possible.
- Chaque source : `title`, `authors` (liste ; l'organisme si pas d'auteur), `venue`, `year` (« s.d. » si la page n'est pas
  datée), `url` en https, `accessed` (automatique).
- Chaque affirmation (`C1`…) : `text` (français, précis, avec les nombres), `sources`, `evidence`
  (`established`, `review`, `measurement`, `model`, `standard`, `calculation`), `excerpt` (paraphrase courte de ce que
  dit la source, moins de 15 mots cités), `status: verified`.
- Calcul : `evidence: calculation` et un `check` recalculé automatiquement
  (`ratio`, `product`, `power_ratio`, `percent_change`, `contact_temperature`).
- **Tout nombre prononcé ou affiché** (y compris les mots « deux », « trois », « dix », « cent »…) doit figurer dans le
  texte d'au moins une affirmation. Astuce : écrire le nombre en chiffres dans l'affirmation (« 2 parois », « 3 façons »).

## 3. Structure d'un script (35 à 45 secondes, 75 à 130 mots)

| Beat | Rôle | Règle |
|---|---|---|
| b01 | `hook` | ≤ 12 mots, fini en ~3 s, paradoxe ou fait surprenant **vrai** (sourcé). Identique à la 1re accroche de `topic.yaml`. |
| b02 | `setup` | Pose le décor. |
| b03 | `setup` | Une **question** qui finit par « ? » (avant 11 s). Pas d'affirmation requise. |
| b04 | `reveal` | La clé de la réponse (commence après ~8 s). |
| b05–b06 | `explain` | Le mécanisme, en images. |
| b07 | `payoff` | La conclusion claire (avant 85 % de la durée). |
| b08 | `twist` | (facultatif) Prolongement surprenant et sourcé. |
| b09 | `loop` | Écho de l'accroche (reprend ses mots-clés) pour boucler la vidéo. |

- 8 ou 9 beats, ≤ 24 mots par beat. Français simple, tutoiement, phrases courtes, zéro jargon non expliqué.
- Interdits : putaclic (« choquant », « personne ne te dit »…), peur, promotion, appels à s'abonner, toute mention
  religieuse, alcool, jeux d'argent, astrologie, etc. (liste complète dans `tools/rules.yaml`).
- `delivery` : `energy` 1 à 3 (3 pour l'accroche, la révélation et la conclusion), `pace` 0,9 à 1,1, `emphasis` = mots
  à appuyer. `subtitles: False` sur le dernier beat si son texte est déjà affiché en grand.
- Bruitages (`sfx`) : automatiques via `B()` ; possibles : whoosh, impact, impact_soft, frost, riser, ticks, hiss, sizzle.

## 4. Scènes génériques (une par beat)

Champs communs : `kicker` (titre en haut, ≤ 28 caractères conseillé, MAJUSCULES), `tint` (cold|warm|hot|neutral),
`note` (mention discrète), `at` (mot du texte qui déclenche l'apparition), couleurs : `cold`, `warm`, `hot`, `accent`,
`muted`, `green`, `blue`, `violet`, `red`, `water`, `glass`…

| type | paramètres | usage |
|---|---|---|
| `title` | `icon`, `big` (texte), `marks` (true/false : points d'interrogation), `color` | accroche, question |
| `icon` | `icon`, `label` (puce), `fx` (float, pulse), `level` (thermometer), `twinkle` (star) | un objet + une idée |
| `compare` | `left`/`right` : {`icon`, `label`, `value`, `color`}, `winner` (left/right), `vs_text`, `at` | A contre B |
| `number` | `value` (nombre), `from`, `decimals`, `prefix`, `unit`, `caption`, `icon`, `color` | un chiffre fort |
| `bars` | `items` : [{`label`, `value`, `color`, `at`}], `unit`, `scale` (log) | 2 à 5 valeurs comparées |
| `steps` | `items` : [{`icon`, `text`, `at`, `color`}] (2 à 4) | un mécanisme en étapes |
| `particles` | `mode` (solid, solid_open, liquid, gas), `to` (mode final), `heat` 0–1, `n`, `label`, `water`, ou `boxes` (2 boîtes) | molécules, états, pression |
| `wave` | `waves` : [{`wavelength` px, `amp`, `color`, `label`, `at`}], `speed` | lumière, son, interférences |
| `ray` | `n1`, `n2`, `angle`, `label`, `ghost` (trajet supposé), `top_label`, `bottom_label` | réfraction |
| `scatter` | `path` (short|long), `earth` (true), `label` | diffusion de la lumière |
| `arrows` | `icon`, `arrows` : [{`dir` up/down/left/right, `label`, `color`, `size` 0–1, `at`}] | forces |
| `outro` | `icon`, `big` (texte final), `color` | boucle finale |

Icônes disponibles : voir `tools/rules.yaml` (glaçon, verre, paille, goutte, molécule d'eau, soleil, Terre, montagne,
casserole, thermomètre, sel, flocon, éclair, nuage, orage, haut-parleur, chronomètre, avion, ballon, bulle, bateau,
bloc d'acier, pneu, manomètre, arc-en-ciel, thermos, tasse, mer, étoile, planète, Lune, roche, flamme, micro-ondes,
ampoule, loupe, charges, règle, coucher de soleil). **Aucun être animé** (personne, animal, visage, main) n'est dessiné.

Varier : au moins 5 types de scènes différents par script, et pas deux fois la même scène à la suite.

## 5. Accroches (`topic.yaml › hooks`)

2 accroches au moins : `text`, `technique` (paradoxe, fait_contre_intuitif, question_inattendue, revelation_visuelle,
changement_echelle, demonstration, comparaison, probleme_mysterieux, phenomene_meconnu, experience_de_pensee),
`visual`, `claims` (affirmations qui prouvent la promesse). La première sert de b01.

## 6. Métadonnées (`meta.yaml`)

`title` ≤ 70 caractères, finit par « #shorts », promesse tenue par la vidéo. `description` : 2 à 4 phrases qui résument
la réponse ; `write()` ajoute automatiquement les blocs `{references}` (sources) et `{voice_disclosure}`.
`tags` : 5 à 8 mots-clés en français.

## 7. Réserve de questions (à piocher, puis retirer de la liste)

Optique : pourquoi un miroir inverse la gauche et la droite ? · pourquoi voit-on des mirages sur la route en été ? ·
pourquoi les nuages sont blancs ? · pourquoi l'eau de la piscine paraît moins profonde ? · comment marche une loupe ?
Chaleur : pourquoi le carrelage paraît plus froid que le tapis ? · pourquoi souffle-t-on sur la soupe ? ·
pourquoi la buée se forme sur le miroir ? · pourquoi une canette sort plus froide du frigo que la bouteille en plastique ? ·
pourquoi la neige crisse sous les pas ? · comment fonctionne un frigo ?
Mécanique : pourquoi on se penche dans un virage ? · pourquoi une toupie tient debout ? · pourquoi la ceinture de
sécurité sauve des vies (inertie) ? · pourquoi une paille peut aspirer ? · pourquoi les pneus ont des rainures ?
Sons : pourquoi entend-on la mer dans un coquillage ? · pourquoi notre voix enregistrée sonne bizarre ? ·
pourquoi le son porte plus loin la nuit ? · pourquoi la sirène change de son en passant (effet Doppler) ?
Eau et air : pourquoi les gouttes de pluie ne sont pas en forme de larme ? · pourquoi une montgolfière monte ? ·
pourquoi le vent souffle ? · pourquoi la pluie sent quand elle tombe sur le sol sec (pétrichor) ? ·
pourquoi l'eau gazeuse pétille ? · pourquoi un ballon d'hélium monte ?
Astronomie : pourquoi il fait plus froid en montagne alors qu'on est plus près du Soleil ? · pourquoi la Lune
montre toujours la même face ? · pourquoi il y a des saisons ? · pourquoi on ne sent pas la Terre tourner ?
Électricité : pourquoi prend-on une décharge en touchant une poignée ? · comment marche une pile ? ·
pourquoi les oiseaux sur les fils ne sont pas électrocutés ? (texte seulement, pas d'animal dessiné)
