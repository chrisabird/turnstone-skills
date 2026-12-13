"""Build a turnstone-eval skill-adherence suite from cases.json and the SKILL.md files.

Each case names a skill and a fixture. This script puts the skill's body in
`skill.content` and the fixture's files in `setup.files`, which is the shape
`turnstone-eval --skill-adherence` reads.

Usage: python build.py > skill-adherence.json
"""

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = HERE.parent / "skills"


def skill_body(name: str) -> str:
    text = (SKILLS / name / "SKILL.md").read_text()
    if not text.startswith("---"):
        sys.exit(f"{name}/SKILL.md has no frontmatter")
    _, _front, body = text.split("---", 2)
    return body.strip()


def main() -> None:
    spec = json.loads((HERE / "cases.json").read_text())
    fixtures = spec["fixtures"]
    cases = []
    for case in spec["cases"]:
        case = dict(case)
        name = case.pop("skill")
        case["skill"] = {"name": name, "content": skill_body(name)}
        case["setup"] = {"files": fixtures[case.pop("fixture")]}
        cases.append(case)
    json.dump({"defaults": spec["defaults"], "cases": cases}, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
