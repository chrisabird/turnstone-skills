import sys, pathlib
from turnstone.core.skill_parser import parse_skill_md, MAX_SKILL_DESCRIPTION_LEN
from turnstone.core.skill_scanner import scan_skill
root = pathlib.Path(sys.argv[1])
bad = False
for p in sorted(root.glob("skills/*/SKILL.md")):
    s = parse_skill_md(p.read_text())          # strict: raises on error
    r = scan_skill(s.content, s.allowed_tools)
    res = [f for f in p.parent.rglob("*") if f.is_file() and f.name != "SKILL.md"]
    print(f"{s.name}: desc {len(s.description)}/{MAX_SKILL_DESCRIPTION_LEN}, tags {s.tags}, "
          f"body {len(s.content.splitlines())} lines, risk {r.tier} {list(r.flags)}, "
          f"resources {[str(f.relative_to(p.parent)) for f in res]}")
    if p.parent.name != s.name or r.tier in ("high", "critical") or s.allowed_tools:
        bad = True
sys.exit(1 if bad else 0)
