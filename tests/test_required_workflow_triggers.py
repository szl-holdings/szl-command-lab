# SPDX-License-Identifier: Apache-2.0
"""Keep required workflow contexts observable on every protected main revision."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / ".github" / "workflows"


class RequiredWorkflowTriggers(unittest.TestCase):
    def assert_main_and_pr(self, filename, job, *, dispatch=False):
        source = (ROOT / filename).read_text(encoding="utf-8")
        # These deliberately small, repository-owned event blocks have one
        # canonical shape. A path filter or skipped branch must fail the gate.
        event_block = source.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
        lines = [line.rstrip() for line in event_block.splitlines()
                 if line.strip() and not line.lstrip().startswith("#")]
        expected = ["  pull_request:", "  push:", "    branches: [main]"]
        if dispatch:
            expected.append("  workflow_dispatch:")
        self.assertEqual(lines, expected)
        job_block = source.split(f"\n  {job}:\n", 1)[1]
        self.assertFalse(any(line.startswith("    if:") for line in job_block.splitlines()),
                         f"Required job {job} cannot be conditionally skipped")

    def test_energy_probe_runs_on_every_main_and_pr(self):
        self.assert_main_and_pr("energy-probe.yml", "probe", dispatch=True)

    def test_forbidden_domain_runs_on_every_main_and_pr(self):
        self.assert_main_and_pr("forbidden-domain.yml", "scan")


    def test_atlas_publish_covers_docker_copy_inputs(self):
        dockerfile = (ROOT.parents[1] / "Dockerfile").read_text(encoding="utf-8")
        workflow = (ROOT / "hf-sync.yml").read_text(encoding="utf-8")
        # The governed Atlas image uses simple one-source COPY instructions.
        # Fail closed if that contract changes instead of silently omitting inputs.
        paths_block = workflow.split("    paths:\n", 1)[1].split("  workflow_dispatch:", 1)[0]
        filters = {line.strip()[2:] for line in paths_block.splitlines()
                   if line.strip().startswith("- ")}
        for line in dockerfile.splitlines():
            if not line.startswith("COPY "):
                continue
            parts = line.split()
            self.assertEqual(len(parts), 3, f"Review COPY input contract: {line}")
            source = parts[1]
            covered = source in filters or any(
                path.endswith("/**") and
                (source == path[:-3] or source.startswith(path[:-2]))
                for path in filters
            )
            self.assertTrue(covered, f"Atlas deployment path filter omits {source}")


if __name__ == "__main__":
    unittest.main()
