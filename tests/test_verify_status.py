from __future__ import annotations

import json
import shutil
import unittest
from pathlib import Path

from repopact import release_local, verify_status
from repopact.dev_fixtures import open_fixture_repo


def _archive_fixture_capture_pairs(root: Path) -> list[str]:
    """Move only validated capture pairs out of this disposable fixture's live area."""
    progress = root / "evidence" / "runs" / ".in-progress"
    if not progress.exists():
        return []
    if not progress.is_dir() or progress.is_symlink():
        raise AssertionError("fixture .in-progress path is not a plain directory")

    state_paths = sorted(progress.glob("*.state.json"))
    pairs: list[tuple[Path, Path]] = []
    capture_ids: list[str] = []
    for state_path in state_paths:
        capture_id = state_path.name[: -len(".state.json")]
        log_path = progress / f"{capture_id}.steps.jsonl.partial"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        if (
            not capture_id
            or state.get("format") != "repopact-local-verification-capture-v1"
            or state.get("id") != capture_id
            or state.get("status") != "partial"
            or not isinstance(state.get("phase"), str)
            or state.get("capture_log")
            != f"evidence/runs/.in-progress/{capture_id}.steps.jsonl.partial"
            or not log_path.is_file()
            or log_path.is_symlink()
        ):
            raise AssertionError(f"fixture contains an unrecognized capture record: {state_path.name}")
        pairs.append((state_path, log_path))
        capture_ids.append(capture_id)

    expected_paths = {path for pair in pairs for path in pair}
    if set(progress.iterdir()) != expected_paths:
        raise AssertionError("fixture contains unpaired files under .in-progress")
    if not pairs:
        progress.rmdir()
        return []

    archive = root / "evidence" / "runs" / "history" / "fixture-in-progress"
    archive.mkdir(parents=True, exist_ok=False)
    for state_path, log_path in pairs:
        shutil.move(str(state_path), str(archive / state_path.name))
        shutil.move(str(log_path), str(archive / log_path.name))
    progress.rmdir()
    return capture_ids


class VerifyStatusTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = open_fixture_repo(self, prefix="repopact-verify-status-", init_git=True)
        # Source fixtures preserve tracked and non-ignored files by design. Keep
        # the status tests' live area isolated by validating and retaining copied
        # capture pairs as fixture history, rather than treating historical or
        # abandoned source captures as the one marker created by a test below.
        self.fixture_archived_capture_ids = _archive_fixture_capture_pairs(self.root)

    def test_local_verification_section_reflects_contract(self) -> None:
        status = verify_status.build_status(self.root)
        self.assertTrue(status["local_verification"]["contract_present"])
        self.assertEqual(status["local_verification"]["default_profile"], "quick")

    def test_unfinished_capture_overrides_effective_status_to_incomplete(self) -> None:
        baseline = verify_status.build_status(self.root)["local_verification"]
        self.assertEqual([], baseline["incomplete_captures"])

        historical_id = "20261129-fixture-history"
        history_state = (
            self.root
            / "evidence"
            / "runs"
            / "history"
            / f"{historical_id}.state.json"
        )
        history_state.parent.mkdir(parents=True, exist_ok=True)
        history_state.write_text(
            json.dumps(
                {
                    "format": "repopact-local-verification-capture-v1",
                    "id": historical_id,
                    "work_item": "081",
                    "profile": "ci",
                    "status": "partial",
                    "phase": "running",
                    "diagnostic": "archived failure; not a live run",
                    "capture_log": f"evidence/runs/.in-progress/{historical_id}.steps.jsonl.partial",
                }
            ),
            encoding="utf-8",
        )
        archived = verify_status.build_status(self.root)["local_verification"]
        self.assertEqual([], archived["incomplete_captures"])

        progress = self.root / "evidence" / "runs" / ".in-progress"
        progress.mkdir(parents=True, exist_ok=False)
        (progress / "20261124-test.state.json").write_text(
            json.dumps(
                {
                    "id": "20261124-test",
                    "work_item": "081",
                    "profile": "ci",
                    "status": "partial",
                    "phase": "running",
                    "diagnostic": "run was interrupted",
                    "capture_log": "evidence/runs/.in-progress/20261124-test.steps.jsonl.partial",
                }
            ),
            encoding="utf-8",
        )
        status = verify_status.build_status(self.root)
        local = status["local_verification"]
        self.assertEqual("incomplete", local["effective_status"])
        self.assertEqual(1, len(local["incomplete_captures"]))
        self.assertEqual("running", local["incomplete_captures"][0]["phase"])

    def test_no_remote_call_is_ever_made_and_hosted_state_is_unknown(self) -> None:
        status = verify_status.build_status(self.root)
        for section in ("hosted_ci", "hosted_cd"):
            state = status[section]["actual_remote_state"]
            self.assertIn("unknown", state)
            self.assertNotIn("enabled", state)
            self.assertNotIn("enforced", state)

    def test_admission_state_never_claims_effectiveness_or_enforcement_without_evidence(self) -> None:
        status = verify_status.build_status(self.root)
        admission = status["admission_enforcement"]
        self.assertEqual(admission["effectiveness"], "not-proven")
        self.assertEqual(admission["enforcement_closure"], "not-proven")

    def test_admission_policy_present_still_does_not_claim_enforcement(self) -> None:
        governance = self.root / "governance"
        governance.mkdir(parents=True, exist_ok=True)
        (governance / "admission-policy.json").write_text(
            json.dumps({"enabled": True}), encoding="utf-8"
        )
        status = verify_status.build_status(self.root)
        admission = status["admission_enforcement"]
        self.assertEqual(admission["coverage"], "configured")
        self.assertTrue(admission["effectiveness"].startswith("not-proven"))
        self.assertTrue(admission["enforcement_closure"].startswith("not-proven"))

    def test_release_section_without_evidence_reports_not_evidenced(self) -> None:
        status = verify_status.build_status(self.root)
        release = status["release"]
        self.assertIn("not evidenced", release["host_preparation"])
        self.assertFalse(release["aggregate_ready"])
        self.assertEqual(sorted(release["required_platforms"]), ["linux", "macos", "windows"])
        self.assertEqual(sorted(release["missing_platforms"]), ["linux", "macos", "windows"])

    def test_release_section_folds_in_supplied_readiness_evidence(self) -> None:
        outdir = self.root / "readiness-linux"
        outdir.mkdir()
        payload = {
            "format": release_local.READINESS_FORMAT,
            "platform": "linux",
            "candidate": {"commit": "abc123", "version": "1.0.0", "dirty": False},
            "required_platforms": ["linux", "macos", "windows"],
            "missing_platforms": ["macos", "windows"],
            "host_preparation": "passed",
            "artifacts": [],
        }
        (outdir / release_local.READINESS_NAME).write_text(json.dumps(payload), encoding="utf-8")
        status = verify_status.build_status(self.root, release_evidence=[outdir / release_local.READINESS_NAME])
        release = status["release"]
        self.assertEqual(release["platforms_with_evidence"], ["linux"])
        self.assertEqual(release["missing_platforms"], ["macos", "windows"])
        self.assertFalse(release["aggregate_ready"])

    def test_render_json_and_human_do_not_crash_and_stay_consistent(self) -> None:
        status = verify_status.build_status(self.root)
        rendered_json = verify_status.render_json(status)
        rendered_human = verify_status.render_human(status)
        self.assertEqual(json.loads(rendered_json), status)
        self.assertIn("no remote API calls", rendered_human)

    def test_cli_status_subcommand_never_invokes_a_profile_named_status(self) -> None:
        from repopact import verify_cli

        exit_code = verify_cli.main(["status", "--root", str(self.root), "--json"])
        self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
