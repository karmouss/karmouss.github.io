# Scripts sourcés — Physique du Quotidien

Réserve de sujets de Shorts (script, registre de sources, métadonnées) lue chaque jour par l'usine de production.
`index.json` regroupe tous les sujets ; l'usine ne garde que ceux qui passent ses contrôles (science, éthique, accroches).

- Écrire un lot : `CONTENT_GUIDE.md`
- Valider : `python3 tools/validate.py`
- Publier l'index : `python3 tools/build_index.py`, puis commit et push.
