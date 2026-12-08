#!/usr/bin/env python3
"""Construit index.json (lu chaque jour par l'usine) à partir de content/<chaîne>/<sujet>/*.yaml."""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ("topic.yaml", "claims.yaml", "script.yaml", "meta.yaml")
topics = []
for d in sorted(p for p in (ROOT / "content").glob("*/*") if p.is_dir()):
    if all((d / f).exists() for f in FILES):
        import yaml
        q = yaml.safe_load((d / "topic.yaml").read_text(encoding="utf-8")).get("question")
        topics.append({"channel": d.parent.name, "id": d.name, "question": q,
                       "files": {f: (d / f).read_text(encoding="utf-8") for f in FILES}})
(ROOT / "index.json").write_text(json.dumps({"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                             "count": len(topics), "topics": topics}, ensure_ascii=False), encoding="utf-8")
print(f"index.json : {len(topics)} sujets")
