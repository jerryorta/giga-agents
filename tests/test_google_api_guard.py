import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOOK = REPO / "plugins/giga-standards/hooks/guard-google-api-access.py"


def clean_env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(extra)
    return env


class GuardGoogleApiAccessTest(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.mkdtemp(prefix="scratchpad-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.scratch, True))

    def run_hook(self, stdin: str) -> subprocess.CompletedProcess:
        return subprocess.run(["python3", str(HOOK)], input=stdin, capture_output=True,
                              text=True, env=clean_env(), check=False)

    def call(self, tool: str, tool_input: dict, **extra) -> subprocess.CompletedProcess:
        payload = {"tool_name": tool, "tool_input": tool_input, "cwd": "/repo", "session_id": "s", **extra}
        return self.run_hook(json.dumps(payload))

    def assert_deny(self, result: subprocess.CompletedProcess) -> None:
        self.assertEqual(result.returncode, 0)
        out = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "PreToolUse")
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("MCP", out["permissionDecisionReason"])

    def assert_allow(self, result: subprocess.CompletedProcess) -> None:
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def bash(self, command: str) -> subprocess.CompletedProcess:
        return self.call("Bash", {"command": command})

    def test_denies_curl_with_minted_token(self):
        self.assert_deny(self.bash('curl -s -H "Authorization: Bearer $(gcloud auth print-access-token)" '
                                   "https://monitoring.googleapis.com/v3/projects/x/timeSeries"))

    def test_denies_token_assignment(self):
        self.assert_deny(self.bash("TOKEN=$(gcloud auth application-default print-access-token)"))

    def test_denies_continued_curl(self):
        self.assert_deny(self.bash("curl -s \\\n  -X GET \\\n  https://firebasehosting.googleapis.com/v1beta1/sites"))

    def test_denies_heredoc_urllib(self):
        self.assert_deny(self.bash(
            "python3 - <<'EOF'\nimport urllib.request\n"
            "urllib.request.urlopen(\"https://monitoring.googleapis.com/v3/x\")\nEOF"))

    def test_denies_inline_python(self):
        self.assert_deny(self.bash(
            "python3 -c \"import urllib.request; urllib.request.urlopen('https://firestore.googleapis.com/v1/x')\""))

    def test_denies_node_fetch(self):
        self.assert_deny(self.bash("node -e \"fetch('https://bigquery.googleapis.com/bigquery/v2/x')\""))

    def test_denies_wget_firebaseio(self):
        self.assert_deny(self.bash("wget -qO- https://demo.firebaseio.com/a.json"))

    def test_denies_scratchpad_write(self):
        self.assert_deny(self.call(
            "Write", {"file_path": f"{self.scratch}/metrics.py",
                      "content": "import urllib.request\nurllib.request.urlopen('https://monitoring.googleapis.com/v3/x')\n"},
            scratchpad_dir=self.scratch))

    def test_denies_tmp_write_with_token(self):
        self.assert_deny(self.call("Write", {"file_path": "/tmp/x.sh",
                                             "content": "gcloud auth print-access-token\n"}))

    def test_denies_multiedit_second_edit(self):
        self.assert_deny(self.call("MultiEdit", {"file_path": "/private/tmp/a.py", "edits": [
            {"old_string": "a", "new_string": "b"},
            {"old_string": "c", "new_string": "import urllib.request\nurllib.request.urlopen('https://storage.googleapis.com/x')"}]}))

    def test_denies_cat_heredoc_writing_scratch_script(self):
        self.assert_deny(self.bash(
            "cat <<'EOF' > /tmp/m.py\nimport urllib.request\n"
            "urllib.request.urlopen(\"https://monitoring.googleapis.com/v3/x\")\nEOF"))

    def test_denies_tee_heredoc_writing_scratch_script(self):
        self.assert_deny(self.bash("tee /tmp/t.sh <<'EOF'\ncurl https://x.googleapis.com/v1\nEOF"))

    def test_denies_git_then_curl_segment(self):
        self.assert_deny(self.bash('git commit -m "fix" && curl https://x.googleapis.com'))

    def test_denies_scratch_script_with_client_and_url(self):
        self.assert_deny(self.call("Write", {"file_path": "/tmp/a.py", "content":
            "from google.auth.transport.requests import AuthorizedSession\n"
            "u = 'https://storage.googleapis.com/b'\n"}))

    def test_allows_git_commit_double_quoted(self):
        self.assert_allow(self.bash('git commit -m "docs: use gcloud not curl for run.googleapis.com"'))

    def test_allows_git_commit_single_quoted(self):
        self.assert_allow(self.bash("git commit -m 'docs: use gcloud not curl for run.googleapis.com'"))

    def test_allows_git_commit_heredoc_message(self):
        self.assert_allow(self.bash(
            "git commit -m \"$(cat <<'EOF'\ndocs: replace curl with gcloud for run.googleapis.com\nEOF\n)\""))

    def test_allows_git_commit_mentioning_token_flag(self):
        self.assert_allow(self.bash('git commit -m "docs(arch): ban print-access-token"'))

    def test_allows_gh_pr_create(self):
        self.assert_allow(self.bash('gh pr create --title x --body "stop using curl against storage.googleapis.com"'))

    def test_allows_echo(self):
        self.assert_allow(self.bash('echo "use gcloud, not curl, for firestore.googleapis.com"'))

    def test_allows_printf(self):
        self.assert_allow(self.bash("printf '%s\\n' \"curl https://x.googleapis.com\""))

    def test_allows_cat_heredoc_into_repo_doc(self):
        self.assert_allow(self.bash(
            "cat <<'EOF' > docs/x.md\ncurl https://x.googleapis.com/v1\n"
            "gcloud auth print-access-token\nEOF"))

    def test_allows_scratch_script_url_without_client(self):
        self.assert_allow(self.call("Write", {"file_path": "/tmp/a.py",
                                              "content": "P = 'storage.googleapis.com/bucket/obj'\n"
                                                         "U = 'https://storage.googleapis.com/bucket/obj'\n"}))

    def test_allows_scratch_script_with_fonts_host(self):
        self.assert_allow(self.call("Write", {"file_path": "/tmp/a.py", "content":
            "import urllib.request\nurllib.request.urlopen('https://fonts.googleapis.com/css?family=X')\n"}))

    def test_allows_curl_fonts_host(self):
        self.assert_allow(self.bash("curl -s 'https://fonts.googleapis.com/css2?family=Inter'"))

    def test_allows_gcloud_cli(self):
        self.assert_allow(self.bash("gcloud functions describe f --gen2 --region=us-central1"))

    def test_allows_bq(self):
        self.assert_allow(self.bash("bq query --use_legacy_sql=false 'SELECT 1'"))

    def test_allows_firebase_deploy(self):
        self.assert_allow(self.bash("firebase deploy --only hosting:site"))

    def test_allows_services_enable(self):
        self.assert_allow(self.bash("gcloud services enable firestore.googleapis.com"))

    def test_allows_git_grep(self):
        self.assert_allow(self.bash('git grep -n "curl.*googleapis.com"'))

    def test_allows_rg_for_token_marker(self):
        self.assert_allow(self.bash('cd repo && rg "print-access-token" docs/'))

    def test_allows_grep(self):
        self.assert_allow(self.bash('grep -rn "googleapis" .'))

    def test_allows_curl_and_gcloud_in_separate_segments(self):
        self.assert_allow(self.bash("curl -s https://example.com/health && "
                                    "gcloud services list --filter=firestore.googleapis.com"))

    def test_allows_localhost_curl(self):
        self.assert_allow(self.bash("curl -s http://localhost:8080/v1/projects/demo/databases/(default)/documents"))

    def test_allows_repo_source_write(self):
        self.assert_allow(self.call("Write", {
            "file_path": "src/app/gmail-transport.ts",
            "content": "const u = 'https://gmail.googleapis.com/gmail/v1/users/me';\n"}))

    def test_allows_scratch_markdown(self):
        self.assert_allow(self.call(
            "Write", {"file_path": f"{self.scratch}/notes.md",
                      "content": "see https://monitoring.googleapis.com/v3\n"},
            scratchpad_dir=self.scratch))

    def test_allows_scope_url_in_scratch_script(self):
        self.assert_allow(self.call(
            "Write", {"file_path": f"{self.scratch}/scopes.py",
                      "content": "S = 'https://www.googleapis.com/auth/cloud-platform'\n"},
            scratchpad_dir=self.scratch))

    def test_allows_empty_stdin(self):
        self.assert_allow(self.run_hook(""))

    def test_allows_malformed_stdin(self):
        self.assert_allow(self.run_hook("{not json"))

    def test_allows_read_tool(self):
        self.assert_allow(self.call("Read", {"file_path": "/tmp/x.py"}))


if __name__ == "__main__":
    unittest.main()
