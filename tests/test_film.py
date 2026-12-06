"""Unit cases for cuts, cards and the stages of a reel (docs/design.md). Run: python3 -m unittest discover tests"""
import tempfile
import unittest
from pathlib import Path

from reel import film, record_card, spec
from reel.record_terminal import device_placement


def write(d: Path, name: str, text: str) -> Path:
    p = d / name
    p.write_text(text)
    return p


SCENE = 'title = "s"\nkind = "card"\n[card]\nlines = ["hi"]\n'


class Stitching(unittest.TestCase):
    # CASE-C6.2
    def test_scenes_overlap_by_one_crossfade(self):
        starts, total = film.scene_starts([6.0, 10.0, 4.0], 0.4)
        self.assertEqual(starts, [0.0, 5.6, 15.2])
        self.assertAlmostEqual(total, 19.2)

    # CASE-C6.2
    def test_narration_moves_with_its_scene(self):
        items = film.shift_items([[("a.wav", 0.5)], [], [("b.wav", 1.0), ("c.wav", 3.0)]], [0.0, 5.6, 15.2])
        self.assertEqual(items, [("a.wav", 0.5), ("b.wav", 16.2), ("c.wav", 18.2)])


class CardValues(unittest.TestCase):
    # CASE-C5.1
    def test_values_come_from_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), "runs.log", "1 2\n3 4\n5 6\n")
            vals = record_card.values({"n": "wc -l < runs.log | tr -d ' '"}, tmp, Path(tmp))
            self.assertEqual(record_card.fill(["Builds run: {n} → 1"], vals), ["Builds run: 3 → 1"])

    # CASE-C5.1
    def test_failing_or_empty_command_stops_the_film(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(record_card.CardError, "n"):
                record_card.values({"n": "cat missing.log"}, tmp, Path(tmp))
            with self.assertRaisesRegex(record_card.CardError, "empty"):
                record_card.values({"n": "true"}, tmp, Path(tmp))

    # CASE-C5.1
    def test_unknown_placeholder_is_named(self):
        with self.assertRaisesRegex(record_card.CardError, "missing_value"):
            record_card.fill(["{missing_value}"], {})


class DeviceSync(unittest.TestCase):
    # CASE-C3.2
    def test_device_started_after_the_terminal_is_delayed(self):
        self.assertEqual(device_placement(105.25, 100.0), (5.25, 0.0))

    # CASE-C3.2
    def test_device_started_before_the_terminal_is_trimmed(self):
        self.assertEqual(device_placement(97.5, 100.0), (0.0, 2.5))


class Squeeze(unittest.TestCase):
    # CASE-C3.3: a step marked squeeze loses the middle of its command's run, even while the screen moves.
    def test_span_is_the_commands_run_minus_both_ends(self):
        from reel.planner import squeeze_spans
        steps = [{"pane": "agent A", "type": "sim-open A", "squeeze": True}]
        beats = [{"start": 10.0, "end": 20.0, "narration": 0.0}]
        cmds = [{"pane": "agent A", "start": 10.6, "end": 16.0, "cmd": "sim-open A"}]
        self.assertEqual(squeeze_spans(steps, beats, cmds), [(11.1, 14.5)])

    # CASE-C3.3
    def test_narration_and_short_runs_are_kept(self):
        from reel.planner import squeeze_spans
        steps = [{"pane": "a", "type": "x", "squeeze": True}, {"pane": "a", "type": "y", "squeeze": True},
                 {"pane": "a", "type": "z"}]
        beats = [{"start": 0.0, "end": 9.0, "narration": 3.0}, {"start": 9.0, "end": 12.0, "narration": 0.0},
                 {"start": 12.0, "end": 30.0, "narration": 0.0}]
        cmds = [{"pane": "a", "start": 0.5, "end": 8.0}, {"pane": "a", "start": 9.5, "end": 11.0},
                {"pane": "a", "start": 12.5, "end": 29.0}]
        # step 1 keeps its narration (until 3.2 s); step 2 runs too briefly; step 3 is not marked
        self.assertEqual(squeeze_spans(steps, beats, cmds), [(3.2, 6.5)])

    # CASE-C3.4
    def test_cut_goes_around_a_later_steps_narration(self):
        from reel.planner import squeeze_spans
        # step 2 types nothing: it waits for more of step 1's output and starts speaking at 20 s, mid-run
        steps = [{"pane": "a", "type": "reel make", "squeeze": True}, {"pane": "a", "say": "Then checks."}]
        beats = [{"start": 0.0, "end": 20.0, "narration": 2.0}, {"start": 20.0, "end": 40.0, "narration": 2.5}]
        cmds = [{"pane": "a", "start": 0.5, "end": 37.0, "cmd": "reel make"}]
        self.assertEqual(squeeze_spans(steps, beats, cmds), [(2.2, 20.0), (22.7, 35.5)])

    # CASE-C3.3
    def test_spans_come_out_of_keep(self):
        from reel.planner import cut_spans
        self.assertEqual(cut_spans([[0.0, 10.0], [12.0, 20.0]], [(3.0, 5.0), (11.0, 14.0)]),
                         [[0.0, 3.0], [5.0, 10.0], [14.0, 20.0]])


class KeepTimeAndTimers(unittest.TestCase):
    # CASE-D1.1: a step marked keep_time (or timer) keeps its command's whole run, cut nowhere.
    def test_command_run_is_put_back_into_keep(self):
        from reel.planner import add_spans, keep_spans
        steps = [{"pane": "a", "type": "time xcodebuild build", "timer": "xcodebuild"}, {"pane": "a", "type": "ls"}]
        beats = [{"start": 2.0, "end": 14.0}, {"start": 14.0, "end": 20.0}]
        cmds = [{"pane": "a", "start": 2.4, "end": 11.0}, {"pane": "a", "start": 14.3, "end": 14.5}]
        spans = keep_spans(steps, beats, cmds)
        self.assertEqual(spans, [(2.4, 11.0)])
        self.assertEqual(add_spans([[0.0, 4.0], [7.0, 8.0], [12.0, 20.0]], spans), [[0.0, 11.0], [12.0, 20.0]])

    # CASE-D1.2: each timer runs over its command, rows in step order, one shared scale.
    def test_timers_come_from_commands(self):
        from reel.planner import timer_items
        steps = [{"pane": "a", "type": "x", "timer": "xcodebuild"}, {"pane": "a", "type": "y", "timer": "agb"}]
        beats = [{"start": 0.0, "end": 10.0}, {"start": 10.0, "end": 14.0}]
        cmds = [{"pane": "a", "start": 0.5, "end": 8.9}, {"pane": "a", "start": 10.4, "end": 11.9}]
        self.assertEqual(timer_items(steps, beats, cmds, 10.0),
                         [{"label": "xcodebuild", "start": 0.5, "end": 8.9, "seconds": 8.4, "scale": 10.0, "row": 0},
                          {"label": "agb", "start": 10.4, "end": 11.9, "seconds": 1.5, "scale": 10.0, "row": 1}])

    # CASE-D1.2: the bar grows in real time and stops at its share of the scale.
    def test_bar_width_follows_time(self):
        from reel.compose_ffmpeg import timer_width
        self.assertEqual(timer_width(0.0, start=1.0, seconds=8.4, scale=10.0, track=1000), 0)
        self.assertEqual(timer_width(5.0, start=1.0, seconds=8.4, scale=10.0, track=1000), 400)
        self.assertEqual(timer_width(30.0, start=1.0, seconds=8.4, scale=10.0, track=1000), 840)
        self.assertEqual(timer_width(30.0, start=1.0, seconds=14.0, scale=10.0, track=1000), 1000)


    # CASE-D1.2: the previous step's short command inside the window is not taken for the timed one.
    def test_timer_matches_the_typed_command(self):
        from reel.planner import timer_items
        steps = [{"type": "cd ../app-feature"}, {"type": "agb xcodebuild build", "timer": "new worktree"}]
        beats = [{"start": 13.9, "end": 14.6}, {"start": 14.6, "end": 20.0}]
        cmds = [{"pane": "main", "start": 14.3, "end": 14.31, "cmd": "cd ../app-feature"},
                {"pane": "main", "start": 18.2, "end": 19.7, "cmd": "agb\\ xcodebuild\\ build"}]
        self.assertEqual(timer_items(steps, beats, cmds, 6.0)[0]["seconds"], 1.5)


class BarCard(unittest.TestCase):
    # CASE-D1.3: bars in a group are as long as their values, the largest filling the track.
    def test_bar_lengths_are_proportional(self):
        from reel.record_card import bar_groups
        groups = [{"title": "First build in a new worktree", "unit": "s",
                   "items": [{"label": "xcodebuild", "value": "echo 8.4"}, {"label": "agb", "value": "echo 1.5"}]}]
        out = bar_groups(groups, ".", Path("."))
        self.assertEqual([round(i["share"], 3) for i in out[0]["items"]], [1.0, 0.179])
        self.assertEqual([i["text"] for i in out[0]["items"]], ["8.4 s", "1.5 s"])

    # CASE-D1.3: a value that is not a number stops the film.
    def test_non_numeric_value_is_refused(self):
        from reel.record_card import CardError, bar_groups
        with self.assertRaisesRegex(CardError, "xcodebuild"):
            bar_groups([{"title": "t", "items": [{"label": "xcodebuild", "value": "echo fast"}]}], ".", Path("."))


class KeptFiles(unittest.TestCase):
    # CASE-D3.1: a scene keeps the named files from its workdir in its own state, so a card can read
    # them after /tmp is gone.
    def test_files_are_copied_into_state(self):
        from reel.record_terminal import keep_files
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "work", Path(tmp) / "out"
            (work / "app").mkdir(parents=True)
            out.mkdir()
            (work / "app" / "runs.log").write_text("1 2\n")
            keep_files(work, out, ["app/runs.log"])
            self.assertEqual((out / "files" / "app" / "runs.log").read_text(), "1 2\n")
            with self.assertRaisesRegex(Exception, "gone.log"):
                keep_files(work, out, ["gone.log"])

    # CASE-D3.1: a card command names another scene's kept files as {files:<scene id>}: its take/files.
    def test_card_reads_kept_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            scenes = Path(tmp) / "scenes"
            kept = scenes / "without" / "take" / "files"
            kept.mkdir(parents=True)
            (kept / "runs.log").write_text("a\nb\nc\n")
            vals = record_card.values({"n": "wc -l < {files:without}/runs.log | tr -d ' '"}, tmp, scenes)
            self.assertEqual(vals, {"n": "3"})
            with self.assertRaisesRegex(record_card.CardError, "scene with "):
                record_card.values({"n": "cat {files:with}/runs.log"}, tmp, scenes)


class Rehearsal(unittest.TestCase):
    # CASE-D2.1: a rehearsal names each problem a recording would hit, before anything is recorded.
    def test_problems_are_named(self):
        from reel.rehearse import judge
        steps = [{"type": "./build.sh"}, {"type": "xcodebuild build"}, {"type": "true"},
                 {"type": "cat log", "wait": "BUILD SUCCEEDED"}]
        cmds = [{"step": 1, "cmd": "./build.sh", "exit": 2}, {"step": 2, "cmd": "xcodebuild build", "exit": None},
                {"step": 3, "cmd": "true", "exit": 0}, {"step": 4, "cmd": "cat log", "exit": 0}]
        problems = judge(steps, cmds, missed={4: "BUILD SUCCEEDED"}, leaks=[("home path", "/Users/someone")])
        text = "\n".join(problems)
        self.assertIn("step 1", text)                 # exited non-zero
        self.assertIn("step 2", text)                 # never finished
        self.assertNotIn("step 3", text)              # exited 0
        self.assertIn("step 4", text)                 # wait never seen
        self.assertIn("/Users/someone", text)         # would leak
        self.assertEqual(judge(steps[:1], [{"step": 1, "cmd": "./build.sh", "exit": 0}], {}, []), [])

    # CASE-D2.2: a take's fingerprint covers its scene and every reel file it names, followed through scripts
    # (setup-shared.sh -> setup-sims.sh -> setup.sh), and nothing of another scene; editing-only fields are out.
    def test_fingerprint_follows_what_the_scene_uses(self):
        from reel import stamp
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "scenes").mkdir()
            (d / "scripts").mkdir()
            write(d / "scenes", "a.toml", 'reset = "bash scripts/setup-shared.sh"\n[[step]]\ntype = "x"\nsay = "One."\n')
            write(d / "scripts", "setup-shared.sh", 'exec bash setup-sims.sh "$1" shared')
            write(d / "scripts", "setup-sims.sh", 'bash "$here/setup.sh" "$demo"')
            write(d / "scripts", "setup.sh", "echo 1")
            write(d / "scenes", "other.toml", "y")
            reel = {"_dir": str(d), "lang": "en"}
            scene = {"_path": str(d / "scenes" / "a.toml"), "step": [{}]}
            first = stamp.take(scene, reel)
            write(d / "scenes", "other.toml", "z")                     # another scene's file
            self.assertEqual(first, stamp.take(scene, reel))
            write(d / "scenes", "a.toml", 'reset = "bash scripts/setup-shared.sh"\n[[step]]\ntype = "x"\nsay = "Two."\n')
            self.assertEqual(first, stamp.take(scene, reel))           # a caption is an editing field
            write(d / "scripts", "setup.sh", "echo 2")                  # two scripts down
            self.assertNotEqual(first, stamp.take(scene, reel))
            self.assertNotEqual(stamp.take(scene, reel), stamp.take({**scene, "step": [{"_narration": 2.1}]}, reel))


