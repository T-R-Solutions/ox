"""Prepare fixed AST material from explicit source inputs without execution."""

import argparse
import hashlib
import json
from pathlib import Path

from method import extract

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'FECHAMENTO-F0-20261201/runner_backend.py'


def prepare_readonly():
    readonly = HERE / 'readonly'
    readonly.mkdir(exist_ok=False)
    files = {
        'source.py.txt': SOURCE.read_bytes(),
        'source-preimage.py.txt': (HERE / 'backend.preimage.py.txt').read_bytes(),
        'method.py': (HERE / 'method.py').read_bytes(),
        'controller.py': (HERE / 'controller.py').read_bytes(),
        'current.py.txt': (HERE / 'current.py.txt').read_bytes(),
        'preimage.py.txt': (HERE / 'preimage.py.txt').read_bytes(),
        'bindings.json': (HERE / 'bindings.json').read_bytes(),
        'coverage-format.json.txt': (HERE / 'coverage-format.json.txt').read_bytes(),
        'METHOD.md': (
            '# Contratos de cobertura\n\n'
            'source.py.txt e source-preimage.py.txt são dados de origem. method.extract\n'
            'recompõe somente reserve_evidence, parse_coverage_json quando presente,\n'
            'run, o corpo init, a chamada final coverage, o loop de exports e as três\n'
            'atribuições de consumo. Nenhum main/summarize inteiro é executado.\n\n'
            'Os bindings e testes r8/r10 permanecem históricos. A alteração de run e\n'
            'reserve_evidence exige estes inputs atuais, sem renovar os pins antigos.\n\n'
            'method.load exige Python -B, fonte com hash vinculado e igualdade de\n'
            'hash/bytes da projeção com AST recomposta. SourceFileLoader carrega\n'
            'apenas current.py.txt ou preimage.py.txt, irmãos fixos de method.py;\n'
            'bindings.json também é irmão fixo. Globals controlados são instalados\n'
            'antes da carga. Leitura dos módulos selados é IO real.\n\n'
            'controller.observe aceita bytes da fonte e payload, exit bruto, perfil\n'
            'coverage/changed, filename, exceção ou bytes de substituição do caminho.\n'
            'O controlador modela files, streams e filhos em memória. Pode-se observar\n'
            'o descritor original separadamente do novo conteúdo do caminho. Não há\n'
            'asserções ou vereditos no controlador. Preimagem não recebe kwargs de\n'
            'validação que sua assinatura não possui; a função extraída é preservada.\n\n'
            'coverage-format.json.txt é somente exemplo de formato UTF8/JSON. Seus\n'
            'paths privados são strings inertes; não devem ser abertos ou seguidos.\n'
            'O consumidor geral precisa data[0].totals objeto; o perfil changed precisa\n'
            'files de objetos com filename identificável e summary objeto no item\n'
            'solicitado. LCOV é outro formato e não passa pelo parser JSON.\n\n'
            'NaN/Infinity/-Infinity são rejeitados como constantes não JSON; strings\n'
            'iguais a esses textos permanecem válidas. O contrato não impõe unicidade\n'
            'geral de chaves ou filenames: chaves repetidas mantêm a última ocorrência\n'
            'de json.loads, e files preserva o primeiro filename solicitado.\n\n'
            'Recibos registram o exit bruto. A conversão histórica de summarize para\n'
            'exit1 após run não zero permanece. Erro de conteúdo é distinto do exit\n'
            'nativo. Simulação não demonstra Cargo, LLVM nativo, Git, GUI, durabilidade\n'
            'ou proteção contra todos os escritores do mesmo UID. O observador pode\n'
            'extrair a fonte e construir seus próprios globals e oráculos.\n'
        ).encode(),
    }
    for name, raw in files.items():
        with (readonly / name).open('xb') as stream:
            stream.write(raw)
    bindings = json.loads(files['bindings.json'])
    variants = {name: dict(record, source='source.py.txt' if name == 'current' else 'source-preimage.py.txt', projection=name + '.py.txt') for name, record in bindings.items()}
    manifest = {'source_origin': str(SOURCE.relative_to(HERE.parents[4])), 'variants': variants, 'files': [
        {'path': name, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)} for name, raw in files.items()
    ]}
    with (readonly / 'material.json').open('x') as stream:
        json.dump(manifest, stream, indent=2)
        stream.write('\n')
    print('Prepared neutral coverage source/projections and controller')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--readonly', action='store_true')
    options = parser.parse_args()
    if options.readonly:
        prepare_readonly()
        return
    variants = {'current': SOURCE.read_bytes(), 'preimage': (HERE / 'backend.preimage.py.txt').read_bytes()}
    bindings = {}
    for variant, raw in variants.items():
        projection = extract(raw).encode()
        with (HERE / (variant + '.py.txt')).open('xb') as stream:
            stream.write(projection)
        bindings[variant] = {'source_sha256': hashlib.sha256(raw).hexdigest(), 'projection_sha256': hashlib.sha256(projection).hexdigest()}
    with (HERE / 'bindings.json').open('x') as stream:
        json.dump(bindings, stream, indent=2)
        stream.write('\n')
    print(json.dumps(bindings, indent=2))


if __name__ == '__main__':
    main()
