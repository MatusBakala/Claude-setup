"""Kontrola odovzdávky implementera (spustenie: python3 -m unittest discover plugins/core/tests)."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CORE = Path(__file__).resolve().parent.parent
SCRIPT = CORE / "scripts" / "brief-check.py"
SUMMARY = "Hotovo, zmena je v appke a testy prešli."


def matches(matcher, name):
    """Pravidlo z dokumentácie hookov: len písmená, číslice, `_- ,|` = presný názov, inak neukotvený regex."""
    if re.fullmatch(r"[A-Za-z0-9_\-, |]+", matcher):
        return name in [part.strip() for part in re.split(r"[|,]", matcher)]
    return re.search(matcher, name) is not None


def tool_use(name, **tool_input):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": tool_input}]}}


class MatcherTest(unittest.TestCase):
    def setUp(self):
        hooks = json.loads((CORE / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.matcher = hooks["SubagentStop"][0]["matcher"]

    def test_plugin_and_personal_implementer_are_checked(self):
        for name in ("implementer", "core:implementer"):
            self.assertTrue(matches(self.matcher, name), name)

    def test_other_agents_are_left_alone(self):
        for name in ("core:architect", "core:code-reviewer", "implementer-notes", "my-implementer"):
            self.assertFalse(matches(self.matcher, name), name)


class ReportTest(unittest.TestCase):
    def stop(self, last_message, transcript=None, **extra):
        """Spustí hook tak ako Claude Code a vráti dôvod vrátenia, alebo None."""
        data = {"hook_event_name": "SubagentStop", "agent_type": "core:implementer", "stop_hook_active": False,
                "last_assistant_message": last_message, **extra}
        with tempfile.TemporaryDirectory() as tmp:
            if transcript is not None:
                path = Path(tmp) / "agent.jsonl"
                lines = [entry if isinstance(entry, str) else json.dumps(entry) for entry in transcript]
                path.write_text("\n".join(lines), encoding="utf-8")
                data["agent_transcript_path"] = str(path)
            env = {k: v for k, v in os.environ.items() if k != "CORE_BRIEF_CHECK"}
            r = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(data), env=env,
                               capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["reason"] if r.stdout.strip() else None

    def test_commit_in_the_last_message(self):
        for report in ("commit: 1a2b3c4d", "**commit:** `1a2b3c4d`", "Commit: `1a2b3c4d5e6f`\nfiles: a.js"):
            self.assertIsNone(self.stop(report), report)

    def test_commit_handed_back_through_the_tool(self):
        transcript = [tool_use("Edit", file_path="a.js"),
                      tool_use("SubagentHandback", message="commit: 1a2b3c4d\ntests: 3/3")]
        self.assertIsNone(self.stop(SUMMARY, transcript))
        self.assertIsNone(self.stop("", transcript))
        self.assertIsNone(self.stop(None, transcript))

    def test_blocked_handed_back_through_the_tool(self):
        self.assertIsNone(self.stop(SUMMARY, [tool_use("SubagentHandback", message="BLOCKED: chýba rozhranie")]))

    def test_summary_without_commit_is_sent_back(self):
        self.assertIn("commit", self.stop(SUMMARY))
        self.assertIn("commit", self.stop(SUMMARY, [tool_use("SubagentHandback", message=SUMMARY)]))

    def test_only_the_last_hand_back_counts(self):
        transcript = [tool_use("SubagentHandback", message="commit: 1a2b3c4d"),
                      tool_use("SubagentHandback", message=SUMMARY)]
        self.assertIsNotNone(self.stop(SUMMARY, transcript))

    def test_hand_back_from_before_a_resume_does_not_count(self):
        resumed = {"type": "user", "origin": {"kind": "coordinator"}, "isMeta": True,
                   "message": {"content": [{"type": "text", "text": "Oprav nález z review."}]}}
        done = tool_use("SubagentHandback", message="commit: 1a2b3c4d")
        self.assertIsNotNone(self.stop("Opravené.", [done, resumed]))
        self.assertIsNone(self.stop("Opravené.", [done, resumed, done]))

    def test_commit_mentioned_elsewhere_is_not_a_report(self):
        self.assertIsNotNone(self.stop(SUMMARY, [tool_use("Bash", command="echo commit: 1a2b3c4d SubagentHandback")]))

    def test_unreadable_transcript_falls_back_to_the_message(self):
        broken = ["{SubagentHandback", '["SubagentHandback"]', '{"message": "SubagentHandback"}']
        self.assertIsNotNone(self.stop(SUMMARY, broken))
        self.assertIsNotNone(self.stop(SUMMARY, agent_transcript_path="/nonexistent/agent.jsonl"))
        self.assertIsNone(self.stop("commit: 1a2b3c4d", broken))

    def test_agent_is_sent_back_only_once(self):
        self.assertIsNone(self.stop(SUMMARY, stop_hook_active=True))


if __name__ == "__main__":
    unittest.main()
