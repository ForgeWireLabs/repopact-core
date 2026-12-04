from __future__ import annotations

import io
import json
import tempfile
import unittest
import subprocess
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path
from unittest import mock

from repopact import cli, engine_client, takeover, validate_repo


class EngineClientContractTests(unittest.TestCase):
    def test_dashboard_write_surfaces_pending_transaction_diagnostic(self) -> None:
        diagnostic = {
            "severity": "error",
            "code": "dashboard.write-blocked",
            "message": "ordinary mutation 'request-1' is pending; dashboard write is blocked until explicit recovery",
        }
        response = {
            "ok": True,
            "result": {"success": False, "diagnostics": [diagnostic]},
            "diagnostics": [],
        }
        client = mock.Mock()
        client.call.return_value = response
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(engine_client.EngineSemanticError) as caught:
                engine_client.write_dashboard_canonically(Path(temp), client=client)
        self.assertIn("dashboard.write-blocked", str(caught.exception))
        self.assertIn("ordinary mutation 'request-1' is pending", str(caught.exception))

    def test_dashboard_cli_returns_nonzero_for_pending_transaction(self) -> None:
        diagnostic = {
            "severity": "error",
            "code": "dashboard.write-blocked",
            "message": "ordinary mutation 'request-1' is pending; dashboard write is blocked until explicit recovery",
        }
        response = {
            "ok": True,
            "result": {"success": False, "diagnostics": [diagnostic]},
            "diagnostics": [diagnostic],
        }
        with tempfile.TemporaryDirectory() as temp:
            stdout = io.StringIO()
            stderr = io.StringIO()
            with mock.patch.object(engine_client, "EngineClient") as client_type:
                client_type.return_value.call.return_value = response
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    status = cli.main(["dashboard", "--root", temp])
        self.assertEqual(1, status)
        self.assertNotIn("Generated audits/reports/dashboard.md", stdout.getvalue())
        self.assertIn("dashboard.write-blocked", stderr.getvalue())
        self.assertIn("ordinary mutation 'request-1' is pending", stderr.getvalue())

    def test_inconsistent_canonical_validation_fails_closed(self) -> None:
        diagnostics = [{"severity": "error", "code": "invalid", "message": "bad"}]
        response = {
            "ok": True,
            "result": {
                "valid": True,
                "error_count": 0,
                "warning_count": 0,
                "diagnostics": diagnostics,
            },
            "diagnostics": diagnostics,
        }
        with self.assertRaisesRegex(engine_client.EngineProtocolError, "counts are inconsistent"):
            engine_client._validated_result(response)

    def test_mutation_result_conflicts_fail_closed(self) -> None:
        response = {
            "ok": True,
            "result": {"success": True, "changed_paths": [], "diagnostics": [
                {"severity": "error", "code": "failure", "message": "denied"}
            ]},
            "diagnostics": [{"severity": "error", "code": "failure", "message": "denied"}],
        }
        with self.assertRaisesRegex(engine_client.EngineProtocolError, "success conflicts"):
            engine_client.validated_mutation_result(response)

    def test_mutation_terminal_outcome_must_match_success_and_rollback(self) -> None:
        for outcome, success, rolled_back in [
            ("committed", False, False),
            ("replayed", True, True),
            ("rolled_back", False, False),
            ("recovery_required", True, False),
        ]:
            diagnostics = [] if success else [{
                "severity": "error",
                "blocking": True,
                "code": "mutation.failed",
                "message": "mutation did not commit",
            }]
            response = {
                "ok": True,
                "result": {
                    "success": success,
                    "rolled_back": rolled_back,
                    "transaction_outcome": outcome,
                    "changed_paths": [],
                    "diagnostics": diagnostics,
                },
                "diagnostics": diagnostics,
            }
            with self.subTest(outcome=outcome, success=success, rolled_back=rolled_back):
                with self.assertRaisesRegex(engine_client.EngineProtocolError, "outcome conflicts"):
                    engine_client.validated_mutation_result(response)

    def test_mutation_cleanup_warning_keeps_committed_success(self) -> None:
        response = {
            "ok": True,
            "result": {
                "success": True,
                "rolled_back": False,
                "transaction_outcome": "committed",
                "changed_paths": [],
                "diagnostics": [{
                    "severity": "warning",
                    "blocking": False,
                    "code": "mutation.terminal-cleanup-pending",
                    "message": "receipt is durable; cleanup remains pending",
                    "path": None,
                }],
            },
            "diagnostics": [{
                "severity": "warning",
                "blocking": False,
                "code": "mutation.terminal-cleanup-pending",
                "message": "receipt is durable; cleanup remains pending",
                "path": None,
            }],
        }
        result = engine_client.validated_mutation_result(response)
        self.assertTrue(result["success"])
        self.assertEqual("committed", result["transaction_outcome"])

    def test_replayed_rollback_preserves_the_terminal_rollback_result(self) -> None:
        response = {
            "ok": True,
            "result": {
                "success": False,
                "rolled_back": True,
                "transaction_outcome": "replayed",
                "changed_paths": [],
                "diagnostics": [{
                    "severity": "error",
                    "blocking": True,
                    "code": "mutation.rolled-back",
                    "message": "prior attempt was rolled back",
                }],
            },
            "diagnostics": [{
                "severity": "error",
                "blocking": True,
                "code": "mutation.rolled-back",
                "message": "prior attempt was rolled back",
            }],
        }
        result = engine_client.validated_mutation_result(response)
        self.assertFalse(result["success"])
        self.assertTrue(result["rolled_back"])

    def test_preflight_requires_advertised_canonical_operations(self) -> None:
        client = object.__new__(engine_client.EngineClient)
        client._handshaken = True
        client._operations = frozenset({"validate"})
        with self.assertRaisesRegex(engine_client.EngineProtocolError, "dashboard.write"):
            client.check_compatibility("validate", "dashboard.write")

    def test_bootstrap_does_not_write_without_required_engine(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "new-repo"
            with mock.patch.object(
                engine_client,
                "EngineClient",
            ) as client_type:
                client_type.return_value.check_compatibility.side_effect = engine_client.EngineUnavailableError(
                    "missing required engine"
                )
                from repopact.init_repo import bootstrap
                with self.assertRaises(engine_client.EngineUnavailableError):
                    bootstrap(root)
            self.assertFalse(root.exists())

    def test_direct_new_work_item_uses_typed_engine_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            response = {
                "ok": True,
                "result": {
                    "success": True,
                    "changed_paths": ["work/proposed/001-probe/work-item.json"],
                    "diagnostics": [],
                },
                "diagnostics": [],
            }
            with mock.patch.object(engine_client, "EngineClient") as client_type:
                client_type.return_value.call.return_value = response
                from repopact.new import new_work_item
                created = new_work_item("Probe", date(2026, 9, 25), root=root, status="proposed")
            expected = (root / "work/proposed/001-probe/work-item.json").resolve()
            self.assertEqual(expected, created.resolve())
            client_type.return_value.call.assert_called_once_with(
                "work.propose", root=root,
                params={
                    "title": "Probe",
                    "date": "2026-09-25",
                    "status": "proposed",
                    "preflight_confirmed_before_work_started": True,
                    "idempotency_key": client_type.return_value.call.call_args.kwargs["params"]["idempotency_key"],
                },
            )

    def test_takeover_preserves_source_when_canonical_engine_is_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "todos" / "legacy"
            source.mkdir(parents=True)
            marker = source / "README.md"
            marker.write_text("preserve me", encoding="utf-8")
            with mock.patch.object(
                takeover,
                "validate_repository",
                side_effect=engine_client.EngineUnavailableError("missing engine"),
            ):
                report = takeover.takeover(root, delete=True)
            self.assertFalse(report["validated"])
            self.assertTrue(marker.is_file())
            self.assertFalse((root / "archive").exists())

    def test_direct_validator_entrypoint_has_no_python_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            response = {
                "ok": True,
                "result": {"valid": True, "error_count": 0, "warning_count": 0, "diagnostics": []},
                "diagnostics": [],
            }
            with (
                mock.patch("sys.argv", ["repopact-validate", "--root", temp]),
                mock.patch.object(engine_client, "EngineClient") as client_type,
                mock.patch.object(validate_repo, "validate", side_effect=AssertionError("Python authority")),
            ):
                client_type.return_value.call.return_value = response
                self.assertEqual(0, validate_repo.main())
                client_type.return_value.call.assert_called_once_with(
                    "validate", root=Path(temp).resolve()
                )

    def test_malformed_and_multiple_responses_fail_closed(self) -> None:
        client = object.__new__(engine_client.EngineClient)
        with self.assertRaises(engine_client.EngineProtocolError):
            client._decode_response("not json", "", "request-1")
        with self.assertRaisesRegex(engine_client.EngineProtocolError, "more than one"):
            client._decode_response('{"ok": true} {}', "", "request-1")

    def test_protocol_and_product_mismatch_fail_closed(self) -> None:
        client = object.__new__(engine_client.EngineClient)
        base = {
            "protocol": engine_client.PROTOCOL,
            "protocol_version": engine_client.PROTOCOL_VERSION,
            "request_id": "request-1",
            "engine_version": engine_client.expected_product_version(),
        }
        with self.assertRaisesRegex(engine_client.EngineProtocolError, "protocol major mismatch"):
            client._verify_response({**base, "protocol_version": 99}, "validate", "request-1")
        with self.assertRaisesRegex(engine_client.EngineProtocolError, "product version mismatch"):
            client._verify_response({**base, "engine_version": "0.0.0"}, "validate", "request-1")
        with self.assertRaisesRegex(engine_client.EngineProtocolError, "identity mismatch"):
            client._verify_response(base, "validate", "request-2")

    def test_public_validate_uses_engine_without_legacy_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            response = {
                "ok": True,
                "result": {"valid": True, "error_count": 0, "warning_count": 0, "diagnostics": []},
                "diagnostics": [],
            }
            with (
                mock.patch.object(engine_client, "EngineClient") as client_type,
                mock.patch.object(validate_repo, "validate", side_effect=AssertionError("legacy fallback")),
            ):
                client_type.return_value.call.return_value = response
                self.assertEqual(0, cli.main(["validate", "--root", temp]))
                client_type.return_value.call.assert_called_once_with(
                    "validate", root=Path(temp).resolve()
                )

    def test_missing_engine_does_not_fallback_to_python(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            with (
                mock.patch.object(
                    engine_client,
                    "locate_engine",
                    side_effect=engine_client.EngineUnavailableError("missing test engine"),
                ),
                mock.patch.object(validate_repo, "validate", side_effect=AssertionError("legacy fallback")),
            ):
                self.assertEqual(1, cli.main(["validate", "--root", temp]))

    def test_work_commands_send_typed_intents_to_engine(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            response = {
                "ok": True,
                "result": {
                    "success": True,
                    "changed_paths": ["work/proposed/001-probe/work-item.json"],
                    "diagnostics": [],
                },
                "diagnostics": [],
            }
            with mock.patch.object(engine_client, "EngineClient") as client_type:
                client_type.return_value.call.return_value = response
                self.assertEqual(0, cli.main([
                    "work", "propose", "Probe", "--root", str(root), "--confirm-preflight"
                ]))
                call = client_type.return_value.call.call_args
                operation = call.args[0]
                kwargs = call.kwargs
                self.assertEqual("work.propose", operation)
                self.assertEqual(root.resolve(), kwargs["root"])
                self.assertEqual("Probe", kwargs["params"]["title"])
                self.assertTrue(kwargs["params"]["preflight_confirmed_before_work_started"])
                self.assertTrue(kwargs["params"]["idempotency_key"])

    def test_protocol_and_engine_diagnostics_with_different_shapes_are_normalized(self) -> None:
        response = {
            "ok": True,
            "result": {
                "success": False,
                "changed_paths": [],
                "diagnostics": [{
                    "blocking": True,
                    "code": "mutation.preflight-unconfirmed",
                    "message": "confirmation required",
                    "path": None,
                    "related_records": [],
                }],
            },
            "diagnostics": [{
                "severity": "error",
                "code": "mutation.preflight-unconfirmed",
                "message": "confirmation required",
                "path": None,
            }],
        }
        result = engine_client.validated_mutation_result(response)
        self.assertFalse(result["success"])

    def test_proposal_timeout_reports_unknown_outcome_and_reusable_key(self) -> None:
        client = object.__new__(engine_client.EngineClient)
        client.timeout = 0.01
        client.engine = Path("fake-engine")
        process = mock.Mock()
        process.communicate.side_effect = [
            subprocess.TimeoutExpired("fake-engine", 0.01),
            ("", ""),
        ]
        with mock.patch.object(engine_client.subprocess, "Popen", return_value=process):
            with self.assertRaises(engine_client.OperationOutcomeUnknownError) as caught:
                client._invoke({
                    "operation": "work.propose",
                    "request_id": "request-1",
                    "params": {"idempotency_key": "retry-key"},
                })
        self.assertEqual("retry-key", caught.exception.idempotency_key)
        self.assertIn("proposal-status retry-key", str(caught.exception))

    def test_proposal_protocol_failure_reports_unknown_outcome(self) -> None:
        client = object.__new__(engine_client.EngineClient)
        client.timeout = 1.0
        client.engine = Path("fake-engine")
        process = mock.Mock()
        process.communicate.return_value = ("", "engine exited after request")
        with mock.patch.object(engine_client.subprocess, "Popen", return_value=process):
            with self.assertRaises(engine_client.OperationOutcomeUnknownError) as caught:
                client._invoke({
                    "operation": "work.propose",
                    "request_id": "request-2",
                    "params": {"idempotency_key": "retry-key"},
                })
        self.assertEqual("retry-key", caught.exception.idempotency_key)
        self.assertIn("proposal-status retry-key", str(caught.exception))

    def test_ordinary_mutation_timeout_reports_stable_key_and_status_command(self) -> None:
        client = object.__new__(engine_client.EngineClient)
        client.timeout = 0.01
        client.engine = Path("fake-engine")
        process = mock.Mock()
        process.communicate.side_effect = [
            subprocess.TimeoutExpired("fake-engine", 0.01),
            ("", ""),
        ]
        with mock.patch.object(engine_client.subprocess, "Popen", return_value=process):
            with self.assertRaises(engine_client.OperationOutcomeUnknownError) as caught:
                client._invoke({
                    "operation": "work.create",
                    "request_id": "request-3",
                    "params": {"mutation_key": "mutation-retry-key"},
                })
        self.assertEqual("mutation-retry-key", caught.exception.request_key)
        self.assertIn("mutation-status --request-key mutation-retry-key", str(caught.exception))
        self.assertIn("--mutation-key", str(caught.exception))

    def test_new_work_item_flushes_mutation_key_before_engine_call(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output = io.StringIO()
            response = {
                "ok": True,
                "result": {
                    "success": True,
                    "rolled_back": False,
                    "mutation_key": "provided-key",
                    "transaction_outcome": "committed",
                    "changed_paths": ["work/active/001-probe/work-item.json"],
                    "diagnostics": [],
                },
                "diagnostics": [],
            }
            with mock.patch.object(engine_client, "EngineClient") as client_type:
                client_type.return_value.call.return_value = response
                with redirect_stdout(output):
                    self.assertEqual(0, cli.main([
                        "new", "work-item", "Probe", "--root", str(root), "--mutation-key", "provided-key"
                    ]))
                args = client_type.return_value.call.call_args
            self.assertIn("Mutation key: provided-key", output.getvalue())
            self.assertEqual("work.create", args.args[0])
            self.assertEqual("provided-key", args.kwargs["params"]["mutation_key"])

    def test_mutation_status_is_read_only_cli_engine_operation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            response = {"ok": True, "result": {"state": "pending", "receipts": [], "unknown_artifacts": []}}
            with mock.patch.object(engine_client, "EngineClient") as client_type:
                client_type.return_value.call.return_value = response
                output = io.StringIO()
                with redirect_stdout(output):
                    self.assertEqual(0, cli.main([
                        "work", "mutation-status", "--root", temp, "--request-key", "request-1"
                    ]))
            client_type.return_value.call.assert_called_once_with(
                "work.mutation-status", root=Path(temp).resolve(), params={"request_key": "request-1"}
            )
            self.assertEqual("pending", json.loads(output.getvalue())["state"])

    def test_json_proposal_output_contains_only_structured_lines(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            response = {
                "ok": True,
                "result": {
                    "success": True,
                    "changed_paths": ["work/proposed/001-probe/work-item.json"],
                    "diagnostics": [{
                        "blocking": False,
                        "code": "dashboard.stale",
                        "message": "stale dashboard",
                        "path": "audits/reports/dashboard.md",
                    }],
                },
                "diagnostics": [{
                    "severity": "warning",
                    "code": "dashboard.stale",
                    "message": "stale dashboard",
                    "path": "audits/reports/dashboard.md",
                }],
            }
            output = io.StringIO()
            with mock.patch.object(engine_client, "EngineClient") as client_type:
                client_type.return_value.call.return_value = response
                with redirect_stdout(output):
                    result = cli._rust_mutation(
                        Path(temp),
                        "work.propose",
                        {"idempotency_key": "json-key"},
                        "Created proposed",
                        timeout=10.0,
                        json_output=True,
                    )
            self.assertEqual(0, result)
            value = json.loads(output.getvalue())
            self.assertEqual("committed", value["outcome"])
            self.assertEqual("dashboard.stale", value["result"]["diagnostics"][0]["code"])
    def test_engine_client_does_not_parse_human_output(self) -> None:
        client = object.__new__(engine_client.EngineClient)
        response = client._decode_response(
            f'{{"protocol":"repopact-engine","protocol_version":{engine_client.PROTOCOL_VERSION},"request_id":"r",'
            + f'"engine_version":"{engine_client.expected_product_version()}","ok":true}}',
            "human stderr is not semantic output",
            "r",
        )
        self.assertTrue(response["ok"])


if __name__ == "__main__":
    unittest.main()
