"""Correlate a nominal Machete launch and directory switch from a trace transcript."""

import argparse
import json
import re
from pathlib import Path

EVENT = re.compile(r"^(?P<pid>\d+)\s+(?P<call>chdir|execve)\((?P<body>.*)\)\s+= 0$")
ENV_POINTER = re.compile(r"0x[0-9a-f]+ /\* \d+ vars \*/\Z")


def selected_syscall(line):
    return bool(re.search(r"\b(?:execve|chdir)\(", line) or re.search(r"<\.\.\. (execve|chdir) resumed>", line))


def correlate(trace, executable, cwd, argv):
    selected = [line for line in trace.splitlines() if selected_syscall(line)]
    if any("..." in line or "<unfinished" in line or "resumed>" in line for line in selected):
        raise ValueError("Selected syscall text was truncated or interleaved")
    logical_directory = json.dumps(cwd)
    expected_exec = f"{json.dumps(executable)}, {json.dumps(argv)}, "
    launch = []
    switch = []
    for index, line in enumerate(selected):
        event = EVENT.fullmatch(line)
        if event is None:
            continue
        body = event["body"]
        pid = int(event["pid"])
        if event["call"] == "chdir":
            switch.append((index, pid, body, line))
        if event["call"] == "execve" and body.startswith(expected_exec):
            if not ENV_POINTER.fullmatch(body.removeprefix(expected_exec)):
                raise ValueError("Unexpected environmental disclosure or malformed execve")
            launch.append((index,pid,line))
    if len(launch) != 1:
        raise ValueError("Expected a single successful launch with the complete argv")
    launch_index, pid, execve = launch[0]
    preceding = [(body, line) for index, candidate, body, line in switch if index < launch_index and candidate == pid]
    if len(preceding) != 1 or preceding[0][0] != logical_directory:
        raise ValueError("Expected one preceding successful CWD switch in the same process")
    return {
        "pid":pid, "cwd":cwd, "argv":argv,
        "chdir":preceding[0][1], "execve":execve,
    }


def verify_run(evidence, command, process, assessment, initial, final):
    directory = evidence["cwd"]
    if command != {"cwd":directory,"argv_recorded":False} or process.get("cwd") != directory:
        raise ValueError("Native adapter CWD does not match the traced event")
    if process.get("argv_recorded") is not False:
        raise ValueError("Native adapter command record changed schema")
    if process.get("exit_code") != 0 or assessment.get("exit_code") != 0 or assessment.get("state") != "passed":
        raise ValueError("The process or adapter did not pass")
    if initial != final:
        raise ValueError("Input inventory differs")
    return True


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("trace", type=Path)
    cli.add_argument("parameters", type=Path)
    args = cli.parse_args()
    spec = json.loads(args.parameters.read_bytes())
    found = correlate(args.trace.read_text(encoding="utf-8"), spec["executable"], spec["cwd"], spec["argv"])
    print(json.dumps(found))


if __name__ == "__main__":
    main()
