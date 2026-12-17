"""Offline contract tests for bounded F0 textual acquisition."""

import importlib.util
import io
import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest.mock import Mock, patch

SOURCE = (
    Path(__file__).resolve().parents[5]
    / "sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/acquire.py"
)
SPEC = importlib.util.spec_from_file_location("f0_text_acquisition", SOURCE)
ACQUIRE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ACQUIRE)


class TextAcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory(prefix="ox-f0-acquisition-test-")
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        self.task_patch = patch.object(ACQUIRE, "TASK", self.root)
        self.task_patch.start()
        self.addCleanup(self.task_patch.stop)

    def response(self, url="https://api.github.com/review", body=b"public fixture"):
        response = Mock()
        response.geturl.return_value = url
        response.read.return_value = body
        response.status = 200
        response.headers = {"Content-Type": "text/plain"}
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        return response

    def test_primary_https_hosts_and_default_port_are_allowed(self):
        for host in ACQUIRE.HOSTS:
            for port in ("", ":443"):
                url = f"https://{host}{port}/source/LICENSE?review=1"
                with self.subTest(url=url):
                    self.assertEqual(ACQUIRE.validate_text_url(url), url)

    def test_disallowed_initial_url_never_opens_transport(self):
        urls = (
            "http://api.github.com/review",
            "file:///controlled-fixture",
            "https://other.example/review",
            "https://reader:credential@api.github.com/review",
            "https://api.github.com:444/review",
            "https://api.github.com:not-a-port/review",
            "https://api.github.com/source/%64ownload",
            "https://api.github.com/source/archive.ZIP?text=1",
            " https://api.github.com/review",
            "https://api.github.com/review\n",
        )
        with patch.object(ACQUIRE.urllib.request, "build_opener") as opener:
            for url in urls:
                with self.subTest(url=url):
                    with self.assertRaises(ValueError):
                        ACQUIRE.fetch(url, self.root / "never-written")
            opener.assert_not_called()

    def test_redirect_is_checked_before_following(self):
        handler = ACQUIRE.TextRedirectHandler()
        original = urllib.request.Request("https://api.github.com/review")
        for destination in (
            "http://api.github.com/review",
            "https://other.example/review",
            "https://reader:credential@api.github.com/review",
            "https://api.github.com:444/review",
            "https://api.github.com/archive.crate",
        ):
            with self.subTest(destination=destination):
                with self.assertRaises(ValueError):
                    handler.redirect_request(original, io.BytesIO(), 302, "Found", {}, destination)
        destination = "https://raw.githubusercontent.com/project/revision/LICENSE"
        redirected = handler.redirect_request(original, io.BytesIO(), 302, "Found", {}, destination)
        self.assertEqual(redirected.full_url, destination)

    def test_final_url_is_checked_before_reading_body(self):
        response = self.response(url="http://api.github.com/review")
        with patch.object(ACQUIRE.urllib.request, "build_opener") as factory:
            factory.return_value.open.return_value = response
            with self.assertRaises(ValueError):
                ACQUIRE.fetch("https://api.github.com/review", self.root / "never-written")
        response.read.assert_not_called()
        response.__exit__.assert_called_once()
        self.assertFalse((self.root / "never-written").exists())

    def test_text_body_limit_and_encoding_fail_before_write(self):
        for body, exception in (
            (b"x" * (ACQUIRE.LIMIT + 1), RuntimeError),
            (b"\xff", UnicodeDecodeError),
        ):
            response = self.response(body=body)
            with self.subTest(exception=exception.__name__):
                with patch.object(ACQUIRE.urllib.request, "build_opener") as factory:
                    factory.return_value.open.return_value = response
                    with self.assertRaises(exception):
                        ACQUIRE.fetch("https://api.github.com/review", self.root / "never-written")
                self.assertFalse((self.root / "never-written").exists())

    def test_valid_text_is_exclusive_and_existing_evidence_is_preserved(self):
        response = self.response()
        target = self.root / "review.txt"
        with patch.object(ACQUIRE.urllib.request, "build_opener") as factory:
            factory.return_value.open.return_value = response
            record = ACQUIRE.fetch("https://api.github.com/review", target)
            self.assertEqual(target.read_bytes(), b"public fixture")
            self.assertEqual(record["bytes"], len(b"public fixture"))
            self.assertEqual(record["path"], "review.txt")
            with self.assertRaises(FileExistsError):
                ACQUIRE.fetch("https://api.github.com/review", target)
        self.assertEqual(target.read_bytes(), b"public fixture")

    def test_existing_output_symlink_is_refused(self):
        original = self.root / "original.txt"
        original.write_bytes(b"preserved")
        target = self.root / "review.txt"
        target.symlink_to(original)
        with patch.object(ACQUIRE.urllib.request, "build_opener") as factory:
            factory.return_value.open.return_value = self.response()
            with self.assertRaises(FileExistsError):
                ACQUIRE.fetch("https://api.github.com/review", target)
        self.assertEqual(original.read_bytes(), b"preserved")


if __name__ == "__main__":
    unittest.main(verbosity=2)
