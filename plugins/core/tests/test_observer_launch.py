"""Ako observer spúšťa Claude Code (spustenie: python3 -m unittest discover plugins/core/tests)."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

LOOP = Path(__file__).resolve().parent.parent / "learning" / "agents" / "observer-loop.sh"
FAKE_CLAUDE = """#!/usr/bin/env python3
import json, os, sys
json.dump({"args": sys.argv[1:], "connectors": os.environ.get("ENABLE_CLAUDEAI_MCP_SERVERS"),
           "skip": os.environ.get("ECC_SKIP_OBSERVE")}, open(os.environ["FAKE_CLAUDE_LOG"], "w"))
print('{"status":"analysis_complete"}')
"""


class ObserverLaunchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "bin").mkdir()
        claude = self.tmp / "bin" / "claude"
        claude.write_text(FAKE_CLAUDE, encoding="utf-8")
        claude.chmod(0o755)
        self.project = self.tmp / "data"
        (self.project / "instincts").mkdir(parents=True)
        self.observations = self.project / "observations.jsonl"
        self.observations.write_text('{"event":"user_prompt"}\n' * 3, encoding="utf-8")

    def run_analysis(self):
        env = {**os.environ, "PATH": f"{self.tmp / 'bin'}{os.pathsep}{os.environ['PATH']}",
               "FAKE_CLAUDE_LOG": str(self.tmp / "call.json"),
               "PROJECT_DIR": str(self.project), "PROJECT_ROOT": str(self.tmp), "PROJECT_NAME": "t", "PROJECT_ID": "t",
               "OBSERVATIONS_FILE": str(self.observations), "INSTINCTS_DIR": str(self.project / "instincts"),
               "LOG_FILE": str(self.tmp / "log"), "PID_FILE": str(self.tmp / "pid"),
               "MIN_OBSERVATIONS": "1", "OBSERVER_INTERVAL_SECONDS": "1",
               "OBSERVER_LAST_RUN_LOG": str(self.tmp / "last-run"), "OBSERVER_ACTIVE_HOURS_START": "0",
               "OBSERVER_ACTIVE_HOURS_END": "0", "OBSERVER_MAX_IDLE_SECONDS": "0"}
        subprocess.run(["bash", "-c", f'. "{LOOP}"; analyze_observations'], env=env, capture_output=True, timeout=60)
        log = (self.tmp / "log").read_text(encoding="utf-8")
        self.assertTrue((self.tmp / "call.json").exists(), log)
        return json.loads((self.tmp / "call.json").read_text(encoding="utf-8")), log

    def test_starts_without_connectors_plugins_skills_and_extra_tools(self):
        call, _ = self.run_analysis()
        args = call["args"]
        self.assertEqual(call["connectors"], "false")
        self.assertEqual(call["skip"], "1")
        self.assertIn("--strict-mcp-config", args)
        self.assertNotIn("--mcp-config", args)
        self.assertIn("--disable-slash-commands", args)
        self.assertEqual(args[args.index("--setting-sources") + 1], "project")
        self.assertEqual(args[args.index("--tools") + 1], "Read,Write")

    def test_prompt_lists_already_learned_instincts(self):
        # Observer nemá nástroj na výpis priečinka, bez zoznamu by zapisoval duplikáty.
        (self.project / "instincts" / "run-unit-tests.md").write_text(
            "---\nid: run-unit-tests\ntrigger: when running tests\n---\n", encoding="utf-8")
        call, _ = self.run_analysis()
        prompt = call["args"][call["args"].index("-p") + 1]
        self.assertIn("- run-unit-tests.md: when running tests", prompt)

    def test_long_learned_trigger_is_cut(self):
        (self.project / "instincts" / "long.md").write_text(
            f"---\nid: long\ntrigger: {'x' * 5000}\n---\n", encoding="utf-8")
        call, _ = self.run_analysis()
        self.assertNotIn("x" * 201, call["args"][call["args"].index("-p") + 1])

    def test_analysis_still_completes_and_archives(self):
        call, _ = self.run_analysis()
        # Zapisovať smie len inštinkty a čítať len vlastné dáta, aj keby ho log navádzal inam.
        self.assertEqual(call["args"][call["args"].index("--allowedTools") + 1],
                         f"Read(/{self.project}/**),Edit(/{self.project / 'instincts'}/**)")
        self.assertIn(str(self.project / "instincts"), call["args"][call["args"].index("-p") + 1])
        self.assertFalse(self.observations.exists() and self.observations.read_text(encoding="utf-8"))
        self.assertEqual(len(list((self.project / "observations.archive").glob("processed-*.jsonl"))), 1)


if __name__ == "__main__":
    unittest.main()
