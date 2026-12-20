"""Offline contract checks for the repository CLI. No credential or HTTP request."""

from contextlib import redirect_stderr, redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import sys


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def load_script(name):
    spec = spec_from_file_location(name, SCRIPTS / (name + ".py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cli = load_script("vidiohalo")
with patch.dict(sys.modules, vidiohalo=cli):
    planner = load_script("produce_plan")


class CreatorCLI(TestCase):
    def run_command(self, args):
        with (
            patch.object(cli, "request_json", return_value={}) as request,
            patch.object(sys, "argv", ["vidiohalo.py", *args]),
            redirect_stdout(StringIO()),
            redirect_stderr(StringIO()),
        ):
            cli.main()
            request.assert_called_once()
            if "--request-id" in args:
                self.assertEqual(request.call_args.kwargs["request_id"], args[args.index("--request-id") + 1])
            return request.call_args.args[2]

    def test_talking_and_remake_contract(self):
        talk = ["create-oneclick", "--script", "Hello", "--person", "image_a"]
        remake = [
            "create-remake",
            "--source-asset",
            "video_a",
            "--requirements",
            "Warm lighting",
            "--confirm-points",
            "--request-id",
            "request_0123456789",
        ]
        for mode in (talk, remake):
            self.assertEqual(self.run_command(mode)["resolution"], "720P")
            for resolution in ("480p", "720P", "1080p"):
                body = self.run_command([*mode, "--resolution", resolution])
                self.assertEqual(body["resolution"], resolution.upper())
                self.assertEqual(
                    body["aspect_ratio"], "source" if mode == remake else "9:16"
                )
                if mode == remake:
                    self.assertFalse(body["auto_generate"])
            with self.assertRaises(SystemExit):
                self.run_command([*mode, "--resolution", "2K"])
        for ratio in ("16:9", "1:1", "9:16"):
            self.assertEqual(self.run_command([*talk, "--aspect-ratio", ratio])["aspect_ratio"], ratio)
        with self.assertRaises(SystemExit):
            self.run_command([*talk, "--aspect-ratio", "3:2"])

    def test_review_digest_includes_resolution(self):
        plan = {
            "request_id": "request_0123456789",
            "language": "en",
            "shots": [{"line": "Hello", "visual": "A wide shot"}],
        }
        for site in ("cn", "global"):
            approvals = set()
            for size in cli.RESOLUTIONS:
                draft = planner.brief(plan, "image_a", site, resolution=size)
                self.assertEqual(draft["payload"]["resolution"], size)
                approvals.add(draft["approval"])
            self.assertEqual(len(approvals), 3)
            for ratio in ("16:9", "1:1"):
                draft = planner.brief(plan, "image_a", site, aspect_ratio=ratio)
                self.assertEqual(draft["payload"]["aspect_ratio"], ratio)
                self.assertNotIn(draft["approval"], approvals)
                approvals.add(draft["approval"])

    def test_talk_retries_and_rejections(self):
        args = ["create-oneclick", "--script", "Hello", "--person", "image_a"]
        original = [*args, "--request-id", "request_0123456789"]
        self.assertEqual(self.run_command(original), self.run_command(original))
        for extra in (["--request-id", "short"], ["--speech-rate", "101"], ["--speech-rate", "-51"]):
            with self.assertRaises(SystemExit):
                self.run_command([*args, *extra])

    def test_retired_remake_quote_and_personal_voice_are_unavailable(self):
        args = ["create-remake", "--source-asset", "video_a", "--requirements", "New product",
                "--confirm-points", "--request-id", "request_0123456789"]
        for bad in (["--voice-id", "clone:abc"], ["--tier", "agent"], ["--auto-generate"]):
            with self.assertRaises(SystemExit):
                self.run_command([*args, *bad])
        with self.assertRaises(SystemExit):
            self.run_command(["quote-remake"])

    def test_review_must_match_site_and_approval(self):
        plan = {"request_id": "request_0123456789", "language": "en",
                "shots": [{"line": "Hello", "visual": "Medium shot"}]}
        review = planner.brief(plan, "image_a", "cn")
        with patch.object(cli, "config", return_value=(planner.SITES["global"], "test")), patch.object(cli, "request_json") as api:
            for approval in ("changed", review["approval"]):
                with self.assertRaises(ValueError):
                    planner.submit(review, approval, rights_confirmed=True, confirm_points=True)
            api.assert_not_called()
