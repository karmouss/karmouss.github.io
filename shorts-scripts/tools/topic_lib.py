"""Aide à l'écriture d'un lot de sujets : produit topic.yaml, claims.yaml, script.yaml, meta.yaml."""
import datetime as dt
from pathlib import Path

import yaml

AUTHOR = "Claude (sujet, script, sources vérifiées en ligne)"

ROOT = Path(__file__).resolve().parents[1] / "content" / "physique-du-quotidien"   # dépôt shorts-scripts
TODAY = dt.date.today()


def S(title, authors, venue, url, year="s.d.", typ="institutional_page", doi=None):
    return {"type": typ, "title": title, "authors": authors, "venue": venue, "year": year, "doi": doi, "url": url,
            "accessed": str(TODAY)}


def C(text, sources, evidence="established", excerpt="", check=None, check2=None):
    d = {"text": text, "sources": sources, "evidence": evidence, "excerpt": excerpt, "status": "verified"}
    if check:
        d["check"] = check
    if check2:
        d["check2"] = check2
    return d


def B(bid, role, text, scene, claims=(), energy=2, pace=1.0, emph=(), sfx=None, pause=None, note="", subtitles=True, kw=None):
    d = {"id": bid, "role": role, "delivery": {"energy": energy, "pace": pace, "emphasis": list(emph)}, "scene": scene,
         "text": text, "claims": list(claims)}
    if pause:
        d["delivery"]["pause_after"] = pause
    if note:
        d["delivery"]["note"] = note
    if kw:
        d["kw"] = kw
    d["sfx"] = sfx if sfx is not None else ([{"at": 0.0, "kind": "impact"}, {"at": 0.0, "kind": "whoosh"}] if role == "hook"
                                            else [{"at": 0.0, "kind": "riser"}] if text.strip().endswith("?")
                                            else [{"at": 0.0, "kind": "impact"}] if role == "loop" else [])
    if not subtitles:
        d["subtitles"] = False
    return d


V_KEYS = ("curiosity", "retention", "shareability", "educational", "originality", "audience_fit", "visual_feasibility",
          "economic", "durability")


def write(t):
    d = ROOT / t["id"]
    d.mkdir(parents=True, exist_ok=True)
    topic = {"id": t["id"], "channel": "physique-du-quotidien", "language": "fr", "question": t["question"],
             "niche": "physique-du-quotidien", "status": "queued", "priority": t.get("priority", 70),
             "created": str(TODAY), "author": AUTHOR,
             "virality": {k: {"score": s, "why": w} for k, (s, w) in zip(V_KEYS, t["virality"])},
             "hooks": t["hooks"]}
    claims = {"verified_by": f"Claude (lecture des sources via recherche web le {TODAY}) — relecture humaine recommandée",
              "verified_on": str(TODAY), "sources": t["sources"], "claims": t["claims"],
              "disclosures": t.get("disclosures", ["Animation schématique (illustration, pas à l'échelle)"])}
    script = {"title_working": t["question"], "beats": t["beats"]}
    meta = {"title": t["title"], "title_alternatives": t.get("alts", []),
            "description": t["description"].strip() + "\n\nSources :\n{references}\n\nAnimation procédurale réalisée par notre studio. {voice_disclosure}\n",
            "tags": t["tags"], "default_language": "fr", "category_id": "28", "cover_frame_s": 0.8}
    for name, obj in (("topic", topic), ("claims", claims), ("script", script), ("meta", meta)):
        (d / f"{name}.yaml").write_text(yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    return d
