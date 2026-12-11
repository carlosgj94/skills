# Integration checks

Use the installed skills' instructions and runtime requirements. Run the checks from a temporary work area on fixtures before reading the target repository for analysis. Capture the failing command or skill phase and its diagnostic if a check fails.

## Understand Anything

1. Locate and load the `understand` skill and its supporting runtime. In Codex, invoke `$understand` or follow the installed skill's workflow directly.
2. Run it on a tiny temporary Git repository containing two committed source files with a local import. Generate a source graph, or refresh a previously generated fixture graph after committing a change to one of the files.
3. Parse the tool-produced `.ua/knowledge-graph.json` and verify that it includes the fixture files. For an installation using the legacy data directory, check `.understand-anything/knowledge-graph.json`.

For the guide, reuse an existing graph only after checking that its revision, source coverage, and relevant working-tree files match the requested scope. Use the installed skill's normal incremental workflow where it detects the changes. Rebuild if it would otherwise reuse a graph that misses relevant worktree changes. If the workflow writes new generated files into its analysis root, use a temporary working copy that preserves the relevant source and Git context unless the user requested those files in the project.

## Archify

1. Locate and load the installed `archify` skill, its renderer, and the dependencies required by its delivery workflow.
2. Render a shipped example to a temporary HTML path using the installed skill's native delivery command and required checks. For versions with `finalize`, the sequence example provides a check.

   ```bash
   node "<archify-skill>/bin/archify.mjs" finalize sequence \
     "<archify-skill>/examples/cache-miss-request.sequence.json" "<temp-dir>/archify-check.html" \
     --quality showcase --json
   ```

3. Check that the run passes and produces standalone interactive HTML. Use the renderer's browser evidence when available, or open the HTML and exercise a diagram interaction when a browser is available. If the required browser gate cannot find an existing Chrome, Chromium, or Edge executable, point `ARCHIFY_CHROME` to it and retry. [Archify browser requirements](https://github.com/tt-a1i/archify/blob/main/archify/references/delivery-contract.md#automated-browser-evidence)

For the guide, author native Archify input from the verified relationships, run the same delivery workflow in the temporary work area, and pass the resulting HTML to Repo Atlas.

## Authorized setup

Use the upstream instructions for the current agent, platform, and authorized installation scope. If installation needs permission, name the tool and scope and offer the bundled fallback alongside setup. After an authorized install, reload skill discovery if needed and rerun both checks.

- Understand Anything documents its Codex installer, skill invocation, and restart step. [Understand Anything installation](https://github.com/Egonex-AI/Understand-Anything#-multi-platform-installation)
- Archify documents its installation scopes and agent selection. Select the skills covered by the user's authorization. [Archify installation](https://github.com/tt-a1i/archify#1-install)
