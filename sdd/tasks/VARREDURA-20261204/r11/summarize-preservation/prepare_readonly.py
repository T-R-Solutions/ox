"""Stage current summary and coverage projections as neutral, inspectable inputs."""

import hashlib
import json
import tempfile
from pathlib import Path

from method import extract

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CURRENT = HERE.parents[2] / "FECHAMENTO-F0-20261201/runner_backend.py"
STAGING = ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    directory = Path(tempfile.mkdtemp(prefix="readonly-summary-r11-", dir=STAGING))
    files = {name:(HERE/name).read_bytes() for name in (
        "bindings.json", "controller.py", "coverage-format.json.txt", "current.py.txt", "method.py",
        "preimage.py.txt", "readonly_summary.py",
    )}
    files["source.py.txt"] = CURRENT.read_bytes()
    files["source-preimage.py.txt"] = (HERE/"backend.preimage.py.txt").read_bytes()
    pins = json.loads(files["bindings.json"])
    for label, key in (("current","source.py.txt"),("preimage","source-preimage.py.txt")):
        projection = files[label+".py.txt"]
        if sha(files[key]) != pins[label]["source_sha256"] or sha(projection) != pins[label]["projection_sha256"]:
            raise ValueError("Source or projection changed")
        if extract(files[key]).encode() != projection:
            raise ValueError("Cannot rederive exact source projection")
    for name,data in files.items():
        with (directory/name).open("xb") as stream:
            stream.write(data)
    manifest = {
        "variants": {
            label:{**pins[label],"source":src,"projection":label+".py.txt"}
            for label,src in (("current","source.py.txt"),("preimage","source-preimage.py.txt"))
        },
        "files":[{"path":name,"sha256":sha(data),"bytes":len(data)} for name,data in sorted(files.items())],
        "methods":{
            "coverage":"controller.observe validates caller-selected JSON in memory using only bound functions.",
            "summary":"readonly_summary.observe_summary models prior files, exclusive reservation races, writable handles and failure before the second write.",
        },
        "limits":"No historical main, child process, Git repository, or capture destination is opened. Simulated effects do not establish native concurrency, durability, or completion of the entire historical operation.",
    }
    with (directory/"manifest.json").open("x",encoding="utf-8") as stream:
        json.dump(manifest,stream,indent=2)
        stream.write("\n")
    print(directory)


if __name__ == "__main__":
    main()
