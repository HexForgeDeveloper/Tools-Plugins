"""@brief Exercise the actual publication shell with stub Git so tests never push remotely."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import textwrap
from types import SimpleNamespace
import unittest


class BranchRoutingTests(unittest.TestCase):
    """@brief Verify destination routing and no-op behavior for both supported engine branches."""

    def test_branch_creation_does_not_export_bootstrap_payload(self):
        """@brief Evaluate the actual job gate for bootstrap, normal release pushes and manual dispatch."""
        workflow = (Path(__file__).parents[2] / ".github/workflows/sync-standalone-plugins.yml").read_text()
        condition = workflow.split("    if: >-\n", 1)[1].split("\n    runs-on:", 1)[0]
        condition = " ".join(condition.split()).replace("&&", " and ").replace("||", " or ")
        condition = condition.replace("!github.event.created", "not github.event.created")
        cases = (("5.5", "push", False, True), ("5.8", "push", False, True),
                 ("5.8", "push", True, False), ("5.8", "workflow_dispatch", False, True),
                 ("main", "push", False, False))
        for branch, event, created, expected in cases:
            with self.subTest(branch=branch, event=event, created=created):
                github = SimpleNamespace(ref="refs/heads/" + branch, event_name=event,
                                         event=SimpleNamespace(created=created))
                actual = eval(condition, {"__builtins__": {}}, {"github": github})
                self.assertEqual(actual, expected)

    def run_publication(self, branch, changed=True):
        """@brief Run the workflow's commit step against a recording Git function in a temporary directory."""
        workflow = (Path(__file__).parents[2] / ".github/workflows/sync-standalone-plugins.yml").read_text()
        step = textwrap.dedent(workflow.rsplit("        run: |\n", 1)[1])
        stub = '''
git() {
  if [[ "$1" == diff ]]; then return "$DIFF_EXIT"; fi
  if [[ "$1" == push ]]; then printf '%s\\n' "$*" >> "$PUSH_LOG"; fi
}
'''
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "push.log"
            env = dict(os.environ, VERSION_BRANCH=branch, DIFF_EXIT="1" if changed else "0",
                       PUSH_LOG=log.as_posix(), PLUGIN="CppTemplateGenerator", SOURCE_SHA="fixture")
            result = subprocess.run([shutil.which("bash"), "--noprofile", "--norc", "-c", stub + step],
                                    cwd=directory, env=env, capture_output=True, text=True)
            return result.returncode, log.read_text() if log.exists() else ""

    def test_matching_version_destinations(self):
        """@brief Both release branches push only to the matching version, never main or another version."""
        for branch in ("5.5", "5.8"):
            with self.subTest(branch=branch):
                code, pushes = self.run_publication(branch)
                self.assertEqual(code, 0)
                self.assertEqual(pushes.strip(), f"push origin HEAD:{branch}")

    def test_unsupported_branch_is_rejected(self):
        """@brief Unsupported refs cannot reach a publication command."""
        for branch in ("main", "feature", ""):
            with self.subTest(branch=branch):
                code, pushes = self.run_publication(branch)
                self.assertNotEqual(code, 0)
                self.assertEqual(pushes, "")

    def test_unchanged_payload_does_not_push(self):
        """@brief No-op synchronization leaves both version branches untouched."""
        for branch in ("5.5", "5.8"):
            with self.subTest(branch=branch):
                code, pushes = self.run_publication(branch, changed=False)
                self.assertEqual(code, 0)
                self.assertEqual(pushes, "")


if __name__ == "__main__":
    unittest.main()
