# SPDX-License-Identifier: MIT
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = load("check.py")
find = load("skills/find-past-work/scripts/find.py")
report = load("skills/tidy-a-repo/scripts/report.py")


class Check(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        self.folder = self.root / "one"
        self.folder.mkdir()

    def problems(self, name="one", description="Do it. Use when asked.", body="Done when it works."):
        (self.folder / "SKILL.md").write_text(f'---\nname: {name}\ndescription: "{description}"\n---\n\n# One\n\n{body}\n',
                                              encoding="utf-8")
        return " ".join(check.check_skill(self.folder)[1])

    def test_the_skills_here_pass(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check.main([]), 0, out.getvalue())

    def test_a_good_skill_has_no_problems(self):
        self.assertEqual(self.problems(), "")

    def test_each_problem_is_named(self):
        self.assertIn("folder's name", self.problems(name="two"))
        self.assertIn("Use when", self.problems(description="Do it."))
        self.assertIn("Done when", self.problems(body="Go."))
        self.assertIn("does not lead", self.problems(body="Done when [x](../other.md)."))
        self.assertIn("missing", self.problems(body="Done when scripts/run.py works."))

    def test_the_sites_catalog_lists_every_skill(self):
        (self.root / "skills" / "new").mkdir(parents=True)
        self.assertEqual(check.catalog(self.root), [])
        (self.root / "docs").mkdir()
        (self.root / "docs/catalog.json").write_text('{"groups": [{"skills": {"old": {}}}]}', encoding="utf-8")
        self.assertEqual(check.catalog(self.root), ["docs/catalog.json must list new", "docs/catalog.json must drop old"])

    def leaks(self, text, name="notes/a.md"):
        (self.root / name).parent.mkdir(exist_ok=True)
        (self.root / name).write_text(text, encoding="utf-8")
        return check.leaks(self.root)

    def test_private_details_are_found_in_any_file(self):
        for text, what in (("192.168." + "1.5", "a private address"), ("C:\\Users" + "\\me", "a personal path"),
                           ("ghp_" + "a" * 30, "an access token"), ("nas." + "lan", "a private host name")):
            self.assertEqual(self.leaks(f"See {text} now."), [f"notes/a.md has {what}"])
        self.assertEqual(self.leaks("See example.com now."), [])

    def test_your_own_private_words_are_found_but_not_printed(self):
        (self.root / "private-words.txt").write_text("\nhome.example\n", encoding="utf-8")
        self.assertEqual(self.leaks("Open git.HOME.example now."), ["notes/a.md has private word 2"])
        self.assertEqual(self.leaks("Open homeXexample now."), [])


class Find(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)

    def log(self, name, *rows):
        (self.root / name).write_text("\n".join(json.dumps(row) for row in rows) + "\nnot json\n[]\n", encoding="utf-8")

    def row(self, text, role="user", when="2026-01-02T03:04:05Z", **more):
        return {"type": role, "timestamp": when, "message": {"role": role, "content": text}, **more}

    def test_all_words_must_match_and_the_newest_is_first(self):
        self.log("a.jsonl", self.row("Use the blue Door"), self.row("the door is red"),
                 self.row([{"type": "text", "text": "blue door again"}], "assistant", "2026-01-03T00:00:00Z"))
        rows = find.search(["BLUE", "door"], [self.root])
        self.assertEqual([(r[1], r[2]) for r in rows], [("assistant", "blue door again"), ("user", "Use the blue Door")])
        self.assertEqual(len(find.search(["blue"], [self.root], who="user")), 1)

    def test_a_codex_log_is_read(self):
        self.log("c.jsonl", {"timestamp": "2026-01-01T00:00:00Z", "type": "response_item",
                             "payload": {"role": "user", "content": [{"type": "input_text", "text": "blue"}]}})
        self.assertEqual(len(find.search(["blue"], [self.root])), 1)

    def test_tool_results_summaries_and_copies_are_left_out(self):
        self.log("a.jsonl", self.row([{"type": "tool_result", "content": "blue"}]), self.row("blue", isCompactSummary=True),
                 self.row("blue"))
        self.log("b.jsonl", self.row("blue"))
        self.assertEqual(len(find.search(["blue"], [self.root])), 1)

    def test_old_sessions_are_skipped(self):
        self.log("a.jsonl", self.row("blue"))
        os.utime(self.root / "a.jsonl", (1, 1))
        self.assertEqual(find.search(["blue"], [self.root], days=5), [])

    def test_secrets_are_hidden(self):
        for secret in ("ghp_" + "a1" * 15, "password=hunter2hunter2", "Authorization: Bearer abcdef123456789"):
            text = find.excerpt(f"blue {secret} end", ["blue"])
            self.assertIn("[hidden]", text)
            self.assertNotIn(secret[-9:], text)
        self.assertIn("//[hidden]@host", find.excerpt("blue https://me:pass@host", ["blue"]))


class Report(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        self.repo = self.root / "repo"
        self.git("init", "-q", "-b", "master", str(self.repo), at=self.root)
        for key, value in (("user.name", "T"), ("user.email", "t@example.com"), ("commit.gpgsign", "false")):
            self.git("config", key, value)
        self.commit("base")

    def git(self, *args, at=None):
        subprocess.run(["git", "-C", str(at or self.repo), *args], check=True, capture_output=True)

    def commit(self, name):
        (self.repo / name).write_text(name, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", name)

    def lines(self):
        return {line.split()[0]: line for line in report.report(str(self.repo)).splitlines() if line.startswith("  ")}

    def test_each_kind_of_branch(self):
        self.git("branch", "merged")
        for name in ("squashed", "own"):
            self.git("checkout", "-qb", name, "master")
            self.commit(name)
        self.git("checkout", "-q", "master")
        self.git("merge", "-q", "--squash", "squashed")
        self.git("commit", "-qm", "squash")
        lines = self.lines()
        self.assertTrue(lines["merged"].endswith("merged"))
        self.assertIn("same changes as the base", lines["squashed"])
        self.assertIn("1 own commits, 1 of them only here", lines["own"])
        self.git("update-ref", "refs/remotes/origin/own", "own")
        self.assertIn("1 own commits, on a remote", self.lines()["own"])

    def test_worktrees_and_stashes(self):
        tree = self.root / "tree"
        self.git("worktree", "add", "-q", "-b", "used", str(tree))
        (tree / "new").write_text("x", encoding="utf-8")
        text = report.report(str(self.repo))
        self.assertIn("in use by", self.lines()["used"])
        self.assertIn("1 uncommitted changes", text)
        self.assertIn("  none", text)
        (self.repo / "base").write_text("changed", encoding="utf-8")
        self.git("stash")
        self.assertIn("stash@{0}", report.report(str(self.repo)))


if __name__ == "__main__":
    unittest.main()
