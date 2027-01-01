"""Exercise the public examples as a user would run them."""
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from examples import audience_brief, main
from handoff import DAY, ROOT, build

CASES = json.loads((ROOT / "examples.json").read_text(encoding="utf-8"))
HISTORY = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))


def run(*args):
    output = StringIO()
    with redirect_stdout(output):
        main(list(args))
    return output.getvalue()


class AudienceExamples(unittest.TestCase):
    def test_examples_and_help_start_with_the_proposal(self):
        self.assertEqual(list(CASES), ["proposal", "release", "support"])
        with redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as exit_status:
            main(["--help"])
        self.assertEqual(exit_status.exception.code, 0)
        help_text = " ".join(output.getvalue().split())
        self.assertIn("Support (customer / engineer)", help_text)
        self.assertLess(help_text.index("Proposals"), help_text.index("Releases"))
        self.assertLess(help_text.index("Releases"), help_text.index("Support"))
        self.assertNotIn("unlock", help_text)

    def test_six_prompts_and_json_exports(self):
        for name, first, second in (
            ("proposal", "client", "internal"),
            ("release", "customers", "developers"),
            ("support", "customer", "engineer"),
        ):
            case = CASES[name]
            for audience, other, kept in ((first, second, "R2"), (second, first, "R3")):
                with self.subTest(case=name, audience=audience):
                    specific = case["audiences"][audience]["text"]
                    rules = [case["shared"], specific]
                    prompt = run(name, audience)
                    self.assertEqual(prompt, case["task"] + "\n\nInstructions\n- " +
                                     rules[0] + "\n- " + rules[1] + "\n")
                    self.assertNotIn(case["audiences"][other]["text"], prompt)
                    data = json.loads(run(name, audience, "--format", "json"))
                    self.assertEqual(data, {"task": case["task"], "instructions": rules})
                    log = json.loads(run(name, audience, "--format", "audit"))
                    self.assertEqual(log["included"], ["R1", kept])
                    self.assertEqual(log["audience"], audience)
                    self.assertEqual(log["case"], name)
                    self.assertNotIn(specific, json.dumps(log))

    def test_cost_is_internal_only(self):
        for fmt in ("prompt", "json", "audit"):
            with self.subTest(fmt=fmt):
                self.assertNotIn("$6,500", run("proposal", "client", "--format", fmt))
                private = run("proposal", "internal", "--format", fmt)
                self.assertEqual("$6,500" in private, fmt != "audit")

    def test_support_job_id_is_for_engineers_only(self):
        for fmt in ("prompt", "json", "audit"):
            with self.subTest(fmt=fmt):
                customer = run("support", "customer", "--format", fmt)
                engineer = run("support", "engineer", "--format", fmt)
                self.assertNotIn("EXP-17", customer)
                self.assertEqual("EXP-17" in engineer, fmt != "audit")
                for output in (customer, engineer):
                    self.assertEqual("80% progress for 15 minutes" in output, fmt != "audit")

    def test_reordering_the_audiences_does_not_reassign_rules(self):
        case = deepcopy(CASES["proposal"])
        case["audiences"] = dict(reversed(list(case["audiences"].items())))
        self.assertEqual(audience_brief(case, "client"), audience_brief(CASES["proposal"], "client"))

    def test_conflicting_or_invalid_scopes_fail_closed(self):
        for scope in ("design-review", "global", "unknown"):
            with self.subTest(scope=scope), self.assertRaises(ValueError):
                case = deepcopy(CASES["proposal"])
                case["audiences"]["internal"]["scope"] = scope
                audience_brief(case, "client")

    def test_wrong_audience_or_bad_date_emits_no_brief(self):
        for args in [("proposal", "engineer"), ("support",), ("history", "pilot", "--as-of", "2025-02-29"),
                     ("history", "pilot", "--as-of", "20250401"), ("history", "pilot", "--as-of", "2025-W14-2")]:
            with self.subTest(args=args), redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as error:
                    main(args)
                self.assertEqual(error.exception.code, 2)
                self.assertEqual(out.getvalue(), "")

    def test_retired_command_gives_migration_help_without_a_brief(self):
        for args in [("unlock",), ("unlock", "research", "--format", "json"), ("unlock", "community")]:
            with self.subTest(args=args), redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
                with self.assertRaises(SystemExit) as error:
                    main(args)
                self.assertEqual(error.exception.code, 2)
                self.assertEqual(out.getvalue(), "")
                self.assertIn("support customer", err.getvalue())
                self.assertIn("support engineer", err.getvalue())

    def test_history_across_projects_and_dates(self):
        for project, day, ids in (
            ("design-review", "2025-03-31", ["R1", "R3", "R6", "R7", "R8"]),
            ("design-review", DAY, ["R1", "R3", "R7", "R8"]),
            ("pilot", "2025-03-31", ["R1", "R3", "R5", "R6", "R7", "R8"]),
            ("pilot", DAY, ["R1", "R3", "R5", "R7", "R8"]),
        ):
            with self.subTest(project=project, day=day):
                args = ("history", project, "--as-of", day)
                audit = json.loads(run(*args, "--format", "audit"))
                self.assertEqual(audit["as_of"], day)
                self.assertEqual(audit["task_id"], project)
                self.assertEqual(audit["included"], ids)
                self.assertEqual(audit["excluded"]["R2"], "replaced")
                self.assertEqual(audit["excluded"]["R4"], "example")
                self.assertEqual("$500" in run(*args), project == "pilot")
                self.assertEqual("CSV export" in run(*args), day == "2025-03-31")

    def test_build_custom_task_and_original_defaults(self):
        self.assertEqual(run("history", "design-review"), build(HISTORY)[1])
        brief, prompt, baseline, audit = build(HISTORY, task="Plan.", target="pilot", day="2025-03-31")
        self.assertEqual(brief["task"], "Plan.")
        for output in (prompt, baseline):
            self.assertTrue(output.startswith("Plan.\n"))
        self.assertNotIn("Plan.", json.dumps(audit))
        with self.assertRaises(ValueError):
            build(HISTORY, task="  ")

    def test_one_pass_input_preserves_the_brief_and_baseline(self):
        self.assertEqual(build(iter(HISTORY)), build(HISTORY))

    def test_python_and_cli_expect_the_same_calendar_format(self):
        for day in ("20250401", "2025-W14-2", "2025-02-29", None):
            with self.subTest(day=day), self.assertRaises(ValueError):
                build(HISTORY, day=day)
        for field in ("start", "end"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                build([{**HISTORY[0], field: "20250401"}])
        self.assertEqual(build(HISTORY, day="2024-02-29")[0]["instructions"], [])

    def test_print_only_from_another_directory(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "repo"
            root.mkdir()
            for filename in ("examples.py", "examples.json", "handoff.py", "records.json"):
                copyfile(ROOT / filename, root / filename)
            caller = Path(folder) / "caller"
            caller.mkdir()
            snapshot = root / "out" / "prompt.txt"
            snapshot.parent.mkdir()
            snapshot.write_bytes(b"saved prompt")
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            for args in [("proposal", "client"), ("history", "pilot", "--format", "audit")]:
                with self.subTest(args=args):
                    result = subprocess.run(
                        [sys.executable, str(root / "examples.py"), *args],
                        cwd=caller, capture_output=True, text=True, check=True,
                    )
                    self.assertEqual(result.stdout, run(*args))
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(list(caller.iterdir()), [])
                    self.assertEqual({p: p.read_bytes() for p in root.rglob("*") if p.is_file()}, before)


if __name__ == "__main__":
    unittest.main()
