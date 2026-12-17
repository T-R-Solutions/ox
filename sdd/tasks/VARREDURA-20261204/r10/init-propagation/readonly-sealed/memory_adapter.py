"""Caller-selected child responses with files and streams represented in memory.

Projection loading reads the fixed sealed sibling module and its bindings before
the simulation. Modelled files, processes, environment and platform remain private.
Returned data have no expected values, assertions, classifications or verdicts.
"""

import contextlib
import io
import json
import posixpath
import types

from readonly_method import bind


def observe(source, responses):
    files, streams, calls, snapshots = {}, [], [], []

    class Stream(io.BytesIO):
        def __init__(self, name):
            super().__init__()
            self.name = name

        def close(self):
            if not self.closed:
                files[self.name] = self.getvalue()
            super().close()

    class Path:
        def __init__(self, name):
            self.name = str(name)

        def __str__(self):
            return self.name

        def __fspath__(self):
            return self.name

        def __truediv__(self, name):
            return Path(self.name + '/' + name)

        def open(self, mode):
            if mode != 'xb':
                raise ValueError('Only exclusive byte creation is modelled')
            if self.name in files:
                raise FileExistsError(self.name)
            files[self.name] = b''
            stream = Stream(self.name)
            streams.append(stream)
            return stream

        def read_text(self):
            if self.name == '/proc/cpuinfo':
                return 'model name : controlled CPU\n'
            raise ValueError('Unmodelled read')

    def child(command, **kwargs):
        index = len(calls)
        calls.append((command, kwargs))
        kwargs['stdout'].write(('child-' + str(index)).encode() + b'\x00\xff\n')
        response = responses[index]
        if isinstance(response, BaseException):
            raise response
        return types.SimpleNamespace(returncode=response)

    def snapshot(name):
        snapshots.append((name, '/outputs/environment.json' in files))
        path = '/outputs/' + name + '.json'
        if path in files:
            raise FileExistsError(path)
        files[path] = b'{"controlled/source.rs":"snapshot-digest"}\n'

    namespace = dict(
        OUT=Path('/outputs'), APP=Path('/application'), ENV={}, Path=Path,
        os=types.SimpleNamespace(path=types.SimpleNamespace(
            abspath=lambda path: posixpath.normpath(str(path)),
            lexists=lambda path: str(path) in files,
        )),
        subprocess=types.SimpleNamespace(run=child, STDOUT=-2),
        time=types.SimpleNamespace(monotonic=lambda: 1.0),
        platform=types.SimpleNamespace(
            platform=lambda: 'controlled Linux', machine=lambda: 'controlled machine',
        ),
        ExitStack=contextlib.ExitStack, contextmanager=contextlib.contextmanager,
        json=json, snapshot=snapshot, print=lambda *args, **kwargs: None,
    )
    namespace = bind(source, namespace)
    error = None
    try:
        result = namespace['init']()
    except (OSError, SystemExit) as caught:
        error, result = caught, None
    return types.SimpleNamespace(
        namespace=namespace, files=files, streams=streams, calls=calls,
        snapshots=snapshots, result=result, exception=error,
    )
