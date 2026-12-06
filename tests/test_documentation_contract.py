"""Keep the user-facing command inventory synchronized with the real parsers.

Parser capture stops before command dispatch. These checks do not execute
mutations, claim runtime support, or replace installed-wheel tutorial tests.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import re
import shlex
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


def _inventory_difference(rows, expected):
    documented = set(rows)
    return sorted(expected - documented), sorted(documented - expected)


def _parser_at(root_parser, command_path):
    parser = root_parser
    for command in command_path:
        parser = _children(parser)[command]
    return parser


def _example_parser(root_parser, command_path):
    first, *remaining = command_path
    if first == "verify":
        return _parser_at(_capture(verify_cli.main), remaining)
    if first == "graph":
        return _parser_at(_capture(graph_cli.main), remaining)
    if first == "self-audit":
        return _parser_at(_capture(self_audit.main), remaining)
    if first == "release":
        return _parser_at(_capture(release_local.main), remaining)
    return _parser_at(root_parser, command_path)


def _documented_example_line(text, documented_line):
    expected_command, separator, expected_shell_tail = documented_line.partition(" | ")
    for line in text.splitlines():
        candidate = line.strip()
        if candidate.startswith("`") and candidate.endswith("`"):
            candidate = candidate[1:-1]
        command, has_shell_tail, shell_tail = candidate.partition(" | ")
        if separator:
            if not has_shell_tail or shell_tail != expected_shell_tail:
                continue
        elif has_shell_tail:
            continue
        if command == expected_command or command.startswith(expected_command + " "):
            return command
    raise AssertionError(f"registered command is not a complete documentation line: {documented_line}")


def _parse_documented_example(root_parser, text, documented_line, command_path, substitutions):
    command_line = _documented_example_line(text, documented_line)
    tokens = shlex.split(command_line)
    command_prefix = ["repopact", *command_path]
    if tokens[:len(command_prefix)] != command_prefix:
        raise AssertionError(f"registered command path does not match line: {command_line}")
    arguments = [substitutions.get(token, token) for token in tokens[len(command_prefix):]]
    return _example_parser(root_parser, command_path), arguments


def _stale_release_status_claims(text):
    return [
        phrase for phrase in ("unpublished qualification candidate",)
        if phrase in text.lower()
    ]


PRIMARY_EXAMPLES = (
    ("docs/adopt-repopact.md", "repopact init --target ./my-project",
     ("init",), {}),
    ("docs/guides/adopt-existing-repository.md",
     "repopact adopt --target ./existing-project --dry-run",
     ("adopt",), {}),
    ("docs/work-item-walkthrough.md",
     'repopact work propose "Add bounded retry policy" --confirm-preflight',
     ("work", "propose"), {}),
    ("docs/guides/daily-workflow.md",
     'repopact work plan "Add input validation" --confirm-preflight',
     ("work", "plan"), {}),
    ("docs/guides/daily-workflow.md",
     'repopact work propose "Add input validation" --confirm-preflight',
     ("work", "propose"), {}),
    ("docs/demo.md", "repopact verify --evidence-work-item NNN",
     ("verify",), {"NNN": "001"}),
    ("docs/guides/daily-workflow.md", "repopact verify --evidence-work-item NNN",
     ("verify",), {"NNN": "001"}),
    ("docs/guides/mutation-recovery.md",
     "repopact work mutation-recover --request-key <printed-key>",
     ("work", "mutation-recover"), {"<printed-key>": "sample-request-key"}),
    ("docs/repository-orientation-graph.md",
     "repopact graph orient --root . --work-item 063",
     ("graph", "orient"), {}),
    ("docs/guides/documentation-freshness.md",
     "repopact documentation snapshot <mapping-id>",
     ("documentation", "snapshot"), {"<mapping-id>": "sample-mapping"}),
    ("docs/guides/pre-completion-assurance.md",
     "repopact self-audit capture --root $root --base $base | Set-Content -LiteralPath $report -Encoding utf8",
     ("self-audit", "capture"), {"$root": ".", "$base": "HEAD"}),
    ("docs/guides/local-ci-cd.md", "repopact release inspect --dist ./release-out",
     ("release", "inspect"), {}),
)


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
        missing, unexpected = _inventory_difference(rows, expected)
        self.assertEqual(([], []), (missing, unexpected))

    def test_primary_executable_examples_parse_without_dispatch(self):
        root_parser = _capture(cli.main)
        for relative_path, documented, command_path, substitutions in PRIMARY_EXAMPLES:
            with self.subTest(document=relative_path, example=documented):
                text = (ROOT / relative_path).read_text(encoding="utf-8")
                parser, arguments = _parse_documented_example(
                    root_parser, text, documented, command_path, substitutions,
                )
                parser.parse_args(arguments)

    def test_negative_invalid_option_appended_to_documented_example_is_rejected(self):
        root_parser = _capture(cli.main)
        relative_path, documented, command_path, substitutions = PRIMARY_EXAMPLES[2]
        text = (ROOT / relative_path).read_text(encoding="utf-8")
        expected_command, separator, shell_tail = documented.partition(" | ")
        mutated_line = expected_command + " --confirm-prefligt"
        if separator:
            mutated_line += " | " + shell_tail
        mutated = text.replace(documented, mutated_line, 1)
        self.assertNotEqual(text, mutated, "registered command line was not found for mutation")
        parser, arguments = _parse_documented_example(
            root_parser, mutated, documented, command_path, substitutions,
        )
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            parser.parse_args(arguments)
        self.assertEqual(caught.exception.code, 2)

    def test_negative_missing_documented_command_is_rejected(self):
        root_parser = _capture(cli.main)
        top = _children(root_parser)
        expected = set(top)
        for group in ("work", "admission", "guard", "approval", "assurance", "documentation"):
            expected.update(f"{group} {name}" for name in _children(top[group]))
        for group, module in (("graph", graph_cli), ("release", release_local), ("self-audit", self_audit)):
            expected.update(f"{group} {name}" for name in _children(_capture(module.main)))
        expected.add("verify status")
        inventory = (ROOT / "docs/cli-reference.md").read_text(encoding="utf-8")
        mutated = re.sub(r"(?m)^\| `init` \|[^\n]*\n", "", inventory, count=1)
        missing, _ = _inventory_difference(_documented_commands(mutated), expected)
        self.assertIn("init", missing)

    def test_negative_invalid_documented_argument_is_rejected_by_parser(self):
        root_parser = _capture(cli.main)
        proposal = _parser_at(root_parser, ("work", "propose"))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            proposal.parse_args(["Add bounded retry policy", "--confirm-prefligt"])
        self.assertEqual(caught.exception.code, 2)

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

    def test_rollback_and_recovery_guidance_preserves_version_boundary(self):
        packaging = (ROOT / "docs/guides/packaging-and-engine.md").read_text(encoding="utf-8")
        migration = (ROOT / "docs/migrations/3.1.3-to-4.0.0.md").read_text(encoding="utf-8")
        recovery = (ROOT / "docs/guides/mutation-recovery.md").read_text(encoding="utf-8")
        self.assertRegex(packaging, r"reinstalling 3\.1\.3 alone is not a safe\s+repository rollback")
        self.assertIn("complete verified pre-upgrade backup", migration)
        self.assertIn("/work/.repopact-transactions/", recovery)
        self.assertNotIn("Rollback is package-level", packaging)
        self.assertIn("a `terminal` receipt remains", packaging)
        self.assertIn("`unknown` is not proof the request never ran", packaging)
        self.assertNotIn("only when status reports a recoverable pending transaction", packaging)

    def test_existing_repository_entry_point_and_walkthrough_default_are_explicit(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/guides/adopt-existing-repository.md", readme)
        walkthrough = (ROOT / "docs/work-item-walkthrough.md").read_text(encoding="utf-8")
        self.assertIn("repopact verify --evidence-work-item NNN", walkthrough)
        self.assertNotIn("repopact verify quick --evidence-work-item NNN", walkthrough)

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
        self.assertEqual([], _stale_release_status_claims(release))

    def test_negative_stale_release_status_claim_is_rejected(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        release = (ROOT / "docs/releases" / f"{version}.md").read_text(encoding="utf-8")
        mutated = release + "\nThis remains an unpublished qualification candidate.\n"
        self.assertEqual(
            ["unpublished qualification candidate"],
            _stale_release_status_claims(mutated),
        )


if __name__ == "__main__":
    unittest.main()
