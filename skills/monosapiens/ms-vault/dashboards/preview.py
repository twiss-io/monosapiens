#!/usr/bin/env python3
"""Render every dashboard template with sample data for design review.

    python3 preview.py [--data sample|empty] [--out DIR]

Writes DIR/<id>.html for each template (default DIR: $TMPDIR/ms-preview-<data>).
"""
import argparse
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--data", default="sample", choices=["sample", "empty"])
ap.add_argument("--out", default="")
a = ap.parse_args()
data = json.loads((here / f"_{a.data}.json").read_text(encoding="utf-8"))
out = Path(a.out or os.path.join(os.environ.get("TMPDIR", "/tmp"), f"ms-preview-{a.data}"))
out.mkdir(parents=True, exist_ok=True)
payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
for tpl in sorted(here.glob("*.html")):
    (out / tpl.name).write_text(tpl.read_text(encoding="utf-8").replace("__DATA__", payload), encoding="utf-8")
    print(out / tpl.name)
