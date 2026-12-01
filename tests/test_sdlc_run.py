import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load_run_module():
    path = ROOT / "scripts" / "sdlc_run.py"
    spec = importlib.util.spec_from_file_location("sdlc_run_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sdlc_run = load_run_module()
START = datetime(2026, 11, 30, 9, 0, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))


class Clock:
    def __init__(self):
        self.moment = START

    def __call__(self):
        return self.moment

    def advance(self, seconds):
        self.moment += timedelta(seconds=seconds)


class RunTrackingTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.clock = Clock()
        patcher = mock.patch.object(sdlc_run, "now", self.clock)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.directory.cleanup)

    def state(self):
        return sdlc_run.load_state(sdlc_run.latest_run(self.root))

    def events(self):
        lines = (sdlc_run.latest_run(self.root) / "events.jsonl").read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines]

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_start_creates_a_datetime_folder_with_state_and_events(self):
        run_dir = sdlc_run.start_run(self.root, note="HOLD-21")
        self.assertEqual(run_dir.name, "2026-11-30_090000")
        self.assertTrue((run_dir / "state.json").is_file())
        self.assertEqual(self.state()["status"], "active")
        self.assertEqual(self.events()[0]["type"], "run_started")
        self.assertEqual(self.events()[0]["note"], "HOLD-21")

    def test_same_second_start_gets_a_unique_folder_and_supersedes(self):
        first = sdlc_run.start_run(self.root)
        second = sdlc_run.start_run(self.root)
        self.assertEqual(second.name, "2026-11-30_090000-2")
        self.assertEqual(sdlc_run.load_state(first)["status"], "superseded")

    def test_step_records_time_summary_and_estimated_tokens(self):
        self.write("docs/user-story.md", "s" * 400)
        self.write("artifacts/requirements.md", "r" * 800)
        sdlc_run.start_step(self.root, "requirements")
        self.clock.advance(95)
        invocation = sdlc_run.end_step(self.root, "requirements", "done", "Wrote the requirements.")

        self.assertEqual(invocation["duration_seconds"], 95.0)
        self.assertEqual(invocation["tokens"]["source"], "estimated")
        self.assertGreaterEqual(invocation["tokens"]["input"], 100)
        self.assertEqual(invocation["tokens"]["output"], 200)
        entry = self.state()["steps"]["requirements"]
        self.assertEqual(entry["status"], "done")
        self.assertEqual(entry["duration_seconds"], 95.0)
        self.assertEqual(self.state()["totals"]["duration_seconds"], 95.0)
        self.assertEqual([event["type"] for event in self.events()], ["run_started", "step_started", "step_finished"])

    def test_reported_tokens_replace_the_estimate(self):
        sdlc_run.start_step(self.root, "architect")
        sdlc_run.end_step(self.root, "architect", "done", "Wrote the architecture.")
        sdlc_run.report_tokens(self.root, "architect", 12000, 3000)
        tokens = self.state()["steps"]["architect"]["tokens"]
        self.assertEqual(tokens, {"input": 12000, "output": 3000, "total": 15000, "source": "reported"})
        self.assertEqual(self.events()[-1]["type"], "tokens_reported")

    def test_step_end_without_start_has_no_duration(self):
        invocation = sdlc_run.end_step(self.root, "planner", "blocked", "Design review not agreed.")
        self.assertIsNone(invocation["duration_seconds"])
        self.assertEqual(invocation["timing"], "missing step-start")

    def test_implementer_tasks_are_tracked_separately(self):
        sdlc_run.start_step(self.root, "implementer", task="T1")
        self.clock.advance(60)
        sdlc_run.end_step(self.root, "implementer", "done", "T1 done.", task="T1")
        sdlc_run.start_step(self.root, "implementer", task="T2")
        self.clock.advance(30)
        sdlc_run.end_step(self.root, "implementer", "done", "T2 done.", task="T2")
        entry = self.state()["steps"]["implementer"]
        self.assertEqual([item["task"] for item in entry["invocations"]], ["T1", "T2"])
        self.assertEqual(entry["duration_seconds"], 90.0)

    def test_restarting_a_step_marks_the_open_invocation_interrupted(self):
        sdlc_run.start_step(self.root, "verifier")
        sdlc_run.start_step(self.root, "verifier")
        statuses = [item["status"] for item in self.state()["steps"]["verifier"]["invocations"]]
        self.assertEqual(statuses, ["interrupted", "running"])

    def test_release_done_completes_the_run_and_approval_stays_on_it(self):
        sdlc_run.start_step(self.root, "release")
        sdlc_run.end_step(self.root, "release", "done", "Opened the pull request.")
        sdlc_run.approve_step(self.root, 8)
        self.assertEqual(len(sdlc_run.run_dirs(self.root)), 1)
        self.assertEqual(self.state()["status"], "completed")
        self.assertTrue(self.state()["steps"]["release"]["approved"])
        sdlc_run.start_step(self.root, "requirements")
        self.assertEqual(len(sdlc_run.run_dirs(self.root)), 2)

    def test_estimate_skips_secret_and_outside_files(self):
        self.write("config/jira.local.json", "x" * 4000)
        self.write("src/.env", "x" * 4000)
        self.write("src/app.py", "x" * 40)
        tokens = sdlc_run.estimate_tokens(
            self.root, ["config/jira.local.json", "src/.env", "src/../config/jira.local.json", "../outside", "src/app.py"]
        )
        self.assertEqual(tokens, 10)

    def test_summary_is_flattened_and_clipped(self):
        sdlc_run.start_step(self.root, "code-reviewer")
        invocation = sdlc_run.end_step(self.root, "code-reviewer", "done", "line one\nline two " + "x" * 600)
        self.assertNotIn("\n", invocation["summary"])
        self.assertEqual(len(invocation["summary"]), sdlc_run.SUMMARY_LIMIT)

    def test_report_writes_summary_markdown(self):
        sdlc_run.start_step(self.root, "requirements")
        self.clock.advance(125)
        sdlc_run.end_step(self.root, "requirements", "waiting", "Asked six questions.")
        sdlc_run.approve_step(self.root, 1)
        path = sdlc_run.write_report(self.root)
        text = path.read_text(encoding="utf-8")
        self.assertEqual(path.name, "summary.md")
        self.assertIn("| 1 Requirements | `requirements` | waiting | yes | 1 | 2m 05s |", text)
        self.assertIn("Asked six questions.", text)
        self.assertIn("**Total**", text)

    def test_cli_step_end_prints_time_and_tokens(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(sdlc_run.main(["--root", str(self.root), "step-start", "--agent", "planner"]), 0)
            self.clock.advance(42)
            code = sdlc_run.main(
                ["--root", str(self.root), "step-end", "--agent", "planner", "--status", "done", "--summary", "Planned."]
            )
        self.assertEqual(code, 0)
        self.assertIn("time: 42s", output.getvalue())
        self.assertIn("tokens:", output.getvalue())

    def test_cli_report_without_runs_fails_readably(self):
        with redirect_stdout(io.StringIO()), mock.patch("sys.stderr", new_callable=io.StringIO) as error:
            code = sdlc_run.main(["--root", str(self.root), "report"])
        self.assertEqual(code, 1)
        self.assertIn("No run recorded yet", error.getvalue())

    def test_format_duration(self):
        self.assertEqual(sdlc_run.format_duration(None), "n/a")
        self.assertEqual(sdlc_run.format_duration(9.4), "9s")
        self.assertEqual(sdlc_run.format_duration(3725), "1h 02m")


if __name__ == "__main__":
    unittest.main()
