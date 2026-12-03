from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from repopact import release_local, verification


def _multi_platform_release_root(*, other_platforms: tuple[str, ...] = ("linux", "macos")) -> Path:
    """A synthetic repository whose 'release' profile is coverage:complete
    with a required_platforms set this single test host can never fully
    satisfy by itself -- the exact shape of the deadlock this module fixes.
    """
    temp = tempfile.TemporaryDirectory()
    current = verification.current_platform()
    root = Path(temp.name).resolve()
    (root / "governance").mkdir(parents=True)
    config = {
        "$schema": "../schemas/verification-profile.schema.json",
        "version": 1,
        "default_profile": "release",
        "execution_policy": {
            "local_primary": True,
            "hosted_ci_default": False,
            "hosted_cd_default": False,
        },
        "profiles": {
            "release": {
                "description": "synthetic multi-platform release profile",
                "coverage": "complete",
                "required_platforms": sorted({current, *other_platforms}),
                "steps": [
                    {
                        "id": "probe",
                        "argv": ["{python}", "-c", "print('ok')"],
                        "required": True,
                    }
                ],
            }
        },
    }
    (root / "governance" / "verification.json").write_text(
        json.dumps(config, indent=2) + "\n", encoding="utf-8"
    )
    return root, temp


class ReleaseCoverageDeadlockTests(unittest.TestCase):
    """WI046 architecture defect C: reproduce, then prove fixed."""

    def test_multi_platform_complete_profile_is_incomplete_on_one_host(self):
        root, temp = _multi_platform_release_root()
        self.addCleanup(temp.cleanup)
        report = verification.run_profile(root, "release")
        self.assertEqual("incomplete", report.status)
        self.assertTrue(report.coverage.missing_platforms)
        self.assertTrue(report.coverage.host_ready)

    def test_host_can_build_when_only_other_platforms_are_missing(self):
        # Before the fix, build_local_release() blocked on `status == "pass"`,
        # so a host could never build its own artifacts merely because other
        # required platforms had not (and, for this process, physically
        # could not) run -- no host could ever contribute the first evidence
        # toward aggregate completeness. This proves the corrected gate:
        # a host with a real, unavailable/failed local check is still
        # blocked, but "incomplete solely due to other required platforms"
        # is not.
        root, temp = _multi_platform_release_root()
        self.addCleanup(temp.cleanup)
        report = verification.run_profile(root, "release")
        self.assertEqual("incomplete", report.status)
        # host_ready is the fixed, narrower gate build_local_release() must
        # use instead of the full aggregate `status == "pass"`.
        self.assertTrue(report.coverage.host_ready)

    def test_host_with_a_real_local_failure_still_blocks_build(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        current = verification.current_platform()
        root = Path(temp.name).resolve()
        (root / "governance").mkdir(parents=True)
        config = {
            "$schema": "../schemas/verification-profile.schema.json",
            "version": 1,
            "default_profile": "release",
            "execution_policy": {
                "local_primary": True,
                "hosted_ci_default": False,
                "hosted_cd_default": False,
            },
            "profiles": {
                "release": {
                    "description": "single-platform profile with a real local failure",
                    "coverage": "complete",
                    "required_platforms": [current],
                    "steps": [
                        {
                            "id": "broken",
                            "argv": ["repopact-executable-that-does-not-exist-046"],
                            "required": True,
                        }
                    ],
                }
            },
        }
        (root / "governance" / "verification.json").write_text(
            json.dumps(config, indent=2) + "\n", encoding="utf-8"
        )
        report = verification.run_profile(root, "release")
        self.assertEqual("incomplete", report.status)
        self.assertFalse(report.coverage.host_ready)


class LocalReleaseTests(unittest.TestCase):
    def test_conformance_evidence_is_routed_outside_the_candidate_checkout(self):
        candidate = {"commit": "a" * 40, "tree": "b" * 40, "dirty": False}
        report = Mock(status="fail", candidate_at_start=candidate)
        report.coverage.host_ready = False
        report.to_dict.return_value = {"status": "fail", "steps": []}
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            root = base / "repo"
            root.mkdir()
            outdir = base / "artifacts" / "dist"
            with (
                patch.object(release_local, "_candidate_identity", return_value=candidate),
                patch.object(release_local, "_git_value", return_value=candidate["commit"]),
                patch.object(release_local, "run_profile", return_value=report) as profile,
                patch.object(release_local, "build_release") as build,
            ):
                with self.assertRaisesRegex(release_local.LocalReleaseError, "verification did not pass"):
                    release_local.build_local_release(root, outdir)
            provenance_path = outdir.parent / "conformance-provenance.json"
            self.assertEqual(
                str(provenance_path),
                profile.call_args.kwargs["step_environment"]["conformance"][
                    "REPOPACT_CONFORMANCE_PROVENANCE_OUT"
                ],
            )
            self.assertFalse(provenance_path.is_relative_to(root))
            build.assert_not_called()

    def test_verified_build_rejects_different_requested_revision_before_profile(self):
        candidate = {"commit": "a" * 40, "tree": "b" * 40, "dirty": False}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with (
                patch.object(release_local, "_candidate_identity", return_value=candidate),
                patch.object(release_local, "_git_value", return_value="c" * 40),
                patch.object(release_local, "run_profile") as profile,
                patch.object(release_local, "build_release") as build,
            ):
                with self.assertRaisesRegex(release_local.LocalReleaseError, "requested revision"):
                    release_local.build_local_release(root, root / "dist", revision="other")
            profile.assert_not_called()
            build.assert_not_called()

    def test_verified_build_rejects_identity_drift_before_artifact_build(self):
        candidate = {"commit": "a" * 40, "tree": "b" * 40, "dirty": False}
        report = Mock(status="incomplete", candidate_at_start=candidate)
        report.coverage.host_ready = True
        report.to_dict.return_value = {"status": "incomplete", "steps": []}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with (
                patch.object(release_local, "_candidate_identity", side_effect=[
                    candidate, {**candidate, "dirty": True},
                ]),
                patch.object(release_local, "_git_value", return_value=candidate["commit"]),
                patch.object(release_local, "run_profile", return_value=report),
                patch.object(release_local, "build_release") as build,
            ):
                with self.assertRaisesRegex(release_local.LocalReleaseError, "changed during"):
                    release_local.build_local_release(root, root / "dist")
            build.assert_not_called()

    def test_failed_profile_persists_step_diagnostics_before_blocking_build(self):
        candidate = {"commit": "a" * 40, "tree": "b" * 40, "dirty": False}
        report = Mock(status="fail", candidate_at_start=candidate)
        report.coverage.host_ready = False
        report.to_dict.return_value = {
            "profile": "release",
            "status": "fail",
            "steps": [
                {
                    "id": "archive-inventory",
                    "status": "failed",
                    "stdout": "wheel entries: 28",
                    "stderr": "sdist inventory mismatch",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            outdir = root / "dist"
            with (
                patch.object(release_local, "_candidate_identity", return_value=candidate),
                patch.object(release_local, "_git_value", return_value=candidate["commit"]),
                patch.object(release_local, "run_profile", return_value=report),
                patch.object(release_local, "build_release") as build,
            ):
                with self.assertRaisesRegex(
                    release_local.LocalReleaseError,
                    "full step output:.*release-verification-report.json",
                ):
                    release_local.build_local_release(root, outdir)

            evidence = outdir / release_local.VERIFICATION_REPORT_NAME
            payload = json.loads(evidence.read_text(encoding="utf-8"))
            self.assertEqual(candidate, payload["candidate_before_profile"])
            self.assertEqual(candidate, payload["candidate_after_profile"])
            self.assertEqual(
                "sdist inventory mismatch",
                payload["verification"]["steps"][0]["stderr"],
            )
            build.assert_not_called()

    def test_profile_diagnostics_refuse_to_overwrite_existing_evidence(self):
        candidate = {"commit": "a" * 40, "tree": "b" * 40, "dirty": False}
        report = Mock(status="fail", candidate_at_start=candidate)
        report.coverage.host_ready = False
        report.to_dict.return_value = {"status": "fail", "steps": []}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            outdir = root / "dist"
            outdir.mkdir()
            evidence = outdir / release_local.VERIFICATION_REPORT_NAME
            evidence.write_text("original evidence\n", encoding="utf-8")
            with (
                patch.object(release_local, "_candidate_identity", return_value=candidate),
                patch.object(release_local, "_git_value", return_value=candidate["commit"]),
                patch.object(release_local, "run_profile", return_value=report),
                patch.object(release_local, "build_release") as build,
            ):
                with self.assertRaisesRegex(release_local.LocalReleaseError, "refusing to overwrite"):
                    release_local.build_local_release(root, outdir)
            self.assertEqual("original evidence\n", evidence.read_text(encoding="utf-8"))
            build.assert_not_called()

    def test_verified_build_pins_resolved_commit_and_rejects_wrong_build_report(self):
        candidate = {"commit": "a" * 40, "tree": "b" * 40, "dirty": False}
        report = Mock(status="incomplete", candidate_at_start=candidate)
        report.coverage.host_ready = True
        report.to_dict.return_value = {"status": "incomplete", "steps": []}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            outdir = root / "dist"
            with (
                patch.object(release_local, "_candidate_identity", return_value=candidate),
                patch.object(release_local, "_git_value", return_value=candidate["commit"]),
                patch.object(release_local, "run_profile", return_value=report),
                patch.object(release_local, "build_release", return_value={"commit": "c" * 40}) as build,
            ):
                with self.assertRaisesRegex(release_local.LocalReleaseError, "verified candidate"):
                    release_local.build_local_release(root, outdir)
            build.assert_called_once_with(root, outdir, revision=candidate["commit"])

    def test_successful_build_writes_profile_report_after_empty_output_is_consumed(self):
        candidate = {"commit": "a" * 40, "tree": "b" * 40, "dirty": False}
        coverage = verification.CoverageSummary(
            mode="complete",
            satisfied=False,
            host_ready=True,
            all_declared_executed=True,
            required_total=1,
            required_executed=1,
            required_passed=1,
            required_failed=0,
            required_errors=0,
            required_unavailable=0,
            required_not_applicable=0,
            declared_platforms=("linux", "macos", "windows"),
            required_platforms=("linux", "macos", "windows"),
            missing_platforms=("linux", "macos"),
            capabilities={},
        )
        report = verification.VerificationReport(
            profile="release",
            status="incomplete",
            executor="local",
            platform="windows",
            root="synthetic-root",
            duration_seconds=0.1,
            coverage=coverage,
            steps=[],
            candidate_at_start=candidate,
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            outdir = root / "dist"

            def build(_root, destination, *, revision):
                self.assertEqual(candidate["commit"], revision)
                self.assertFalse(destination.exists() and any(destination.iterdir()))
                destination.mkdir(parents=True)
                wheel = destination / "repopact-4.0.0-py3-none-win_amd64.whl"
                sdist = destination / "repopact-4.0.0.tar.gz"
                wheel.write_bytes(b"wheel")
                sdist.write_bytes(b"sdist")
                return {
                    "commit": candidate["commit"],
                    "version": "4.0.0",
                    "artifact_version": "4.0.0",
                    "reproducible": True,
                    "wheel": {"path": wheel.name, "sha256": hashlib.sha256(wheel.read_bytes()).hexdigest()},
                    "sdist": {"path": sdist.name, "sha256": hashlib.sha256(sdist.read_bytes()).hexdigest()},
                }

            with (
                patch.object(release_local, "_candidate_identity", return_value=candidate),
                patch.object(release_local, "_git_value", return_value=candidate["commit"]),
                patch.object(release_local, "run_profile", return_value=report),
                patch.object(release_local, "build_release", side_effect=build),
            ):
                result = release_local.build_local_release(root, outdir)

            evidence = outdir / release_local.VERIFICATION_REPORT_NAME
            self.assertEqual(str(evidence), result["verification_report"])
            self.assertEqual("release", json.loads(evidence.read_text(encoding="utf-8"))["verification"]["profile"])
            self.assertTrue((outdir / release_local.MANIFEST_NAME).is_file())

    def make_dist(self) -> Path:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        wheel = root / "repopact-test.whl"
        sdist = root / "repopact-test.tar.gz"
        wheel.write_bytes(b"wheel")
        sdist.write_bytes(b"sdist")
        manifest = {
            "format": "repopact-local-release-manifest-v1",
            "commit": "deadbeef",
            "version": "1.2.3",
            "artifact_version": "1.2.3",
            "reproducible": True,
            "artifacts": [
                {"kind": "wheel", "path": wheel.name, "sha256": hashlib.sha256(wheel.read_bytes()).hexdigest()},
                {"kind": "sdist", "path": sdist.name, "sha256": hashlib.sha256(sdist.read_bytes()).hexdigest()},
            ],
            "publication": {"performed": False},
        }
        (root / release_local.MANIFEST_NAME).write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return root

    def test_manifest_hashes_are_verified(self):
        dist = self.make_dist()
        manifest = release_local.verify_manifest(dist)
        self.assertEqual("1.2.3", manifest["version"])

    def test_manifest_rejects_tampered_artifact(self):
        dist = self.make_dist()
        (dist / "repopact-test.whl").write_bytes(b"tampered")
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.verify_manifest(dist)

    def test_manifest_rejects_path_escape(self):
        dist = self.make_dist()
        path = dist / release_local.MANIFEST_NAME
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["artifacts"][0]["path"] = "../escape.whl"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.verify_manifest(dist)

    def test_manifest_missing_fails_closed(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        dist = Path(temp.name).resolve()
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.verify_manifest(dist)

    def test_manifest_missing_artifact_file_fails_closed(self):
        dist = self.make_dist()
        (dist / "repopact-test.whl").unlink()
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.verify_manifest(dist)

    def test_manifest_rejects_duplicate_artifact_record(self):
        dist = self.make_dist()
        path = dist / release_local.MANIFEST_NAME
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["artifacts"].append(dict(manifest["artifacts"][0]))
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.verify_manifest(dist)

    def test_manifest_rejects_unsupported_format(self):
        dist = self.make_dist()
        path = dist / release_local.MANIFEST_NAME
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["format"] = "some-other-format-v2"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.verify_manifest(dist)

    def write_readiness(
        self,
        dirpath: Path,
        *,
        platform: str,
        required_platforms: list[str],
        commit: str = "cafef00d",
        version: str = "1.2.3",
        dirty: bool = False,
        host_preparation: str = "passed",
        artifacts: list[dict] | None = None,
    ) -> Path:
        dirpath.mkdir(parents=True, exist_ok=True)
        payload = {
            "format": release_local.READINESS_FORMAT,
            "platform": platform,
            "candidate": {"commit": commit, "version": version, "dirty": dirty},
            "required_platforms": required_platforms,
            "missing_platforms": sorted(set(required_platforms) - {platform}),
            "host_preparation": host_preparation,
            "artifacts": artifacts if artifacts is not None else [{"kind": "wheel", "path": f"{platform}.whl", "sha256": "a" * 64}],
        }
        path = dirpath / release_local.READINESS_NAME
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return path

    def test_aggregate_readiness_complete_synthetic_matrix_is_ready(self):
        # No Mac is available on this machine; the macOS record here is
        # explicitly synthetic evidence used only to prove the aggregation
        # logic, never a claim that macOS execution actually happened.
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        required = ["linux", "macos", "windows"]
        paths = [
            self.write_readiness(root / "win", platform="windows", required_platforms=required),
            self.write_readiness(root / "lin", platform="linux", required_platforms=required),
            self.write_readiness(root / "mac", platform="macos", required_platforms=required),
        ]
        result = release_local.aggregate_release_readiness(paths)
        self.assertTrue(result["aggregate_ready"])
        self.assertEqual([], result["missing_platforms"])
        self.assertEqual([], result["failed_platforms"])

    def test_aggregate_readiness_missing_platform_is_not_ready(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        required = ["linux", "macos", "windows"]
        paths = [
            self.write_readiness(root / "win", platform="windows", required_platforms=required),
            self.write_readiness(root / "lin", platform="linux", required_platforms=required),
        ]
        result = release_local.aggregate_release_readiness(paths)
        self.assertFalse(result["aggregate_ready"])
        self.assertEqual(["macos"], result["missing_platforms"])

    def test_aggregate_readiness_failed_platform_is_not_ready(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        required = ["linux", "windows"]
        paths = [
            self.write_readiness(root / "win", platform="windows", required_platforms=required),
            self.write_readiness(root / "lin", platform="linux", required_platforms=required, host_preparation="failed"),
        ]
        result = release_local.aggregate_release_readiness(paths)
        self.assertFalse(result["aggregate_ready"])
        self.assertEqual(["linux"], result["failed_platforms"])

    def test_aggregate_readiness_rejects_wrong_candidate(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        required = ["linux", "windows"]
        paths = [
            self.write_readiness(root / "win", platform="windows", required_platforms=required, commit="aaaa"),
            self.write_readiness(root / "lin", platform="linux", required_platforms=required, commit="bbbb"),
        ]
        result = release_local.aggregate_release_readiness(paths)
        self.assertFalse(result["aggregate_ready"])
        self.assertIn("linux", result["wrong_candidate_platforms"])
        self.assertIn("linux", result["missing_platforms"])

    def test_aggregate_readiness_rejects_duplicate_platform(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        required = ["linux", "windows"]
        paths = [
            self.write_readiness(root / "win1", platform="windows", required_platforms=required),
            self.write_readiness(root / "win2", platform="windows", required_platforms=required),
        ]
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.aggregate_release_readiness(paths)

    def test_aggregate_readiness_rejects_dirty_candidate(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        required = ["windows"]
        paths = [
            self.write_readiness(root / "win", platform="windows", required_platforms=required, dirty=True),
        ]
        result = release_local.aggregate_release_readiness(paths)
        self.assertFalse(result["aggregate_ready"])

    def test_aggregate_readiness_requires_at_least_one_record(self):
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.aggregate_release_readiness([])

    def test_publish_requires_explicit_confirmation(self):
        dist = self.make_dist()
        with self.assertRaises(release_local.LocalReleaseError):
            release_local.publish_local_release(dist, confirm=False, dry_run=True)

    def test_publish_dry_run_never_contacts_provider(self):
        dist = self.make_dist()
        result = release_local.publish_local_release(dist, confirm=True, dry_run=True)
        self.assertEqual("dry-run", result["status"])
        self.assertIn("twine", result["command"])
        self.assertIn("external operator environment/keyring", result["credential_source"])


if __name__ == "__main__":
    unittest.main()
