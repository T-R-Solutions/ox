"""Model only publication and collision behavior of the selected finalize definitions."""

import io
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import current_producer
import preceding_producer

NAMES = (
    "canonical-binding.json",
    "frozen-postcheck.json",
    "runtime-compositor.diff",
    "union-compositor-final.diff",
    "impact.json",
    "test-instrumentation.json",
)


class UnreservedRead(RuntimeError):
    pass


def exercise(which, target=None, stage=None, kind="file", invalid_parent=False):
    producer = {"current": current_producer, "preceding": preceding_producer}[which]
    base = Path("/fixture")
    task = base / "task"
    output = task / "r3/candidate"
    reservations, handles, entry = [], [], []
    existing = {target} if stage == "prior" else set()

    def is_symlink(path):
        if invalid_parent and path.name == "backend-history":
            return True
        return path.name in existing and kind == "symlink"

    def exists(path):
        return path.name in existing and kind != "symlink"

    def open_output(path, mode, encoding):
        if (mode, encoding) != ("x", "utf-8"):
            raise ValueError("Output access was not exclusive and explicit UTF-8")
        if path.name == target and stage == "reserve":
            existing.add(target)
            raise FileExistsError(path)
        reservations.append(path.name)
        result = io.StringIO()
        handles.append(result)
        return result

    def block_read(path, *args, **kwargs):
        raise UnreservedRead(path.name)

    def reached(streams):
        entry.append(tuple(streams))
        for stream in streams.values():
            stream.write("owned\n")

    bindings = {"OUT": output, "TASK": task, "write_results": reached}
    events = io.StringIO()
    try:
        with (
            mock.patch.multiple(producer, create=True, **bindings),
            mock.patch.multiple(
                Path,
                is_symlink=is_symlink,
                exists=exists,
                is_dir=lambda _: True,
                open=open_output,
                read_text=block_read,
                read_bytes=block_read,
            ),
            redirect_stdout(events),
        ):
            producer.main()
    except (FileExistsError, UnreservedRead, ValueError) as error:
        state = type(error).__name__
    else:
        state = "returned"
    return {
        "state": state,
        "reservations": reservations,
        "closed": all(handle.closed for handle in handles),
        "entered": entry,
        "existing": sorted(existing),
        "stdout": events.getvalue(),
    }


def compare(before, after):
    return current_producer.runtime_compositor_diff(before, after)
