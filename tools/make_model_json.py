"""Saves a trimmed copy of the live data model to tools/data/model.json.

Names, types, mandatory flags and lookup records only: no keys, URLs or tenant
details, because this repo is public. Attribute order and lookup labels come from
the spec, which the post-publish audit checks against the app, so run the audit
first and only export when its DM-* and LK-* checks have no FAIL.

  python3 tools/make_model_json.py --entities <saved context_entities result> \
      --spec <quality-app-requirements.md> --revision <N> --date <MM/DD/YYYY>
"""
import argparse
import json
from pathlib import Path

from audit_app import load_json_rows, parse_spec

TYPES = {"Date Time": "DateTime", "Phone Number": "Phone", "Binary Data": "Binary"}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("--entities", "--spec", "--revision", "--date"):
        ap.add_argument(name, required=True)
    args = ap.parse_args()
    spec_entities, spec_statics = parse_spec(args.spec)
    entities, lookups = {}, {}
    for row in sorted(load_json_rows(args.entities), key=lambda r: r["name"]):
        name = row["name"]
        live = {a["name"]: a for a in row["additionalData"]["attributes"]}
        static = row["isStatic"]
        order = list(spec_entities.get(name, {}))
        if static:
            order = ["Id", "Label", "Order", "Is_Active", "Color", "color", "IsFinal", "Days"]
        order = [a for a in order if a in live] + sorted(a for a in live if a not in order and (static or a != "Id"))
        attrs = []
        for attr in order:
            a = live[attr]
            kind = a["dataType"]
            kind = kind[: -len(" Identifier")] if kind.endswith(" Identifier") else TYPES.get(kind, kind)
            attrs.append([attr, kind, bool(a["isMandatory"])])
        entities_or_lookups = lookups if static else entities
        entities_or_lookups[name] = {"attributes": attrs}
        if static and name in spec_statics:
            lookups[name]["records"] = spec_statics[name]
    out = Path(__file__).resolve().parent / "data/model.json"
    out.write_text(json.dumps({"revision": int(args.revision), "date": args.date,
                               "entities": entities, "lookups": lookups}, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {out}: {len(entities)} entities, {len(lookups)} lookups")


if __name__ == "__main__":
    main()
