#!/usr/bin/env python3
"""Validateur autonome des sujets (mêmes règles que les portes de l'usine) — à lancer avant chaque publication de lot.

Usage : python3 tools/validate.py [dossier_sujet ...]   (sans argument : tous les sujets de content/)
Sortie : OK / KO par sujet, avec les erreurs. Code de retour 1 si au moins un sujet est refusé.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
R = yaml.safe_load((ROOT / "tools" / "rules.yaml").read_text(encoding="utf-8"))
NUM_WORDS = {"dix": 10, "vingt": 20, "trente": 30, "quarante": 40, "cinquante": 50, "soixante": 60, "cent": 100,
             "mille": 1000, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5}
FACTUAL = {"hook", "reveal", "explain", "payoff", "twist"}
DISPLAY = ("kicker", "big", "label", "caption", "note", "cta", "text", "value", "ghost", "top_label", "bottom_label", "prefix")
ID_RE = re.compile(r"^\d{3}-[a-z0-9-]{3,60}$")
CHECKS = {
    "contact_temperature": lambda e1, t1, e2, t2: (e1 * t1 + e2 * t2) / (e1 + e2),
    "ratio": lambda a, b: a / b, "product": lambda a, b: a * b,
    "power_ratio": lambda a, b, n: (a / b) ** n, "percent_change": lambda a, b: (b - a) / a * 100,
}


def numbers(text: str) -> set[float]:
    out = {float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", text.replace(" ", "").replace(" ", ""))}
    for w, v in NUM_WORDS.items():
        if re.search(rf"\b{w}\b", text.lower()):
            out.add(float(v))
    return out


def scene_numbers(scene: dict) -> set[float]:
    out: set[float] = set()

    def walk(d):
        for k, v in d.items():
            if isinstance(v, dict):
                walk(v)
            elif isinstance(v, list):
                for it in v:
                    if isinstance(it, dict):
                        walk(it)
            elif k in DISPLAY and v is not None:
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    out.add(abs(float(v)))
                else:
                    out.update(numbers(str(v)))
    walk(scene)
    if scene.get("type") == "number" and "from" in scene:
        out.discard(abs(float(scene["from"])))
    return out


def find(text: str, terms) -> list[str]:
    t = text.lower()
    return [w for w in terms if re.search(r"(?<!\w)" + re.escape(w.lower()) + r"(?!\w)", t)]


def check_scene(bid: str, sc) -> list[str]:
    if not isinstance(sc, dict):
        return [f"{bid} : la scène doit être un dictionnaire (scènes génériques)"]
    e = []
    if sc.get("type") not in R["scene_types"]:
        return [f"{bid} : type de scène inconnu {sc.get('type')}"]
    icons = [sc.get("icon")] + [sc.get(k, {}).get("icon") for k in ("left", "right") if isinstance(sc.get(k), dict)] + \
            [i.get("icon") for i in sc.get("items", [])]
    e += [f"{bid} : icône inconnue {i}" for i in icons if i and i not in R["icons"]]
    t = sc["type"]
    if t == "number" and not isinstance(sc.get("value"), (int, float)):
        e.append(f"{bid} : scène number sans value numérique")
    if t in ("bars", "steps") and not sc.get("items"):
        e.append(f"{bid} : scène {t} sans items")
    if t == "compare" and not (sc.get("left") and sc.get("right")):
        e.append(f"{bid} : scène compare sans left/right")
    if t == "particles" and not (sc.get("mode") or sc.get("boxes")):
        e.append(f"{bid} : scène particles sans mode ni boxes")
    for k in ("kicker",):
        if sc.get(k) and len(sc[k]) > 34:
            e.append(f"{bid} : {k} trop long (> 34 caractères)")
    return e


def validate(d: Path, known_questions: dict[str, str]) -> list[str]:
    e = []
    for f in ("topic.yaml", "claims.yaml", "script.yaml", "meta.yaml"):
        if not (d / f).exists():
            return [f"fichier manquant : {f}"]
    T = yaml.safe_load((d / "topic.yaml").read_text(encoding="utf-8"))
    L = yaml.safe_load((d / "claims.yaml").read_text(encoding="utf-8"))
    Sc = yaml.safe_load((d / "script.yaml").read_text(encoding="utf-8"))
    M = yaml.safe_load((d / "meta.yaml").read_text(encoding="utf-8"))
    if T.get("id") != d.name or not ID_RE.match(d.name):
        e.append("id du sujet invalide ou différent du nom du dossier")
    q = (T.get("question") or "").strip().lower()
    if q in known_questions and known_questions[q] != d.name:
        e.append(f"question déjà traitée par {known_questions[q]}")
    if T.get("status") != "queued":
        e.append("status doit être « queued »")
    # registre
    src, claims = L.get("sources", {}), L.get("claims", {})
    for sid, s in src.items():
        for f in ("title", "authors", "year", "url"):
            if not s.get(f):
                e.append(f"source {sid} : {f} manquant")
        if s.get("url") and not str(s["url"]).startswith("https://"):
            e.append(f"source {sid} : URL https obligatoire")
    for cid, c in claims.items():
        for f in ("text", "sources", "evidence", "status"):
            if not c.get(f):
                e.append(f"{cid} : {f} manquant")
        if c.get("evidence") not in R["evidence"]:
            e.append(f"{cid} : niveau de preuve inconnu")
        if c.get("status") != "verified":
            e.append(f"{cid} : statut « verified » requis")
        e += [f"{cid} : source inconnue {s}" for s in c.get("sources", []) if s not in src]
        for key in ("check", "check2"):
            ck = c.get(key)
            if ck:
                v = CHECKS[ck["fn"]](**ck["args"])
                if "expect" in ck and abs(v - ck["expect"]) > ck.get("tol", 1e-6):
                    e.append(f"{cid} : recalcul {v:.4g} ≠ {ck['expect']}")
    cnum = set().union(*[numbers(c["text"]) for c in claims.values()]) if claims else set()
    # script
    beats = Sc.get("beats", [])
    if not 7 <= len(beats) <= 10:
        e.append(f"{len(beats)} beats (attendu 7 à 10)")
    roles = [b.get("role") for b in beats]
    if roles[:1] != ["hook"] or roles[-1:] != ["loop"]:
        e.append("le premier beat doit être hook et le dernier loop")
    for r in ("reveal", "payoff"):
        if r not in roles:
            e.append(f"aucun beat {r}")
    qi = next((i for i, b in enumerate(beats) if b["text"].strip().endswith("?")), None)
    if qi is None or qi > 3:
        e.append("une question (texte finissant par « ? ») doit être posée dans les 4 premiers beats")
    words = sum(len(b["text"].split()) for b in beats)
    if not 75 <= words <= 130:
        e.append(f"{words} mots (attendu 75 à 130, soit environ 28 à 48 s)")
    if beats and len(beats[0]["text"].split()) > 12:
        e.append("accroche trop longue (> 12 mots)")
    for b in beats:
        n = len(b["text"].split())
        if n > 24:
            e.append(f"{b['id']} : {n} mots (> 24, plan trop long)")
        if b.get("role") in FACTUAL and not b.get("claims"):
            e.append(f"{b['id']} : beat factuel sans affirmation")
        e += [f"{b['id']} : affirmation inconnue {c}" for c in b.get("claims", []) if c not in claims]
        e += [f"{b['id']} : nombre {x:g} prononcé, absent du registre" for x in numbers(b["text"]) if x not in cnum]
        e += [f"{b['id']} : nombre {x:g} affiché, absent du registre" for x in scene_numbers(b["scene"])
              if isinstance(b.get("scene"), dict) and x not in cnum]
        e += check_scene(b["id"], b.get("scene"))
        for sx in b.get("sfx", []):
            if sx.get("kind") not in R["sfx"]:
                e.append(f"{b['id']} : bruitage inconnu {sx.get('kind')}")
    # accroches
    hooks = T.get("hooks", [])
    if not any(h.get("claims") and h.get("technique") in R["hook_techniques"] for h in hooks):
        e.append("aucune accroche éligible (claims + technique autorisée)")
    if beats and hooks and beats[0]["text"] != hooks[0]["text"]:
        e.append("le texte du beat b01 doit être la première accroche")
    # éthique (titre, description, accroches, script)
    E = R["ethics"]
    texts = [M.get("title", ""), M.get("description", "")] + [h["text"] for h in hooks] + [b["text"] for b in beats]
    blob = "\n".join(texts)
    for k in ("clickbait", "fear_markers", "religious_markers", "promotion_markers"):
        hit = find(blob, E[k])
        if hit:
            e.append(f"éthique ({k}) : {hit}")
    for cat, terms in E["categories"].items():
        hit = find(blob, terms)
        if hit:
            e.append(f"éthique (catégorie {cat}) : {hit}")
    if "{references}" not in M.get("description", "") or "{voice_disclosure}" not in M.get("description", ""):
        e.append("meta.description doit contenir {references} et {voice_disclosure}")
    if len(M.get("title", "")) > 100:
        e.append("titre > 100 caractères")
    return e


def main(args):
    base = ROOT / "content"
    dirs = [Path(a).resolve() for a in args] or sorted(p for p in base.glob("*/*") if p.is_dir())
    known = {}
    for p in sorted(base.glob("*/*/topic.yaml")):
        t = yaml.safe_load(p.read_text(encoding="utf-8"))
        known.setdefault((t.get("question") or "").strip().lower(), p.parent.name)
    for q in yaml.safe_load((ROOT / "tools" / "known_topics.yaml").read_text(encoding="utf-8")) or []:
        known.setdefault(q.strip().lower(), "hors dépôt")
    bad = 0
    for d in dirs:
        errs = validate(d, known)
        bad += bool(errs)
        print(("OK " if not errs else "KO ") + d.name + ("" if not errs else "\n   - " + "\n   - ".join(errs[:12])))
    print(f"{len(dirs) - bad}/{len(dirs)} sujet(s) valides")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
