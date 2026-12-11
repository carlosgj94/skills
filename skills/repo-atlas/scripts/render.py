#!/usr/bin/env python3
"""Build a portable Repo Atlas from a source-checked walkthrough."""

import argparse
import base64
import json
from itertools import islice
from pathlib import Path
from urllib.parse import urlsplit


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

    boundary_ids = set()
    for boundary, context in records(data, "boundaries", ("id", "label"), allow_missing=True):
        if boundary["id"] in boundary_ids:
            raise ValueError(f"{context}.id is duplicated")
        boundary_ids.add(boundary["id"])

    references = []
    node_ids = set()
    for node, context in records(data, "nodes", ("id", "label", "role"), ("kind", "boundary")):
        if node["id"] in node_ids:
            raise ValueError(f"{context}.id is duplicated")
        node_ids.add(node["id"])
        if "boundary" in node and node["boundary"] not in boundary_ids:
            raise ValueError(f"{context}.boundary refers to an unknown boundary")
        references.extend(strings(node, "paths", context))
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
        references.extend(evidence)

    for step, _ in records(data, "walkthrough", ("title", "detail"), ("source",), allow_missing=True):
        if "source" in step:
            references.append(step["source"])
    references.extend(
        row["path"]
        for row, _ in records(data, "coverage", ("path", "owner"), ("notes",), allow_missing=True)
    )
    strings(data, "unknowns", "atlas")

    links = data.get("source_links", {})
    if not isinstance(links, dict):
        raise ValueError("atlas.source_links must be an object")
    for reference, url in links.items():
        if not reference.strip() or not isinstance(url, str):
            raise ValueError("atlas.source_links must map reference labels to URLs")
        parsed = urlsplit(url)
        if parsed.scheme not in {"https", "http"} or not parsed.hostname or parsed.username is not None:
            raise ValueError(f"source link for {reference!r} must be an absolute HTTP(S) URL without credentials")

    if "exercise" in data:
        if not isinstance(data["exercise"], dict):
            raise ValueError("atlas.exercise must be an object")
        for key in ("question", "answer"):
            string(data["exercise"], key, "exercise")

    return list(dict.fromkeys(references))


def source_excerpt(root, reference):
    path, separator, suffix = reference.rpartition(":")
    if separator and suffix.isdecimal():
        line = int(suffix)
        if line < 1:
            return None
    else:
        path, line = reference, None
    relative = Path(path)
    if relative.is_absolute() or ".." in relative.parts or ".git" in relative.parts:
        return None

    start = max(1, line - 3) if line else 1
    stop = line + 3 if line else 8
    try:
        source = (root / relative).resolve()
        if ".git" in source.relative_to(root).parts or not source.is_file():
            return None
        with source.open(encoding="utf-8") as handle:
            lines = [text.rstrip("\n") for text in islice(handle, start - 1, stop)]
    except (OSError, RuntimeError, ValueError):
        return None
    if not lines or (line and line >= start + len(lines)) or any("\0" in text for text in lines):
        return None
    lines = [text if len(text) <= 500 else text[:500] + "…" for text in lines]
    return {"start": start, "line": line, "lines": lines}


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
    references = validate(data)
    data.pop("source_excerpts", None)
    if args.repo_root:
        root = args.repo_root.resolve()
        if not root.is_dir():
            raise ValueError("--repo-root must be a directory")
        links = data.get("source_links", {})
        excerpts = {}
        for reference in references:
            if reference not in links:
                excerpt = source_excerpt(root, reference)
                if excerpt:
                    excerpts[reference] = excerpt
        data["source_excerpts"] = excerpts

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
    parser.add_argument("--repo-root", type=Path, help="Repository root for embedding local source excerpts")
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
