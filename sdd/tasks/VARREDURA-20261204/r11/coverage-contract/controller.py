"""Observe caller-selected payloads through sealed functions and memory streams.

Loading the fixed projection and bindings is real IO. The subsequent run call
models files and child effects in memory, without assigning expected outcomes.
"""

import contextlib
import io
import json
import posixpath
import types

from method import load


def observe(source, payload, code=0, profile='coverage', filename='controlled.rs', error=None, replace_with=None):
    files, streams, calls, displaced = {}, [], [], []

    class Stream(io.BytesIO):
        def __init__(self, content, mode):
            super().__init__()
            self.content, self.mode = content, mode

        def flush(self):
            self.content['bytes'] = self.getvalue()
            super().flush()

        def read(self, *args):
            if '+' not in self.mode:
                raise io.UnsupportedOperation('not readable')
            return super().read(*args)

        def close(self):
            if not self.closed:
                self.flush()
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

        def __eq__(self, other):
            return isinstance(other, Path) and self.name == other.name

        def open(self, mode):
            if mode not in ('xb', 'x+b'):
                raise ValueError('Unmodelled open mode')
            if self.name in files:
                raise FileExistsError(self.name)
            content = {'bytes': b''}
            files[self.name] = content
            stream = Stream(content, mode)
            streams.append(stream)
            return stream

    def child(command, **kwargs):
        calls.append((command, kwargs))
        kwargs['stdout'].write(payload)
        kwargs['stderr'].write(b'controlled diagnostics\x00\xfe\n')
        if replace_with is not None:
            displaced.append(files['/outputs/data.json'])
            files['/outputs/data.json'] = {'bytes': replace_with}
        if error is not None:
            raise error
        return types.SimpleNamespace(returncode=code)

    namespace = dict(
        OUT=Path('/outputs'), APP=Path('/application'), ENV={},
        os=types.SimpleNamespace(path=types.SimpleNamespace(
            abspath=lambda path: posixpath.normpath(str(path)),
            lexists=lambda path: str(path) in files,
        )), json=json, time=types.SimpleNamespace(monotonic=lambda: 1.0),
        subprocess=types.SimpleNamespace(run=child, STDOUT=-2),
        ExitStack=contextlib.ExitStack, contextmanager=contextlib.contextmanager,
        print=lambda *args, **kwargs: None,
    )
    module = load(source, namespace)
    parameters = module.run.__code__.co_varnames[:module.run.__code__.co_argcount]
    options = dict(json_profile=profile, filename=filename) if 'json_profile' in parameters else {}
    result, failure = None, None
    try:
        result = module.run('collection', ['controlled'], Path('/outputs/data.json'), **options)
    except (ValueError, OSError) as caught:
        failure = caught
    return types.SimpleNamespace(
        files=files, streams=streams, calls=calls, displaced=displaced,
        result=result, exception=failure,
    )
