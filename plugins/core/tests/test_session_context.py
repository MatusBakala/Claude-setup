"""Testy pre scripts/session-context.py (spustenie: python3 -m unittest discover plugins/core/tests)."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
# Claude Code dlhší výstup hooku nahradí ukážkou prvých 2 000 znakov.
HOOK_LIMIT = 10_000


def write_instinct(directory, id_, action="Do the thing.", short=None, confidence="0.8", trigger="when testing"):
    directory.mkdir(parents=True, exist_ok=True)
    short_line = f"short: {short}\n" if short else ""
    (directory / f"{id_}.md").write_text(
        f"---\nid: {id_}\ntrigger: {trigger}\n{short_line}confidence: {confidence}\n---\n\n# {id_}\n\n## Action\n{action}\n",
        encoding="utf-8",
    )


class SessionContextTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.project = self.tmp / "project"
        self.project.mkdir()
        self.data = self.tmp / "homunculus"

    def contexts(self, plugin=PLUGIN):
        """Spustí príkazy presne tak, ako ich má hooks.json, a vráti texty pre kontext."""
        hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        commands = [h["command"] for group in hooks["hooks"]["SessionStart"] for h in group["hooks"]
                    if "session-context.py" in h["command"]]
        env = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(plugin), "CLAUDE_PROJECT_DIR": str(self.project),
               "CLV2_HOMUNCULUS_DIR": str(self.data)}
        texts = []
        for command in commands:
            out = subprocess.run(["bash", "-c", command], input="{}", capture_output=True, text=True, env=env, timeout=30)
            if out.stdout.strip():
                texts.append(json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"])
        return texts

    def fake_plugin(self):
        plugin = self.tmp / "plugin"
        shutil.copytree(PLUGIN / "scripts", plugin / "scripts")
        shutil.copytree(PLUGIN / "learning", plugin / "learning")
        (plugin / "context").mkdir()
        (plugin / "context" / "preferencie.md").write_text("# Preferencie\n", encoding="utf-8")
        return plugin

    def test_every_text_fits_the_hook_limit(self):
        texts = self.contexts()
        self.assertTrue(texts)
        for text in texts:
            self.assertLessEqual(len(text), HOOK_LIMIT, text[:60])

    def test_whole_preferences_and_all_approved_instincts_are_included(self):
        joined = "\n".join(self.contexts())
        self.assertIn((PLUGIN / "context" / "preferencie.md").read_text(encoding="utf-8").strip(), joined)
        for path in (PLUGIN / "instincts").glob("*.md"):
            if path.name != "README.md":
                self.assertIn(f"**{path.stem}**", joined,
                              "Schválené inštinkty sa už nezmestia celé: zlúč podobné alebo ich presuň do skillu.")

    def test_every_approved_instinct_has_a_short_version(self):
        for path in (PLUGIN / "instincts").glob("*.md"):
            if path.name == "README.md":
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            shorts = [l[len("short: "):] for l in lines[:lines.index("---", 1)] if l.startswith("short: ")]
            self.assertEqual(len(shorts), 1, path.name)
            self.assertLessEqual(len(shorts[0]), 200, path.name)

    def test_short_version_is_used_and_full_action_is_the_fallback(self):
        plugin = self.fake_plugin()
        write_instinct(plugin / "instincts", "with-short", action="Long explanation.", short="Short rule.")
        write_instinct(plugin / "instincts", "without-short", action="Full action.")
        joined = "\n".join(self.contexts(plugin))
        self.assertIn("Short rule.", joined)
        self.assertNotIn("Long explanation.", joined)
        self.assertIn("Full action.", joined)

    def test_folder_with_full_rules_is_named_even_when_everything_fits(self):
        plugin = self.fake_plugin()
        write_instinct(plugin / "instincts", "global-rule", short="Global rule.")
        write_instinct(self.project / ".claude" / "instincts", "project-rule", short="Project rule.")
        joined = "\n".join(self.contexts(plugin))
        self.assertIn(f"{plugin / 'instincts'}/<id>.md", joined)
        self.assertIn(f"{self.project / '.claude' / 'instincts'}/<id>.md", joined)

    def test_rules_that_do_not_fit_are_named_with_their_folder(self):
        plugin = self.fake_plugin()
        for n in range(80):
            write_instinct(plugin / "instincts", f"rule-{n:02d}", action="x" * 300)
        write_instinct(self.data / "instincts" / "personal", "auto-tip", action="y" * 300, confidence="0.9")
        texts = self.contexts(plugin)
        joined = "\n".join(texts)
        for text in texts:
            self.assertLessEqual(len(text), HOOK_LIMIT)
        for n in range(80):
            self.assertIn(f"rule-{n:02d}", joined)
        self.assertIn(str(plugin / "instincts"), joined)
        # Neschválený tip ustúpi ako prvý a nesmie sa ocitnúť medzi schválenými pravidlami.
        self.assertNotIn("auto-tip", joined)

    def test_personal_instincts_point_to_their_own_folder(self):
        plugin = self.fake_plugin()
        write_instinct(plugin / "instincts" / "osobne", "personal-rule", short="Personal rule.")
        joined = "\n".join(self.contexts(plugin))
        self.assertIn("Personal rule.", joined)
        self.assertIn(f"{plugin / 'instincts' / 'osobne'}/<id>.md", joined)

    def test_project_folder_name_is_not_run_as_a_command(self):
        self.project = self.tmp / "x$(touch marker)"
        self.project.mkdir()
        self.contexts()
        self.assertEqual([p for p in (Path.cwd() / "marker", self.project / "marker") if p.exists()], [])


if __name__ == "__main__":
    unittest.main()
