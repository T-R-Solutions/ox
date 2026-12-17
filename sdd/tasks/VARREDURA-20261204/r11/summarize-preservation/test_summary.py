"""Test summary receipts with real private files and only modeled children."""

import ast
import contextlib
import csv
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from method import load

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "FECHAMENTO-F0-20261201/runner_backend.py"
PRECEDE = HERE / "backend.preimage.py.txt"
SCRATCH = HERE.parents[4] / ".local/tasks/VARREDURA-20261204/recovery-r4"
USE_PREIMAGE = os.environ.get("OX_SUMMARY_PREIMAGE") == "1"
OUTPUTS = ("f0_measure.after.diff", "backend-summary.json")
SENTINEL = b"original evidence must survive\n"
CHANGED = "crates/ox-ui/examples/f0_measure.rs"
DIFF = "@@ -19,0 +20,2 @@\n+fixture\n+second\n"


class SummaryTests(unittest.TestCase):
    def setUp(self):
        lease = tempfile.TemporaryDirectory(prefix="ox-summary-contract-", dir=SCRATCH)
        self.addCleanup(lease.cleanup)
        self.root = Path(lease.name)

    def fixture(self, label, source=SOURCE, failure=None):
        root = self.root / label
        app = root / "application"
        out = root / "evidence"
        out.mkdir(parents=True)
        events = []

        def put(name, data):
            (out / name).write_text(data, encoding="utf-8")

        def run(name, cmd, destination, json_profile=None, filename=None):
            events.append(("export", name, cmd, destination.name, json_profile, filename))
            if failure == name:
                return 7
            if json_profile == "changed":
                put(destination.name, json.dumps({"data":[{"files":[{"filename":filename,"summary":{"lines":2}}]}]}))
            else:
                put(destination.name, f"SF:{app / CHANGED}\nDA:20,1\nDA:21,0\nend_of_record\n")
            return 0

        def snapshot(name):
            events.append(("snapshot", name))
            if failure == "snapshot":
                raise OSError("snapshot failed")
            put(name + ".json", '{"input.rs":"observed"}')

        def diff_child(command, **kwargs):
            events.append(("diff", command, kwargs))
            if failure == "diff":
                raise OSError("modeled diff failed")
            return DIFF

        put("coverage-environment-retry.json", json.dumps({
            "CARGO_LLVM_COV_TARGET_DIR":str(root / "target"), "LLVM_COV":"/fixture/llvm-cov",
        }))
        put("sources-before.json", '{"input.rs":"observed"}')
        put("backend-measure.log", "iteration,task_ms\n1,10.5\n" if failure != "metrics" else "iteration,task_ms\n")
        for name in ("backend-time.log", "history-0-time.log", "history-1-time.log", "history-2-time.log"):
            put(name, "Maximum resident set size (kbytes): 1234\n")
        put("coverage.json", '{"data":[{"totals":{"lines":{"covered":2}}}]}\n' if failure != "coverage-json" else "invalid\n")
        ns = dict(ROOT=root, APP=app, OUT=out, ENV={}, Path=Path, sys=sys, os=os, json=json,
                  csv=csv, re=re, hashlib=hashlib, ExitStack=contextlib.ExitStack,
                  contextmanager=contextlib.contextmanager, subprocess=types.SimpleNamespace(check_output=diff_child))
        module = load(source.read_bytes(), ns)
        module.run = run
        module.snapshot = snapshot
        return module, out, events

    def test_success_keeps_receipt_bytes_and_consumer_order(self):
        module, out, events = self.fixture("positive")
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            module.summarize()
        current = {name:(out/name).read_bytes() for name in OUTPUTS}
        self.assertEqual(current[OUTPUTS[0]], DIFF.encode())
        self.assertEqual(json.loads(current[OUTPUTS[1]])["added_lines"], {
            "total":2, "executable":2, "covered":1, "uncovered":[21], "not_mapped":[],
        })
        self.assertEqual([event[0] for event in events], ["export","export","snapshot","diff"])
        self.assertEqual(list(events[-1][1]), ["/usr/bin/git","diff","--unified=0","--","application/"+CHANGED])
        self.assertEqual(events[-1][2], {"cwd":module.ROOT,"text":True})
        for name in OUTPUTS:
            (out/name).rename(self.root/name)
        preceding = load(PRECEDE.read_bytes(), vars(module))
        preceding.run = module.run
        preceding.snapshot = module.snapshot
        with contextlib.redirect_stdout(io.StringIO()) as previously_printed:
            preceding.summarize()
        self.assertEqual({name:(out/name).read_bytes() for name in OUTPUTS}, current)
        self.assertEqual(printed.getvalue(), previously_printed.getvalue())
        self.assertEqual(events[:4],events[4:])

    def test_initial_receipts_survive_before_any_effect(self):
        source = PRECEDE if USE_PREIMAGE else SOURCE
        for n,name in enumerate(OUTPUTS):
            for kind in ("file","directory","valid-link","dangling"):
                with self.subTest(name=name, kind=kind):
                    module,out,events=self.fixture(f"prior-{n}-{kind}",source)
                    target=out/name
                    external=self.root/f"external-{n}-{kind}"
                    if kind=="file":
                        target.write_bytes(SENTINEL)
                    elif kind=="directory":
                        target.mkdir()
                    elif kind=="valid-link":
                        external.write_bytes(SENTINEL)
                        target.symlink_to(external)
                    else:
                        target.symlink_to(external)
                    with self.assertRaises(OSError) as outcome:
                        module.summarize()
                    self.assertIsInstance(outcome.exception, FileExistsError)
                    self.assertEqual(events,[])
                    self.assertFalse(any(os.path.lexists(out/other) for other in OUTPUTS if other!=name))
                    if kind in {"file","valid-link"}:
                        self.assertEqual(target.read_bytes(),SENTINEL)
                    elif kind=="directory":
                        self.assertTrue(target.is_dir())
                    else:
                        self.assertTrue(target.is_symlink())
                        self.assertFalse(external.exists())

    def test_reservation_loses_a_race_without_starting_children(self):
        source = PRECEDE if USE_PREIMAGE else SOURCE
        for index,name in enumerate(OUTPUTS):
            with self.subTest(name=name):
                module,out,events=self.fixture(f"race-{index}",source)
                original_open=Path.open
                handles=[]
                target=out/name

                def race(path, mode="r", *args, target=target, handles=handles, original_open=original_open, **kwargs):
                    if path==target and mode=="xb":
                        with original_open(path,"xb") as other:
                            other.write(SENTINEL)
                    handle=original_open(path,mode,*args,**kwargs)
                    if mode=="xb":
                        handles.append(handle)
                    return handle

                with mock.patch.object(Path,"open",race),self.assertRaises(FileExistsError):
                    module.summarize()
                self.assertEqual(events,[])
                self.assertEqual(target.read_bytes(),SENTINEL)
                self.assertEqual(len(handles),index)
                self.assertTrue(all(handle.closed for handle in handles))
                for early in OUTPUTS[:index]:
                    self.assertEqual((out/early).read_bytes(),b"")

    def test_failures_keep_own_outputs_and_existing_exit_conversion(self):
        failures = (
            ("coverage-changed-text",SystemExit,1),
            ("coverage-changed-lcov",SystemExit,2),
            ("snapshot",OSError,3),
            ("coverage-json",ValueError,3),
            ("diff",OSError,4),
            ("metrics",IndexError,4),
        )
        for failure,error,count in failures:
            with self.subTest(failure=failure):
                module,out,events=self.fixture(f"fail-{failure}",failure=failure)
                with contextlib.redirect_stdout(io.StringIO()) as stdout,self.assertRaises(error) as result:
                    module.summarize()
                if error is SystemExit:
                    self.assertEqual(result.exception.code,1)
                self.assertEqual(len(events),count)
                self.assertEqual(stdout.getvalue(),"")
                expected = DIFF.encode() if failure=="metrics" else b""
                self.assertEqual((out/OUTPUTS[0]).read_bytes(),expected)
                self.assertEqual((out/OUTPUTS[1]).read_bytes(),b"")
                with self.assertRaises(FileExistsError):
                    module.summarize()
                self.assertEqual(len(events),count)

    def test_earlier_coverage_and_init_definitions_unchanged(self):
        def function_hashes(data):
            return {n.name:ast.dump(n) for n in ast.parse(data).body if isinstance(n,ast.FunctionDef)}
        previous=function_hashes(PRECEDE.read_bytes())
        current=function_hashes(SOURCE.read_bytes())
        self.assertEqual(set(current)-set(previous),{"summarize","_summarize"})
        for name in set(previous)-{"main"}:
            self.assertEqual(current[name],previous[name])


if __name__ == "__main__":
    unittest.main(verbosity=2)
