"""Backend entry-point fixtures plus a small real GNU time descriptor probe."""

import argparse
import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from test_metadata_preservation import TASKS, collision_cases, load, repeat_case

SOURCE = TASKS / "INTEGRACAO-D14-20261202/verification/backend_replay.py"
NAMES = ("backend-current", "history-current-0", "history-current-1", "history-current-2")
METRICS = ("execute_ms", "verify_ms", "runtime_cancel_exit_ms", "verify_cancel_exit_ms")


def time_descriptor_probe():
    """GNU time must write the reserved inode even after its name is replaced."""
    with tempfile.TemporaryDirectory(prefix="ox-time-fd-probe-") as directory:
        root = Path(directory)
        usage_path = root / "usage.log"
        retained = root / "reserved-inode.log"
        sentinel = b"concurrent named sentinel\x00\xff\n"
        with usage_path.open("x+b") as usage:
            inode = os.fstat(usage.fileno()).st_ino
            usage_path.rename(retained)
            usage_path.write_bytes(sentinel)
            command = ["/usr/bin/time", "-v", "-o", f"/proc/self/fd/{usage.fileno()}",
                       "/usr/bin/python3", "-I", "-S", "-c", "pass"]
            child = subprocess.run(command, cwd=root, env=dict(os.environ, LC_ALL="C"),
                                   pass_fds=(usage.fileno(),), capture_output=True, timeout=10, check=False)
            usage.seek(0)
            raw = usage.read()
            return {
                "command": command, "exit": child.returncode, "stdout_hex": child.stdout.hex(),
                "stderr_hex": child.stderr.hex(), "raw_time": raw.decode(),
                "rss_matches": re.findall(r"Maximum resident set size \(kbytes\): (\d+)", raw.decode()),
                "sentinel_unchanged": usage_path.read_bytes() == sentinel,
                "reserved_inode_unchanged": retained.stat().st_ino == inode,
                "reserved_bytes_match": retained.read_bytes() == raw,
                "time_log": str(usage_path), "retained_inode_path": str(retained),
                "limit": "Small descriptor qualification only; no historical benchmark or arbitrary same-uid writer protection.",
            }


