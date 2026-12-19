#!/usr/bin/env python3
"""Offline test suite for pandadoc-template-designer skill and eval checker."""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SKILL_DIR = ROOT / "skills" / "pandadoc-template-designer"
EVAL_DIR = pathlib.Path(__file__).resolve().parent
FIX_DIR = EVAL_DIR / "fixtures"

sys.path.insert(0, str(EVAL_DIR))
from check_template import check_html  # noqa: E402

DIRECTIONS = [
    ("cover-story", "example-editorial.html"),
    ("boardroom-exhibit", "example-boardroom-exhibit.html"),
    ("swiss-timetable", "example-swiss-timetable.html"),
    ("blueprint-sheet", "example-blueprint-sheet.html"),
    ("soft-bento", "example-soft-bento.html"),
    ("open-letter", "example-open-letter.html"),
    ("counsels-brief", "example-counsels-brief.html"),
    ("studio-monograph", "example-studio-monograph.html"),
    ("clinical-chart", "example-clinical-chart.html"),
    ("signal-console", "example-signal-console.html"),
]


def test_skill_structure() -> None:
    skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert skill_md.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    fm = skill_md[4:].split("\n---\n", 1)[0]
    for required in ("name: pandadoc-template-designer", "description:", "compatibility:", "visibility: public"):
        assert required in fm, f"SKILL.md frontmatter missing: {required}"

    for slug, ex_file in DIRECTIONS:
        recipe = SKILL_DIR / "references" / "directions" / f"{slug}.md"
        example = SKILL_DIR / "references" / ex_file
        assert recipe.exists(), f"Missing direction recipe: {recipe}"
        assert example.exists(), f"Missing direction example: {example}"
        assert slug in skill_md, f"SKILL.md does not mention direction slug: {slug}"


def test_all_10_examples() -> None:
    for slug, ex_file in DIRECTIONS:
        path = SKILL_DIR / "references" / ex_file
        html = path.read_text(encoding="utf-8")
        failures, warnings = check_html(html, direction=slug)
        assert not failures, f"{ex_file} ({slug}) failed: {failures}"
        print(f"  OK  {ex_file} ({slug}) [{len(warnings)} warning(s)]")


def test_fixtures() -> None:
    pos_html = (FIX_DIR / "valid-minimal.html").read_text(encoding="utf-8")
    failures, _ = check_html(pos_html)
    assert not failures, f"valid-minimal.html should pass, got: {failures}"
    print("  OK  fixtures/valid-minimal.html (positive)")

    neg_cases = [
        ("bad-th-header.html", {"no_th"}),
        ("bad-h2-br.html", {"no_h2_br"}),
        ("bad-contrast.html", {"wcag_contrast"}),
        ("bad-missing-fields.html", {"acceptance_fields", "date_placeholder"}),
        ("bad-cliche.html", {"banned_cliche", "no_emoji"}),
    ]
    for fname, expected_rules in neg_cases:
        html = (FIX_DIR / fname).read_text(encoding="utf-8")
        failures, _ = check_html(html)
        got_rules = {r for r, _ in failures}
        missing = expected_rules - got_rules
        assert not missing, f"{fname}: expected failures {expected_rules}, got {got_rules}"
        print(f"  OK  fixtures/{fname} caught {sorted(expected_rules)}")

    # Dynamic private-leak negative tests (built at runtime so no private patterns live in repo)
    fake_id = "AbCdEf12" + "GhIjKl34" + "MnOp56"
    fake_uuid = "12345678-" + "1234-5678-9abc-" + "def012345678"
    fake_email = "real.person" + "@" + "customer-corp.io"
    fake_path = "/" + "Users" + "/someone/secret.html"
    for label, snippet, expected in [
        ("doc_id", fake_id, "private_doc_id"),
        ("uuid", fake_uuid, "private_uuid"),
        ("email", fake_email, "private_email"),
        ("home_path", fake_path, "private_home_path"),
    ]:
        mutated = pos_html.replace("Executive Summary", f"Executive Summary {snippet}")
        failures, _ = check_html(mutated)
        got_rules = {r for r, _ in failures}
        assert expected in got_rules, f"Dynamic {label} test did not catch {expected}: {got_rules}"
    print("  OK  dynamic private-leak checks (doc_id, uuid, email, home_path)")


def test_cases_json() -> None:
    data = json.loads((EVAL_DIR / "cases.json").read_text(encoding="utf-8"))
    assert data["skill"] == "pandadoc-template-designer"
    cases = data["cases"]
    assert len(cases) >= 4, "Expected at least 4 eval cases"
    valid_slugs = {slug for slug, _ in DIRECTIONS}
    seen_slugs = set()
    for c in cases:
        for k in ("id", "direction", "prompt", "checks", "visual_rubric"):
            assert k in c and c[k], f"Case missing {k}: {c}"
        assert c["direction"] in valid_slugs, f"Unknown direction in case: {c['direction']}"
        seen_slugs.add(c["direction"])
    assert len(seen_slugs) == len(cases), "Each eval case should test a distinct direction"
    print(f"  OK  cases.json ({len(cases)} distinct direction cases)")


def main() -> int:
    print("Running pandadoc-template-designer offline tests...")
    test_skill_structure()
    test_all_10_examples()
    test_fixtures()
    test_cases_json()
    print("ALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
