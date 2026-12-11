# Guide data and art direction

## Build a guide

Resolve the directory containing this skill. Write a JSON input in the work area, then run:

```bash
python3 "<skill-dir>/scripts/render.py" guide.json repo-atlas.html
```

Append `--archify diagram.html` when you have a local standalone HTML diagram actually produced by Archify. Codex authors the diagram from verified relationships in the repo. Use Archify's native input and its documented rendering workflow. Do not fetch or install a third-party tool as a side effect of generating a guide. Existing source references in the rest of the guide keep the explanation useful for local and private repositories.

The renderer embeds the appropriate bundled illustration. To use custom local raster art, pass `--image art.webp --image-alt "Brief description of the illustration"`. The result embeds its assets and uses no CDN. Use the filename `repo-atlas.html` for an overview or a descriptive name such as `repo-atlas-import-flow.html` when several focused guides sit together.

## Input

The format is the same at both zoom levels. This short example illustrates the fields. Expand the map and inventory to match the actual scope.

```json
{
  "mode": "focus",
  "title": "Photo imports",
  "summary": "Follow a file from import command to storage and indexing.",
  "revision": "Working tree",
  "nodes": [
    {
      "id": "cli",
      "label": "Import command",
      "kind": "Entry point",
      "role": "Create work from the supplied photo paths.",
      "paths": ["src/cli.py:14"]
    },
    {
      "id": "worker",
      "label": "Import worker",
      "kind": "Worker",
      "role": "Process queued photos and record imports.",
      "paths": ["src/worker.py:19"]
    }
  ],
  "edges": [
    {
      "from": "cli",
      "to": "worker",
      "label": "Enqueue imported paths",
      "status": "source",
      "evidence": ["src/cli.py:22", "src/worker.py:19"]
    }
  ],
  "walkthrough": [
    {
      "title": "Start the import",
      "detail": "The CLI turns the input paths into queue entries.",
      "source": "src/cli.py:22"
    }
  ],
  "coverage": [
    {"path": "src/worker.py", "owner": "Import worker", "notes": "Processes queued paths"}
  ],
  "unknowns": ["Queue delivery guarantees depend on the configured backend."],
  "exercise": {
    "question": "Where would you handle an already imported photo?",
    "answer": "Start in the worker and check the lookup before the storage write."
  }
}
```

Required fields are `mode`, `title`, `summary`, `nodes`, and `edges`. Use `overview` or `focus` as the mode. Give each visible node a unique ID, a label, and one sentence describing its role. Edge endpoints must be node IDs. Edge status is `source` for a supported source reading, `observed` for confirmed execution, or `inferred` when uncertain. Source and observed edges require evidence. Cite a path with line number or identify the run or test that produced the observation. Optional empty sections stay out of the way. A single-component scope can have an empty edge list.

## Art direction

Use the template as the source of truth for presentation. Aim for warm ivory and rich cobalt ink, with serif display type, small utilitarian sans, thin rules, wide margins, and panoramic artwork inspired by engraved travel prints. Keep controls quiet and clear. Prefer short paragraphs, functional labels, and a distinct visual at each level of explanation.

If making original art, ask for a broad duotone editorial engraving in cobalt on warm uncoated paper. Use crosshatching or halftone, a horizon or architectural silhouette, and deliberate open space. Choose a subject that serves as visual context for the chapter. Use an establishing view for an overview and a closer subject for a focused guide. Keep words, logos, and precise architecture out of the illustration. Put all exact relationships and labels in the diagram.