@contextlib.contextmanager
def fixture(failure=None, values=(1, 2, 3, 4), backend_rss=1234, history_rss=2345):
    with tempfile.TemporaryDirectory(prefix="ox-backend-preserve-") as directory:
        root = Path(directory)
        base = root / "task"
        verification = base / "verification"
        implementation = base / "implementation"
        frozen = root / "frozen/debug"
        out = root / "out"
        for path in (verification, implementation, frozen / "examples"):
            path.mkdir(parents=True)
        binaries = {}
        for name in ("examples/f0_measure", "examples/history_measure", "local-oracle"):
            path = frozen / name
            path.write_bytes(("fixture " + name).encode())
            binaries[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        (implementation / "backend-current-binding.json").write_text(json.dumps({"binaries": binaries}))
        namespace = load(SOURCE, ROOT=root, BASE=base, FROZEN=frozen, OUT=out)
        outputs = [verification / (name + suffix) for name in NAMES
                   for suffix in (".log", "-time.log", "-execution.json")]
        outputs.append(verification / "backend-independent.json")
        state = SimpleNamespace(root=root, out=out, outputs=outputs, effects=[],
                                main=namespace["main"], calls=[], namespace=namespace)
        original_read = namespace["read"]

        def read(path):
            state.effects.append(("read", path))
            return original_read(path)

        def child(command, **kwargs):
            state.effects.append(("child", command))
            state.calls.append((command, kwargs))
            is_backend = len(state.calls) == 1
            usage = Path(command[3])
            if str(usage).startswith("/proc/self/fd/"):
                if kwargs["pass_fds"] != (int(usage.name),):
                    raise AssertionError("Descriptor missing from inheritance")
            rss = backend_rss if is_backend else history_rss
            raw_usage = f"Maximum resident set size (kbytes): {rss}\n".encode()
            if failure == "rss-parse":
                raw_usage = b"no RSS field\n"
            with usage.open("wb") as stream:
                stream.write(raw_usage)
            if is_backend:
                count = 19 if failure == "rows" else 20
                text = ",".join(("iteration", *METRICS)) + "\n"
                for index in range(count):
                    text += ",".join(map(str, (index, *values))) + "\n"
            else:
                index = len(state.calls) - 2
                corpus = out / f"history-{index}"
                corpus.mkdir()
                for name in ("0", "1"):
                    with (corpus / name).open("xb") as stream:
                        stream.truncate(15 * 1024 * 1024)
                text = "admission_refused=history content budget (128 MiB) exhausted; no oracle launched; previous observations retained\n"
                text += "observations=2,elapsed_ms=1.25,before_payload_bytes=63869984\n"
                if failure == "history":
                    text = text.replace("observations=2", "observations=3")
            kwargs["stdout"].write(text.encode())
            if failure == "timeout":
                raise subprocess.TimeoutExpired(command, 120)
            return SimpleNamespace(returncode=7 if failure == "exit" else 0)

        with (
            mock.patch.dict(namespace["main"].__globals__, read=read),
            mock.patch.object(namespace["subprocess"], "run", side_effect=child),
            mock.patch.dict(os.environ, {"OX_F0_DIRTY": "remove", "LLVM_DIRTY": "remove", "CARGO_LLVM_COV_DIRTY": "remove"}),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            yield state


class BackendTests(unittest.TestCase):
    def test_existing_destinations(self):
        collision_cases(self, fixture)

    def test_concurrent_destinations_including_last(self):
        collision_cases(self, fixture, concurrent=True)

    def test_repeat(self):
        repeat_case(self, fixture)

    def test_existing_out_kinds_prevent_reads_reservations_and_child(self):
        for kind in ("file", "directory", "live-link", "dangling-link"):
            with self.subTest(kind=kind), fixture() as state:
                target = state.root / "target"
                if kind == "file":
                    state.out.write_bytes(b"retained OUT")
                elif kind == "directory":
                    state.out.mkdir()
                else:
                    if kind == "live-link":
                        target.mkdir()
                    state.out.symlink_to(target)
                with self.assertRaises(FileExistsError):
                    state.main()
                self.assertEqual(state.effects, [])
                self.assertTrue(all(not path.exists() for path in state.outputs))
                if kind == "file":
                    self.assertEqual(state.out.read_bytes(), b"retained OUT")
                elif kind.endswith("link"):
                    self.assertEqual(state.out.readlink(), target)

    def test_real_time_reserved_descriptor_ignores_replaced_name(self):
        result = time_descriptor_probe()
        self.assertEqual(result["exit"], 0)
        self.assertEqual((result["stdout_hex"], result["stderr_hex"]), ("", ""))
        self.assertEqual(len(result["rss_matches"]), 1)
        self.assertTrue(result["sentinel_unchanged"])
        self.assertTrue(result["reserved_inode_unchanged"])
        self.assertTrue(result["reserved_bytes_match"])

    def test_nominal_contract_at_exact_budgets(self):
        with fixture(values=(50, 50, 100, 100), backend_rss=32768, history_rss=262144) as state:
            state.main()
            result = json.loads(state.outputs[-1].read_bytes())
            self.assertTrue(result["passed"])
            self.assertEqual(result["status"], "CURRENT_BACKEND_HISTORY_REPLAYED")
            self.assertEqual((result["warmups"], result["measured_samples"]), (3, 20))
            self.assertEqual(result["maxima_ms"], dict(zip(METRICS, (50, 50, 100, 100), strict=True)))
            self.assertEqual(len(result["history_runs"]), 3)
            self.assertTrue(result["binaries_pre_post_equal"])
            for index, (record, (command, kwargs)) in enumerate(zip(result["commands"], state.calls, strict=True)):
                self.assertEqual(record["command"], command)
                self.assertEqual(command[:3], ["/usr/bin/time", "-v", "-o"])
                self.assertTrue(command[3].startswith("/proc/self/fd/"))
                self.assertEqual(kwargs["pass_fds"], (int(Path(command[3]).name),))
                self.assertEqual(kwargs["timeout"], 120)
                self.assertEqual(kwargs["env"]["LC_ALL"], "C")
                self.assertFalse(any(k.startswith(("OX_F0_", "LLVM_", "CARGO_LLVM_COV")) for k in kwargs["env"]))
                self.assertEqual(record["time_log"], f"task/verification/{NAMES[index]}-time.log")
                frozen = state.root / "frozen/debug"
                expected_arguments = ([str(frozen / "examples/f0_measure"), str(frozen), str(state.out / "backend")]
                                      if index == 0 else [str(frozen / "examples/history_measure"),
                                          str(state.out / f"history-{index - 1}"), str(frozen / "local-oracle")])
                self.assertEqual(command[4:], expected_arguments)
                execution = json.loads(state.outputs[index * 3 + 2].read_bytes())
                self.assertEqual(execution, record)
            self.assertEqual([r["observations"] for r in result["history_runs"]], [2, 2, 2])
            self.assertEqual([r["before_payload_bytes"] for r in result["history_runs"]], [63869984] * 3)

    def test_each_exceeded_budget_remains_failed_in_receipt(self):
        cases = [{"values": tuple(v + (0.01 if i == index else 0) for i, v in enumerate((50, 50, 100, 100)))} for index in range(4)]
        cases += [{"backend_rss": 32769}, {"history_rss": 262145}]
        for case in cases:
            with self.subTest(case=case), fixture(**case) as state:
                with self.assertRaises(AssertionError):
                    state.main()
                self.assertFalse(json.loads(state.outputs[-1].read_bytes())["passed"])
                self.assertEqual(len(state.calls), 4)

    def test_failures_keep_raw_without_final_success(self):
        for failure in ("exit", "timeout", "rows", "rss-parse", "history"):
            with self.subTest(failure=failure), fixture(failure) as state:
                with self.assertRaises((AssertionError, ValueError, subprocess.TimeoutExpired)):
                    state.main()
                self.assertTrue(state.outputs[0].read_bytes())
                self.assertTrue(state.outputs[1].read_bytes())
                self.assertEqual(state.outputs[-1].read_bytes(), b"")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
