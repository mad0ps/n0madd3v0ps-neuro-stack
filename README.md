# n0madd3v0ps neuro-stack

Skills, plugins and guides for AI coding agents: Claude Code first, OpenCode next.
One set of skills, a thin wrapper per agent, installed with each agent's own plugin command.

## What's inside

| # | Path | What it is |
|---|---|---|
| 1 | [`guides/claude-code-long-sessions.md`](guides/claude-code-long-sessions.md) | Checklist for running long autonomous Claude Code sessions safely: instructions, auto mode, deny rules, sandbox, cloud, tests, hooks, CI, review, orchestration. Based on [Rethinking Claude Code best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/) (Dec 2026), every item links to the original. [Русская версия](guides/claude-code-long-sessions.ru.md) |
| 2 | [`plugins/pdf-kit`](plugins/pdf-kit) | Plugin. Markdown to styled PDF: dark full-bleed theme for screens, light A4 theme for print, plus pixel checks for broken pages |

**Quick start (guide):** open Claude Code at the root of your repo and paste the [installer prompt](guides/claude-code-long-sessions.md#installer-prompt) from the guide. It audits what you already have and walks you through the gaps, one change at a time.

## Install the plugins

Claude Code:

```sh
claude plugin marketplace add mad0ps/n0madd3v0ps-neuro-stack
claude plugin install pdf-kit@neuro-stack
```

OpenCode: coming next.

## How the stack is organized

> Status: Claude Code plugins are live; the OpenCode wrappers are next.

The same skill files work in several agents: OpenCode reads the `SKILL.md` format, including from `.claude/skills` ([OpenCode docs: Skills](https://opencode.ai/docs/skills/)). What differs is the packaging, so each plugin keeps its skills in one place and adds a small wrapper per agent:

```
n0madd3v0ps-neuro-stack/
├── README.md
├── LICENSE
├── .claude-plugin/
│   └── marketplace.json            Claude Code catalog listing plugins/*
├── guides/                         docs for humans
└── plugins/
    └── <topic>/                    one plugin = one topic
        ├── skills/<skill>/SKILL.md     shared by every agent
        ├── .claude-plugin/plugin.json  Claude Code wrapper
        ├── package.json + index.js     OpenCode wrapper (registers skills/)
        ├── commands/                   optional
        └── hooks/                      Claude Code only
```

Planned OpenCode install, once the wrappers ship:

```sh
opencode plugin add 'github:mad0ps/n0madd3v0ps-neuro-stack#main::path:plugins/<plugin>'
```

## Principles

1. **Skills describe actions, not tool names** ("read the file", "run the command"), so one `SKILL.md` works in every agent.
2. **Install only through the agent's own plugin command.** Nothing here edits your `~/.claude` or `~/.config/opencode` behind your back.
3. **Scripts inside skills are called through their interpreter** (`bash scripts/x.sh`, `python3 x.py`), because some plugin installers drop the executable bit.
4. **Every plugin is validated before release** with `claude plugin validate`.

## License

[MIT](LICENSE) for the code and original text in this repo. The guides summarize third-party articles and link to them; quoted snippets and prompts belong to their authors.
