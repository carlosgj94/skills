#!/usr/bin/env python3
"""Build a portable Repo Atlas from a source-checked walkthrough."""

import argparse
import base64
import json
from pathlib import Path


ASSETS = Path(__file__).resolve().parents[1] / "assets"
DEFAULT_ART = {
    "overview": ("overview.webp", "Cobalt engraving of a coastal town and its harbor."),
    "focus": ("focus.webp", "Cobalt engraving of a railway junction and a steam locomotive."),
}


def string(record, field, context, optional=False):
    if optional and field not in record:
        return
    if not isinstance(record.get(field), str) or not record[field].strip():
        raise ValueError(f"{context}.{field} must be a non-empty string")


def array(record, field, context, optional=False):
    if optional and field not in record:
        return []
    value = record.get(field)
    if not isinstance(value, list):
        raise ValueError(f"{context}.{field} must be an array")
    return value


def strings(record, field, context):
    values = array(record, field, context, optional=True)
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ValueError(f"{context}.{field} must contain non-empty strings")
    return values


def records(data, field, required=(), optional=(), allow_missing=False):
    for index, value in enumerate(array(data, field, "atlas", optional=allow_missing)):
        context = f"{field}[{index}]"
        if not isinstance(value, dict):
            raise ValueError(f"{context} must be an object")
        for key in required:
            string(value, key, context)
        for key in optional:
            string(value, key, context, optional=True)
        yield value, context


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("atlas must be a JSON object")
    string(data, "mode", "atlas")
    if data["mode"] not in DEFAULT_ART:
        raise ValueError("atlas.mode must be overview or focus")
    for field in ("title", "summary"):
        string(data, field, "atlas")
    string(data, "revision", "atlas", optional=True)

    node_ids = set()
    for node, context in records(data, "nodes", ("id", "label", "role"), ("kind",)):
        if node["id"] in node_ids:
            raise ValueError(f"{context}.id is duplicated")
        node_ids.add(node["id"])
        strings(node, "paths", context)
    if not node_ids:
        raise ValueError("atlas.nodes must contain at least one node")

    for edge, context in records(data, "edges", ("from", "to", "label", "status")):
        if edge["from"] not in node_ids or edge["to"] not in node_ids:
            raise ValueError(f"{context} refers to an unknown node")
        if edge["status"] not in {"source", "observed", "inferred"}:
            raise ValueError(f"{context}.status must be source, observed, or inferred")
        evidence = strings(edge, "evidence", context)
        if edge["status"] != "inferred" and not evidence:
            raise ValueError(f"{context} needs evidence for its {edge['status']} status")

    list(records(data, "walkthrough", ("title", "detail"), ("source",), allow_missing=True))
    list(records(data, "coverage", ("path", "owner"), ("notes",), allow_missing=True))
    strings(data, "unknowns", "atlas")

    if "exercise" in data:
        if not isinstance(data["exercise"], dict):
            raise ValueError("atlas.exercise must be an object")
        for key in ("question", "answer"):
            string(data["exercise"], key, "exercise")


def embed_image(path, alt):
    raw = path.read_bytes()
    if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        mime = "image/webp"
    elif raw.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif raw.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    else:
        raise ValueError(f"{path.name} must be a WebP, PNG, or JPEG image")
    encoded = base64.b64encode(raw).decode("ascii")
    return {"src": f"data:{mime};base64,{encoded}", "alt": alt}


def render(args):
    data = json.loads(args.data.read_text(encoding="utf-8"))
    validate(data)

    default_file, default_alt = DEFAULT_ART[data["mode"]]
    data["image"] = embed_image(args.image or ASSETS / default_file, args.image_alt or default_alt)
    data.pop("archify", None)
    if args.archify:
        data["archify"] = args.archify.read_text(encoding="utf-8")

    # This JSON is embedded in an HTML raw-text element.
    payload = json.dumps(data, ensure_ascii=False)
    payload = payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    template = (ASSETS / "page.html").read_text(encoding="utf-8")
    if template.count("__ATLAS_DATA__") != 1:
        raise ValueError("expected one data marker in the page template")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(template.replace("__ATLAS_DATA__", payload), encoding="utf-8")
    print(args.output.resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Walkthrough JSON")
    parser.add_argument("output", type=Path, help="Output HTML path")
    parser.add_argument("--archify", type=Path, help="Local Archify HTML to embed")
    parser.add_argument("--image", type=Path, help="Optional custom WebP, PNG, or JPEG")
    parser.add_argument("--image-alt", help="Description of the custom image")
    args = parser.parse_args()
    if bool(args.image) != bool(args.image_alt and args.image_alt.strip()):
        parser.error("--image and --image-alt are used together")
    try:
        render(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Repo Atlas: {error}\n")


if __name__ == "__main__":
    main()
