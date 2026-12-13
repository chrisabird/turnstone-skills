# Turnstone skills for Clojure and browser JavaScript

Skills for building a server-rendered web app: Clojure on the server, and browser JavaScript with
htmx and Alpine.js. Each skill is a role. They are written for a local model of about 27B
parameters: numbered steps, hard rules first, and an exact report format.

| Skill | Does | Resources |
| --- | --- | --- |
| `clojure-engineer` | Writes and changes code test-first. Checks the brackets after each edit | `scripts/check-forms.sh`, `references/idioms.md` |
| `clojure-reviewer` | Reports bugs, tests that cannot fail and smells, each with a file and a line | `references/checklist.md` |
| `clojure-debugger` | Reproduces a failure, reads the cause chain, pins the bug with a test, fixes it | `scripts/check-forms.sh`, `references/exceptions.md` |
| `javascript-engineer` | Writes and changes browser modules test-first with node:test. Checks the syntax after each edit | `references/stack.md` |
| `javascript-reviewer` | Reports security holes, bugs, tests that cannot fail and smells, each with a file and a line | `references/checklist.md` |
| `javascript-debugger` | Reproduces a console error or a failing test, pins the bug with a test, fixes it | `references/errors.md` |

The JavaScript skills expect native ES modules with no build step, htmx 2, Alpine 3, and tests that
run with `node --test`, with jsdom for pages. They need Node 22 or later on each node.

`check-forms.sh` reports syntax errors only: unbalanced brackets, an odd `let` vector. It uses
`clj-kondo` when it is installed, else the Clojure reader. Install `clj-kondo` on each node.

## Install

In Turnstone, install each skill from its URL, for example
`https://github.com/chrisabird/turnstone-skills/tree/main/skills/clojure-engineer`.

## Check the skills

```bash
python -I tools/validate.py .   # Turnstone's parser in strict mode, and its risk scanner
```

This needs `pip install turnstone` in the Python you run it with.

## Measure adherence on your model

```bash
python eval/build.py > eval/skill-adherence.json
turnstone-eval eval/skill-adherence.json --skill-adherence \
  --base-url http://<your-qwen-host>:8000/v1 --model <model-name> --n-runs 5
```

Each case runs with the skill and without it, and reports the lift. The eval puts only the
SKILL.md body in the prompt, not the scripts or the references. The host that runs the eval needs
`clojure` on `PATH`.

## Limits

- A skill cannot remove a tool. Each reviewer is told to change no file, but it still has
  `edit_file`. To enforce read-only review, create a Turnstone persona whose tool set leaves out
  `edit_file`, `write_file` and `bash`, and load the reviewer skill in it.
- `cases.json` holds one case for each skill. Add a case for each mistake you see the model make.
