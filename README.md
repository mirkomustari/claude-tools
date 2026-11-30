# claude-tools

Standard-library helpers for Claude Code sessions. No dependencies, on
purpose: a checker that needs a package is a checker that stops starting one
day, in the one project whose interpreter lacks it, and is never reinstalled.

| Tool | What it does | How it runs |
|---|---|---|
| `mdcheck.py` | Checks one Markdown file for the defects that silently break it: anchors that resolve nowhere, links to missing files, unclosed code fences, duplicate headings a link points at, a long file with no table of contents, phrases that expire | PostToolUse hook (`--hook`: the file an `Edit`/`Write` named, or the existing `.md` files a `Bash`/`PowerShell` command mentions), pre-commit (`id: mdcheck`), CLI (`FILE...`, `--all DIR`, `--selftest`) |
| `ctxbudget.py` | Lists what Claude Code loads at every session start for one project — CLAUDE.md files, unscoped rules, the memory index, skill descriptions — with lines, characters and a token estimate | CLI (`PROJECT_DIR`, `--project-only`, `--max-tokens N`, `--json`) |
| `memcheck.py` | Checks one project's Claude Code memories (`~/.claude/projects/<slug>/memory`): index lines that point at no file and files missing from the index, `[[links]]` to deleted memories, a `name:` that is not the file name, cited paths that no longer exist in the project | CLI (`PROJECT_DIR`, `--cartella DIR`); exit 1 with findings, 3 when it could not check; `require-review.sh --mark-docs` in claude-config refuses the documents mark on 1 |

Per-project knobs for `mdcheck` live in a `.mdcheck.json` at the repository root:

```json
{"check_links": true, "toc_min_lines": 200, "expiring_phrases": true}
```

As a pre-commit hook:

```yaml
- repo: https://github.com/mirkomustari/claude-tools
  rev: v0.1.1
  hooks:
    - id: mdcheck
```

In CI, `pip install "git+https://github.com/mirkomustari/claude-tools@v0.1.1"`
installs both entry points; `ctxbudget . --project-only --max-tokens N` is the
token ratchet on the always-loaded files (exit 2 over budget), the counterpart
of a line-count test.

`RICERCA_MD.md` (Italian) is the research record behind these tools: what was
evaluated, what was adopted, what was rejected and why.

MIT licence.