class TerminalFocus(unittest.TestCase):
    # A terminal step frames its focus, else the pane it types in, else the whole stage (docs/design.md).
    def test_a_step_that_types_nothing_shows_the_whole_stage(self):
        from reel.record_terminal import beat_focus
        panes = [{"name": "a"}, {"name": "b"}]
        self.assertEqual(beat_focus({"pane": "b", "type": "ls"}, panes), ["b"])
        self.assertEqual(beat_focus({"type": "ls"}, panes), ["a"])
        self.assertEqual(beat_focus({"wait": "ok"}, panes), ["full"])
        self.assertEqual(beat_focus({"wait": "ok", "focus": ["a", "b"]}, panes), ["a", "b"])


class SkipUnchanged(unittest.TestCase):
    # CASE-D5.1: a stage is reused only while it was made from the current inputs and its files are there.
    def test_stage_is_reused_only_when_unchanged(self):
        from reel import stamp
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.assertFalse(stamp.fresh(out, "abc", "scene.mp4"))         # never made
            stamp.write(out, "abc")
            self.assertFalse(stamp.fresh(out, "abc", "scene.mp4"))         # stamped but its video is gone
            (out / "scene.mp4").write_bytes(b"x")
            self.assertTrue(stamp.fresh(out, "abc", "scene.mp4"))
            self.assertFalse(stamp.fresh(out, "def", "scene.mp4"))         # something it uses changed


