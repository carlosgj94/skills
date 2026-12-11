---
name: repo-atlas
description: Create a visual, source-linked guide to a whole repository, project architecture, or a specific module, feature, workflow, or code path. Use for repo onboarding, understanding unfamiliar or AI-generated code, tracing how a subsystem works, or learning where to make a change. Use Understand Anything for discovery and Archify for interactive diagrams by default. Render every guide in the same illustrated editorial style.
---

# Repo Atlas

Deliver an interactive HTML guide that helps the reader locate and change the relevant code. Keep the same cobalt-and-ivory visual identity at every zoom level. Read [guide-data.md](references/guide-data.md) before authoring the guide or invoking the renderer.

## Preflight

Before analyzing the target repository, run the [integration checks](references/integrations.md). Verify that Understand Anything can generate or refresh a source graph and that Archify can produce interactive HTML. If either integration is missing, install it from its documented source when authorized, then rerun both checks.

If setup is blocked, report the tool and exact failing step, error, or missing permission. Ask whether to proceed with the bundled fallback and wait for the user's answer. With approval, keep using any integration that passed. Use the same decision if an integration fails during guide generation.

## Choose the destination

Use the destination the user specifies. If they haven't specified one, ask whether the final HTML should live inside the project, in a durable folder outside the project, or in temporary storage. Keep intermediate JSON, diagrams, and other working files in a temporary directory by default.

## Choose the scope

- **Overview.** Identify the main apps, packages, entry points, services, data stores, and external boundaries. Draw the main components and their important relationships. Reconcile coverage against workspace manifests and tracked top-level areas. Include a compact inventory with ownership and first source paths. Give test, build, deployment, generated, and vendored areas a disposition when they exist. Add one representative end-to-end flow. For a large project, group by responsibility and keep the overview legible. Open a subsystem guide to go deeper.
- **Focus.** Start from the named feature, module, symbol, behavior, or question. Establish where it sits in the project in one line. Trace one concrete path through real entry points, calls, state or data, and outcomes. Include a meaningful edge case when it helps answer the question. Use an Archify sequence diagram for event ordering, architecture for boundaries, or data flow for how data moves. Avoid a full repo scan for a narrow question when the graph and targeted reads are enough.

## Ground the guide

1. **Find the pieces.** Start both overview and focused guides with Understand Anything's source graph. Use `$understand` to generate or refresh it when needed. For a focused guide, use the graph to narrow the search to relevant symbols, callers, configuration, and tests. Expose source-linked tours via `$understand-dashboard` where useful. Check graph claims and fill coverage gaps by reading the current source. If the user approves fallback for Understand Anything, use manifests, entry points, and targeted source searches for discovery.
2. **Trace the relationships.** Verify important arrows from definitions, call sites, wiring, tests, or an available runtime trace. Label the interaction on each arrow. Cite repo-relative paths and line numbers that open short embedded excerpts offline. Link dependency citations to the exact release or commit resolved by the project. Distinguish source evidence, observed execution, and inference. Preserve unresolved questions, especially dynamic dispatch and environment-specific behavior. Match component names across the guide, Archify, and the graph where practical.
3. **Draw and teach.** Group components into named boundaries when that helps explain the system, for example a Rust host, guest VM, and Pi. Show which relationships cross the boundaries. Give Archify the verified components, boundaries, and edges. Render its native interactive HTML and embed it in the guide. Ask for source evidence where Archify supports it, and keep the clickable citations in the guide. If the user approves fallback for Archify, rely on the bundled interactive map. Show a short, ordered walkthrough and end with a realistic change or prediction question when the guide is for learning.

## Produce the guide

Use the bundled renderer for every guide. It fixes the layout, palette, typography, artwork and interactions across projects. Add technical visuals alongside the illustration. Use a bundled illustration by default, or supply an original, relevant illustration with the same art direction when image generation is available and the subject benefits from it. Keep art illustrative and code claims grounded in the repo.

Keep the result as one portable HTML file. Open or render it when a browser is available, check the desktop and narrow views, and try the node selection, source links, walkthrough controls, and embedded Archify diagram. Return the HTML and a short orientation. State which tools ran on the guide and what each contributed. Say whether the graph was generated, refreshed, or reused, and identify any approved fallback or missing evidence. Distinguish a successful preflight from work performed on the guide.
