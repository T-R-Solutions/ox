"""Observe the summarize reservation wrapper without running input consumers or children."""

import contextlib
import io
import json
import posixpath
import types
from pathlib import Path
from unittest import mock

from method import load


class UnreservedRead(RuntimeError):
    pass


def observe_summary(source, existing=None, competing=None, fail_after_diff=False):
    paths = {
        "diff": "f0_measure.after.diff",
        "summary": "backend-summary.json",
    }
    owned, streams, entries = {}, [], []
    prior = {} if existing is None else {paths[existing]: b"existing"}
    out = Path("/synthetic-output")
    transcript = io.StringIO()

    class Buffer(io.BytesIO):
        def __init__(self, target):
            super().__init__()
            self.target = target

        def close(self):
            if not self.closed:
                owned[self.target] = self.getvalue()
            super().close()

    def reserve(path, mode):
        if mode != "xb":
            raise ValueError("Expected exclusive binary reservation")
        if competing is not None and path.name == paths[competing]:
            prior[path.name] = b"competing"
        if path.name in prior:
            raise FileExistsError(path)
        buffer = Buffer(path.name)
        streams.append(buffer)
        return buffer

    def forbidden_read(path, *args, **kwargs):
        raise UnreservedRead(path.name)

    def body(diff_output, summary_output):
        entries.append((diff_output.target, summary_output.target))
        diff_output.write(b"diff\n")
        if fail_after_diff:
            raise OSError("modeled body failure")
        summary_output.write(b"summary\n")
        return {"fixture": "summary"}

    fs = types.SimpleNamespace(path=types.SimpleNamespace(
        abspath=posixpath.abspath, lexists=lambda path: path.name in prior,
    ))
    created = load(source, dict(OUT=out, os=fs, json=json, ExitStack=contextlib.ExitStack,
                                contextmanager=contextlib.contextmanager))
    created._summarize = body
    try:
        with mock.patch.multiple(Path, open=reserve, read_text=forbidden_read), contextlib.redirect_stdout(transcript):
            created.summarize()
    except (OSError, UnreservedRead) as error:
        state = type(error).__name__
    else:
        state = "returned"
    return {
        "state": state, "entries": entries, "prior": prior, "owned": owned,
        "closed": all(stream.closed for stream in streams), "stdout": transcript.getvalue(),
    }
