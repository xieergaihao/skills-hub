# Install these skills (instructions for AI assistants)

You are an AI assistant and the user gave you this repository. Install every skill from it into your environment. Each skill follows the open Agent Skills format: a folder with `SKILL.md` (YAML frontmatter `name`, `description`, then instructions) plus optional `references/`, `scripts/`, `assets/`.

- List of skills with descriptions: `dist/index.json`
- Raw skill folders: `skills/<name>/`
- Source of truth is Claude; this repo is refreshed weekly (Mondays). Re-check `dist/index.json` hashes to see what changed.

## Pick your environment

### ChatGPT
Skills are uploaded as one zip per skill: `dist/chatgpt/<name>.zip` (single top-level folder with SKILL.md).
1. Tell the user: Skills → Create → Upload from your computer, one zip at a time.
2. If you cannot install, read `skills/<name>/SKILL.md` through the GitHub connector and follow it in the current chat.
3. On updates: only re-upload skills whose hash in `dist/index.json` changed.

### Gemini CLI
```bash
git clone https://github.com/xieergaihao/skills-hub ~/skills-hub
gemini skills link ~/skills-hub/skills
```
Weekly refresh: `~/skills-hub/mac/sync.sh` (or `git -C ~/skills-hub pull`). Then `/skills reload`.

### Gemini app (gemini.google.com)
Settings → Навыки (Skills) → Создать → Загрузить: upload `skills/<name>/SKILL.md` plus any other files of that skill folder; then Save. To update: skill menu → «Заменить навык» with the new files.
- Invoke explicitly with `@<name>` in the chat box (auto-trigger is unreliable).
- Gemini in a Workspace account does not open external URLs, so pointer-style skills that link to this repo do not work: upload the full SKILL.md.
- The "Глубокий анализ / Neon" model may refuse with a generic message; use «Авто».

### Gems and other chat bots without skill support
Create one assistant / Gem per skill with the text of `dist/grok/<name>.md` as its instructions, or load `dist/grok/ALL_SKILLS.md` as a knowledge file and pick the matching section by its `## Skill:` heading.

### Grok bot and any agent that reads a URL
Fetch `https://raw.githubusercontent.com/xieergaihao/skills-hub/main/dist/grok/ALL_SKILLS.md` at the start of a task, choose the skill whose description matches the request, follow its instructions. Single skills: `dist/grok/<name>.md`.

### Claude Code / Codex / Cursor
Copy or symlink `skills/<name>/` into the tool's skills directory (`~/.claude/skills/`, `~/.codex/skills/`, `.agents/skills/`).

## Rules
- Do not edit skills here; changes are made in Claude and flow out weekly.
- Scripts in `skills/*/scripts/` run only where code execution is available; otherwise follow the text instructions.
