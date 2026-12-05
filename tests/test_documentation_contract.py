"""Keep the user-facing command inventory synchronized with the real parsers.

Parser capture stops before command dispatch. These checks do not execute
mutations, claim runtime support, or replace installed-wheel tutorial tests.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from repopact import cli, graph_cli, release_local, self_audit, verify_cli, verify_status

ROOT = Path(__file__).resolve().parents[1]


class _Captured(Exception):
    def __init__(self, parser):
        super().__init__("parser captured before dispatch")
        self.parser = parser


def _capture(main, argv=()):
    def stop(parser, *args, **kwargs):
        raise _Captured(parser)

    with patch.object(argparse.ArgumentParser, "parse_args", stop):
        try:
            main(list(argv))
        except _Captured as captured:
            return captured.parser
    raise AssertionError("command did not construct an argparse parser")


def _children(parser):
    actions = [
        action for action in parser._actions
        if isinstance(action, argparse._SubParsersAction)
    ]
    if len(actions) != 1:
        raise AssertionError("expected exactly one subparser group")
    return actions[0].choices


def _documented_commands(text):
    return re.findall(r"^\| `([a-z][a-z0-9-]*(?: [a-z][a-z0-9-]*)?)` \|", text, re.M)


class DocumentationContractTests(unittest.TestCase):
    def test_each_documentation_page_declares_its_diataxis_mode(self):
        mode_note = re.compile(
            r"^\*Diataxis mode:[^\n]*\*|^>\s+\*\*Diataxis mode:\*\*.+$",
            re.M,
        )
        missing = []
        for path in sorted((ROOT / "docs").rglob("*.md")):
            opening = "\n".join(path.read_text(encoding="utf-8").splitlines()[:5])
            if not mode_note.search(opening):
                missing.append(path.relative_to(ROOT).as_posix())
        self.assertEqual([], missing, "documentation pages missing a top-of-page Diataxis mode note")

    def test_inventory_matches_real_command_parsers(self):
        top = _children(_capture(cli.main))
        expected = set(top)
        for group in ("work", "admission", "guard", "approval", "assurance", "documentation"):
            expected.update(f"{group} {name}" for name in _children(top[group]))
        for group, module in (("graph", graph_cli), ("release", release_local), ("self-audit", self_audit)):
            expected.update(f"{group} {name}" for name in _children(_capture(module.main)))

        # verify's profile argument is free text; status is a special dispatch,
        # rather than an argparse subparser. Capture it through the actual entry.
        status = _capture(verify_cli.main, ["status"])
        self.assertEqual(status.format_help(), _capture(verify_status.main).format_help())
        expected.add("verify status")
        rows = _documented_commands((ROOT / "docs/cli-reference.md").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), len(set(rows)), "duplicate documented commands")
        self.assertEqual(set(rows), expected)

    def test_proposal_and_adoption_examples_use_required_arguments(self):
        top = _children(_capture(cli.main))
        work = _children(top["work"])
        for command in ("plan", "propose"):
            parsed = work[command].parse_args(["Example", "--confirm-preflight"])
            self.assertTrue(parsed.confirm_preflight)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
                work[command].parse_args(["Example"])
            self.assertEqual(caught.exception.code, 2)
        self.assertTrue(top["adopt"].parse_args(["--target", "example", "--dry-run"]).dry_run)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            top["adopt"].parse_args(["example", "--graph"])
        walkthrough = (ROOT / "docs/work-item-walkthrough.md").read_text(encoding="utf-8")
        self.assertIn('repopact work propose "Add bounded retry policy" --confirm-preflight', walkthrough)
        graph = (ROOT / "docs/repository-orientation-graph.md").read_text(encoding="utf-8")
        self.assertNotIn("repopact adopt <path> --graph", graph)
        self.assertIn("repopact adopt --target <path> --dry-run", graph)
        demo = (ROOT / "docs/demo.md").read_text(encoding="utf-8")
        self.assertIn("repopact verify --evidence-work-item NNN", demo)
        self.assertNotIn("repopact verify quick", demo)

    def test_current_release_guidance_agrees_with_publication(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        release = (ROOT / "docs/releases" / f"{version}.md").read_text(encoding="utf-8")
        reference = (ROOT / "docs/cli-reference.md").read_text(encoding="utf-8")
        index = (ROOT / "docs/README.md").read_text(encoding="utf-8")
        tutorial = (ROOT / "docs/adopt-repopact.md").read_text(encoding="utf-8")
        assurance = (ROOT / "docs/guides/pre-completion-assurance.md").read_text(encoding="utf-8")
        self.assertIn("**Status:** published", release)
        self.assertIn(f"published stable {version}", reference)
        self.assertIn(f"Stable release: [RepoPact Core {version}]", index)
        self.assertIn(f"pip install repopact=={version}", tutorial)
        self.assertIn(f"ships in stable {version}", assurance)
        self.assertNotIn("Experimental development-only command", reference)
        self.assertNotIn("not part of the released 3.1.3 contract", assurance)
        self.assertNotIn("unpublished qualification candidate", release)


if __name__ == "__main__":
    unittest.main()