class FailedScene(unittest.TestCase):
    # CASE-C8: a scene that fails stops the reel with its name and reason; scenes recorded before it stay.
    def test_failed_scene_is_named_and_earlier_scenes_are_kept(self):
        import contextlib
        import io
        import os
        from reel import cli
        root = Path(__file__).resolve().parent.parent
        calls = []

        def take(reel, sc, rerecord):
            calls.append(sc["id"])
            raise cli.Failed("record", sc["id"], "step 3 failed: waited for 'held'", "fix it")

        old_take, old_pre = cli._take, None
        from reel import preflight
        old_pre = preflight.check
        cli._take, preflight.check = take, lambda reel: [(True, "tools", "")]
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = cli.make(str(root / "examples/hello/cli/reel.toml"))
        finally:
            cli._take, preflight.check = old_take, old_pre
        self.assertEqual(code, 1)
        self.assertEqual(calls, ["hello"])
        self.assertIn("FAIL record  scene=hello", out.getvalue())
        self.assertIn("step 3 failed", out.getvalue())


if __name__ == "__main__":
    unittest.main()


class ChromeShot(unittest.TestCase):
    # CASE-C5.2: Chrome wrote the picture but exited non-zero (teardown watchdog on a busy machine)
    def _fake_chrome(self, tmp, writes, code):
        script = Path(tmp) / "chrome"
        body = 'for a in "$@"; do case $a in --screenshot=*) printf png > "${a#--screenshot=}";; esac; done\n' if writes else ""
        script.write_text(f"#!/bin/bash\n{body}exit {code}\n")
        script.chmod(0o755)
        return str(script)

    def test_written_picture_counts_despite_exit_2(self):
        import tempfile
        from unittest import mock
        from reel import cards
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(cards, "chrome", return_value=self._fake_chrome(tmp, True, 2)):
            out = Path(tmp) / "cap.png"
            cards._shot("<p>hi</p>", out, 100, 100)
            self.assertEqual(out.read_text(), "png")

    def test_no_picture_still_fails(self):
        import subprocess
        import tempfile
        from unittest import mock
        from reel import cards
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(cards, "chrome", return_value=self._fake_chrome(tmp, False, 2)):
            out = Path(tmp) / "cap.png"
            out.write_text("stale")  # a picture from an earlier run must not pass for this one
            with self.assertRaises(subprocess.CalledProcessError):
                cards._shot("<p>hi</p>", out, 100, 100)
