# Guide data and art direction

## Build a guide

Resolve the directory containing this skill, save the input JSON and any intermediate diagram in a temporary directory, and render to the agreed destination.

```bash
python3 "<skill-dir>/scripts/render.py" "<temp-dir>/guide.json" "<output-dir>/repo-atlas.html" \
  --repo-root "<repo-root>"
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
  "boundaries": [
    {"id": "client", "label": "Client"},
    {"id": "service", "label": "Import service"}
  ],
  "nodes": [
    {
      "id": "cli",
      "label": "Import command",
      "boundary": "client",
      "kind": "Entry point",
      "role": "Create work from the supplied photo paths.",
      "paths": ["src/cli.py:14"]
    },
    {
      "id": "worker",
      "label": "Import worker",
      "boundary": "service",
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
      "evidence": ["src/cli.py:22", "src/worker.py:19", "queue-client 1.4.2 · enqueue"]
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
  "source_links": {
    "queue-client 1.4.2 · enqueue": "https://example.com/queue-client/blob/v1.4.2/src/queue.py#L42"
  },
  "unknowns": ["Queue delivery guarantees depend on the configured backend."],
  "exercise": {
    "question": "Where would you handle an already imported photo?",
    "answer": "Start in the worker and check the lookup before the storage write."
  }
}
```

Required fields are `mode`, `title`, `summary`, `nodes`, and `edges`. Use `overview` or `focus` as the mode. Give each visible node a unique ID, a label, and one sentence describing its role. Edge endpoints must be node IDs. Edge status is `source` for a supported source reading, `observed` for confirmed execution, or `inferred` when uncertain. Source and observed edges require evidence. Cite a path with line number or identify the run or test that produced the observation. Optional empty sections stay out of the way. A single-component scope can have an empty edge list.

Declare `boundaries` in the order they should appear. Each boundary has a unique `id` and visible `label`. Assign a node to a boundary with its optional `boundary` field. The map outlines the groups, highlights crossing arrows, and names both sides of each crossing in the relationship list.

Use the same reference labels in node `paths`, edge `evidence`, walkthrough `source`, and inventory `path`. With `--repo-root`, a repo-relative `path:line` opens an embedded excerpt with the cited line highlighted, and a bare text-file path opens a short preview. Use line numbers for specific claims, and verify that the excerpts are relevant and suitable to include in the HTML. Directory paths and descriptions of runs can remain plain text.

For dependency evidence, use a short label that includes the resolved version or revision. Add the exact label to `source_links` with a verified permalink to the dependency source or versioned API reference. Prefer commit permalinks when available and include the relevant line or symbol anchor. Use the version from the project's lockfile, resolved manifest, or recorded checkout. Report an unresolved dependency citation as an open question when an exact reference can't be verified.

## Art direction

Use the template as the source of truth for presentation. Aim for warm ivory and rich cobalt ink, with serif display type, small utilitarian sans, thin rules, wide margins, and panoramic artwork inspired by engraved travel prints. Keep controls quiet and clear. Prefer short paragraphs, functional labels, and a distinct visual at each level of explanation.

If making original art, ask for a broad duotone editorial engraving in cobalt on warm uncoated paper. Use crosshatching or halftone, a horizon or architectural silhouette, and deliberate open space. Choose a subject that serves as visual context for the chapter. Use an establishing view for an overview and a closer subject for a focused guide. Keep words, logos, and precise architecture out of the illustration. Put all exact relationships and labels in the diagram.
