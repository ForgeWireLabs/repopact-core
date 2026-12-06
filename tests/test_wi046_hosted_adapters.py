from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GOVERNANCE = ROOT / ".github" / "workflows" / "governance.yml"
RELEASE = ROOT / ".github" / "workflows" / "release.yml"


class HostedAdapterContractTests(unittest.TestCase):
    def test_governance_adapter_is_explicitly_default_off_and_thin(self):
        text = GOVERNANCE.read_text(encoding="utf-8")
        self.assertIn("vars.REPOPACT_GITHUB_CI == 'true'", text)
        self.assertIn("python -m repopact.verify_cli ci --root .", text)
        self.assertNotIn("python -m unittest discover", text)
        self.assertNotIn("python -m repopact.run_conformance", text)
        self.assertNotIn("cargo test", text)
        self.assertNotIn("repopact dashboard", text)
        self.assertNotIn("repopact spec", text)
        self.assertNotIn("REPOPACT_GITHUB_CD", text)

    def test_release_adapter_is_default_off_and_reuses_the_frozen_artifacts(self):
        text = RELEASE.read_text(encoding="utf-8")
        guard = "vars.REPOPACT_GITHUB_CD == 'true'"
        jobs = text.split("jobs:\n", 1)[1]
        job_names = re.findall(r"^  ([A-Za-z0-9_-]+):$", jobs, re.MULTILINE)
        self.assertEqual(["publish"], job_names)
        self.assertEqual(1, text.count(guard))
        self.assertIn("  publish:\n    if: ${{ vars.REPOPACT_GITHUB_CD == 'true' }}", jobs)
        self.assertIn("RELEASE_TAG: ${{ inputs.release_tag }}", text)
        self.assertIn("RELEASE_ID: '469957668'", text)
        self.assertIn('test "$RELEASE_TAG" = "v4.0.0"', text)
        self.assertIn("target_commitish", text)
        self.assertIn("fc7694d6722c79a8a085d6351b342e04b135b646", text)
        self.assertIn("repopact-4.0.0-py3-none-win_amd64.whl", text)
        self.assertIn("repopact-4.0.0-py3-none-manylinux_2_39_x86_64.whl", text)
        self.assertIn("repopact-4.0.0-py3-none-macosx_11_0_arm64.whl", text)
        self.assertIn("repopact-4.0.0.tar.gz", text)
        self.assertIn("SHA256SUMS.txt", text)
        self.assertNotIn("python -m build", text)
        self.assertNotIn("repopact release-build", text)
        self.assertNotIn("REPOPACT_GITHUB_CI", text)
        # Provider-specific OIDC is confined to the sole gated publication job.
        self.assertIn("id-token: write", text)
        self.assertIn("pypa/gh-action-pypi-publish@release/v1", text)

    def test_hosted_release_docs_describe_the_frozen_asset_adapter(self):
        text = (ROOT / "docs" / "guides" / "local-ci-cd.md").read_text(encoding="utf-8")
        for claim in (
            "release-specific adapter",
            "manually dispatched workflow",
            "REPOPACT_GITHUB_CD",
            "469957668",
            "SHA-256 values",
            "does not run release verification",
            "does not replace those steps",
        ):
            self.assertIn(claim, text)
        self.assertNotIn("release verification and artifact construction use the same local release path", text)

    def test_workflow_presence_does_not_encode_an_always_on_job(self):
        for path, variable in (
            (GOVERNANCE, "REPOPACT_GITHUB_CI"),
            (RELEASE, "REPOPACT_GITHUB_CD"),
        ):
            text = path.read_text(encoding="utf-8")
            self.assertIn(f"vars.{variable} == 'true'", text)
            self.assertNotIn("if: ${{ true }}", text)
            self.assertNotIn("if: ${{ always() }}", text)


if __name__ == "__main__":
    unittest.main()
