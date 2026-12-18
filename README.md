# Personal skills

Keep each Codex skill in its own directory under `skills/`. Commit the whole skill directory so its instructions, scripts, and assets travel together.

| Skill | What it does |
| --- | --- |
| [Repo Atlas](skills/repo-atlas/SKILL.md) | Creates an illustrated, interactive guide to a whole project or a specific part of it. |
| [Juar’s Nicotine+ Imports for LaCie and PodBox](skills/juar-nicotine-lacie-podbox-import/SKILL.md) | Prepares albums and verifies transfers to Juar’s LaCie library and PodBox iPod Classic using his audio, artwork, and cleanup preferences. |

## Install Repo Atlas for local Codex

From the root of this checkout on the machine that runs Codex, link the skill into Codex’s user skills directory.

```bash
mkdir -p "$HOME/.agents/skills"
repo_atlas_link="$HOME/.agents/skills/repo-atlas"
if [ -e "$repo_atlas_link" ] || [ -L "$repo_atlas_link" ]; then
  printf '%s already exists\n' "$repo_atlas_link"
else
  ln -s "$PWD/skills/repo-atlas" "$repo_atlas_link"
fi
```

Open `/skills` in Codex to confirm it appears. From any project, use either prompt.

```text
$repo-atlas Map this project’s architecture.
$repo-atlas Walk me through this subsystem.
```

Repo Atlas uses Python 3 for the HTML renderer. By default, it checks and uses Understand Anything for discovery and Archify for diagrams. It asks before falling back to direct source inspection or the built-in interactive map.

Pull updates into this checkout to update the linked skill. Keep additional skills alongside Repo Atlas under `skills/`.

[Codex skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
