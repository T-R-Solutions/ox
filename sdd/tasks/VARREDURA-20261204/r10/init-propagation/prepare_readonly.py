"""Prepare only fixed task-owned projection material; never load backend main."""

import hashlib
import json
from pathlib import Path

from readonly_method import extract

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'FECHAMENTO-F0-20261201/runner_backend.py'
BACKEND_SHA256 = '3d19b42ae6a24a2924ffa8d7355ce1e0e8ca4e1a38741f566e3f162e8e98d2a4'


def main():
    source = SOURCE.read_bytes()
    if hashlib.sha256(source).hexdigest() != BACKEND_SHA256:
        raise ValueError('Backend input changed')
    bindings = json.loads((HERE / 'projection-bindings.json').read_bytes())
    sources = {'current': source, 'preimage': (HERE / 'runner_backend.preimage.py.txt').read_bytes()}
    for name, raw in sources.items():
        if hashlib.sha256(raw).hexdigest() != bindings[name]['source_sha256']:
            raise ValueError('Source input differs from binding')
        projection = extract(raw).encode()
        if hashlib.sha256(projection).hexdigest() != bindings[name]['projection_sha256']:
            raise ValueError('Projection input differs from binding')
    readonly = HERE / 'readonly-sealed'
    readonly.mkdir(exist_ok=False)
    contents = {
        'backend-source.py.txt': source,
        'backend-preimage.py.txt': sources['preimage'],
        'init-extract.py.txt': extract(source).encode(),
        'init-current.py.txt': (HERE / 'init-current.py.txt').read_bytes(),
        'init-preimage.py.txt': (HERE / 'init-preimage.py.txt').read_bytes(),
        'projection-bindings.json': (HERE / 'projection-bindings.json').read_bytes(),
        'readonly_method.py': (HERE / 'readonly_method.py').read_bytes(),
        'memory_adapter.py': (HERE / 'memory_adapter.py').read_bytes(),
        'METHOD.md': (
            '# Método de observação\n\n'
            'As fontes atual e original são dados, nunca módulos importados. extract(source)\n'
            'recompõe somente reserve_evidence, run e o corpo init por AST. O observador\n'
            'pode comparar esses bytes com as duas projeções fixas e seus hashes.\n\n'
            'load/bind exigem Python -B, conferem hash da fonte, hash da projeção e\n'
            'igualdade byte a byte com a extração AST recomputada. SourceFileLoader\n'
            'carrega somente init-current.py.txt ou init-preimage.py.txt, nomes fixos\n'
            'relativos ao diretório deste método; os globals controlados são instalados\n'
            'antes da carga. A leitura dos módulos selados e do manifesto é IO real.\n'
            'A carga define funções; não executa init ou o módulo histórico inteiro.\n\n'
            'memory_adapter.observe(source, responses) carrega a projeção qualificada\n'
            'antes de simular init com respostas inteiras ou OSError fornecidos pelo\n'
            'observador. Destinos, reservas, streams, snapshot, filhos, CPU e ambiente\n'
            'são representados em memória; não há IO real durante a execução do ramo.\n'
            'O retorno contém bytes, chamadas, streams, snapshot, resultado e exceção\n'
            'capturada (OSError ou SystemExit). Outras exceções escapam do adaptador.\n'
            'Para repetir sobre o mesmo estado, chamar state.namespace["init"]().\n\n'
            'O observador deve examinar o modelo e pode construir seus próprios globals.\n'
            'Não há asserções ou vereditos nos métodos. Hashes não autenticam origem\n'
            'externa. Simulação não comprova processos nativos, sinais físicos,\n'
            'durabilidade, concorrência entre UIDs, Cargo, Rustfmt ou GUI.\n'
        ).encode(),
    }
    for name, raw in contents.items():
        path = readonly / name
        with path.open('xb') as stream:
            stream.write(raw)
    manifest = {
        'source_origin': str(SOURCE.relative_to(HERE.parents[4])),
        'source_sha256': BACKEND_SHA256,
        'selection': ['reserve_evidence', 'run', 'main: init branch body'],
        'files': [{'path': name, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)} for name, raw in contents.items()],
    }
    with (readonly / 'material.json').open('x') as stream:
        json.dump(manifest, stream, indent=2)
        stream.write('\n')
    print('Prepared fixed current/preimage projections and neutral sibling material')


if __name__ == '__main__':
    main()
