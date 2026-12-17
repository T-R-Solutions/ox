"""Produce the initial reader documents from explicit, positively identified text."""

import argparse
import hashlib
import json
import re
from pathlib import Path

TASK = "sdd/tasks/VARREDURA-20261204.md"
WORKFLOW = "sdd/workflow.md"
RULES = "sdd/constitution.md"
REQUEST = """
> Corrija tudo
> A varredura completa segue incompleta. O Bandit caiu de 2.099 para 485 ocorrências, sendo 279 médias e 206 baixas, sem alertas de gravidade alta. Os casos restantes envolvem caminhos temporários e subprocessos dos ensaios históricos e precisam de revisão nos ambientes correspondentes. Algumas verificações de governança também dependem de material protegido ou indisponível. A execução completa publicada terminou com código 2 após detectar alterações na árvore durante a coleta, e a validação independente ficou pendente.
>
> Registro da varredura · Resultados das verificações focadas
> Termine quando estiver tudo 100% corrigido e verificado

> Mas segundo as regras, o agent responsável pela validação, ao encontrar erros, deve retornar o fluxo para o ínico, refazer todo fluxo, e então analisar ao fim de novo. E caso ainda encontre erros, novamente enviar ao início do fluxo (análise -> planejamento...) até que esteja 100% concluído. Essa regra é imutável e deve sempre ser obedecida

> a task foi interrompida, continue de onde parou
""".strip()
CLARIFICATIONS = """
O usuário autorizou somente o download público do arquivo iced_tiny_skia 0.14.0 e a
conferência de SHA-256 com o registro preservado para revalidar os 12 blobs.
Solicitou consultar a documentação do Ox e do repositório da Toolbox para explicar
a origem dos relatórios. As linhas citadas acima descrevem o pedido entregue e os
resultados nele referidos. Os resultados atuais dependem das observações próprias.
""".strip()
AC_MARK = re.compile(r"^- (AC-(?:0[1-9]|1[0-2])):", re.MULTILINE)
RULE_LABELS = ("POL-05", "POL-06", "POL-08", "POL-10", "POL-11", "RQ-01", "RQ-02", "RQ-03", "GOV-05", "GOV-09")


def pin(data):
    return hashlib.sha256(data).hexdigest()


def read(repo, name):
    path = repo / name
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"Source requires a regular nominal file: {name}")
    return path.read_bytes().decode("utf-8")


def section(text, title, stop):
    lines = text.splitlines()
    if lines.count(title) != 1 or lines.count(stop) != 1:
        raise ValueError(f"Cannot identify named section: {title}")
    first = lines.index(title) + 1
    last = lines.index(stop)
    if last < first:
        raise ValueError(f"Sections out of order: {title}")
    final = "\n".join(lines[first:last]).strip()
    if not final:
        raise ValueError(f"Empty or out-of-order section: {title}")
    return final


def original_request(task):
    initial = section(task, "## 1. Prompt", "## 2. Esclarecimentos")
    lines = initial.splitlines()
    start = next(index for index, line in enumerate(lines) if line == "Pedido original (literal):")
    tail = lines[start + 2:]
    quote = []
    for line in tail:
        if not line.startswith(">"):
            break
        quote.append(line)
    if len(quote) != 3:
        raise ValueError("The original request no longer matches the identified quote")
    return "\n".join(quote)


def criteria(task):
    items = {}
    for row in task.splitlines():
        match = AC_MARK.match(row)
        if not match or " | método:" not in row or " | esperado:" not in row:
            continue
        key = match[1]
        if key in items:
            raise ValueError(f"Duplicate criterion: {key}")
        items[key] = row
    ordered = [f"AC-{n:02d}" for n in range(1,13)]
    if set(items) != set(ordered):
        raise ValueError("The twelve current criteria are required")
    return [items[key] for key in ordered]


def policy_blocks(text):
    identified = {}
    lines = text.splitlines()
    for position,line in enumerate(lines):
        for code in RULE_LABELS:
            if not line.startswith((f"- {code}:", f"- {code} (imutável):")):
                continue
            if code in identified:
                raise ValueError(f"Duplicate policy: {code}")
            rest = [line]
            for continuation in lines[position+1:]:
                if not continuation.startswith("  "):
                    break
                rest.append(continuation)
            identified[code] = "\n".join(rest)
    if set(identified) != set(RULE_LABELS):
        raise ValueError("Required policy blocks are missing")
    protected = identified["POL-11"]
    begin = " O kit é mantido e operado "
    end = " O executor recebe só o parecer publicado pelo SDD."
    if protected.count(begin)!=1 or protected.count(end)!=1:
        raise ValueError("Cannot delimit the administrative designation")
    main,_,tail = protected.partition(begin)
    _,marker,appendices = tail.partition(end)
    identified["POL-11"] = main + marker + appendices
    return [identified[name] for name in RULE_LABELS]


def build(repo):
    task = read(repo, TASK)
    workflow = read(repo, WORKFLOW)
    constitution = read(repo, RULES)
    contract = section(workflow, "### Papel verificador", "### Papel revisor visual")
    process = section(workflow, "### Coordenação da validação", "### Papel orquestrador")
    request_parts = [original_request(task), REQUEST, CLARIFICATIONS]
    record = {
        "request.md": ("Pedido recebido",request_parts,(
            (TASK,"Pedido original (literal)","excerpt"),
            ("pedido atual","Trechos diretos do pedido e do ciclo de correção","literal"),
            ("pedido atual","Autorização e esclarecimento de origem","summary"),
        )),
        "criteria.md": ("Critérios de aceitação",criteria(task),(
            (TASK,"Doze definições de critérios com método e esperado, em ordem","excerpt"),
        )),
        "contract.md": ("Contrato da validação independente",[contract],(
            (WORKFLOW,"Papel verificador","excerpt"),
        )),
        "rules.md": ("Regras aplicáveis",policy_blocks(constitution),(
            (RULES,"POL-05/06/08/10/11, RQ-01/02/03 e GOV-05/09. A designação administrativa em POL-11 foi omitida do recorte.","excerpt"),
        )),
        "coordination-contract.md": ("Ciclo de validação",[process],(
            (WORKFLOW,"Coordenação da validação","excerpt"),
        )),
    }
    files = {}
    provenance = []
    for name,(title,parts,origins) in record.items():
        content = "\n\n".join(parts)
        document = f"# {title}\n\n{content}\n".encode()
        files[name] = document
        sources = []
        bodies = parts if len(origins) == len(parts) else [content]
        for (source,selection,form),body in zip(origins,bodies,strict=True):
            sources.append({"source":source,"selection":selection,"form":form,"excerpt_sha256":pin(body.encode())})
        provenance.append({"document":name,"sha256":pin(document),"origins":sources})
    files["bootstrap-origins.json"] = (json.dumps(
        {"schema":1,"documents":provenance},ensure_ascii=False,indent=2
    ) + "\n").encode()
    return files


def check(expected, delivered):
    if delivered.keys() != expected.keys():
        raise ValueError("Bootstrap document set differs")
    if any(delivered[name] != data for name,data in expected.items()):
        raise ValueError("Bootstrap document or declared origin differs from its rederived bytes")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--check",action="store_true")
    contract=cli.parse_args()
    sources=build(contract.root.resolve(strict=True))
    if contract.check:
        paths = {entry.name: entry for entry in contract.output.iterdir()}
        if paths.keys() != sources.keys() or any(path.is_symlink() or not path.is_file() for path in paths.values()):
            raise ValueError("Only the fixed regular bootstrap files are expected")
        delivered = {name: path.read_bytes() for name,path in paths.items()}
        check(sources,delivered)
    else:
        contract.output.mkdir()
        for name,data in sources.items():
            with (contract.output/name).open("xb") as stream:
                stream.write(data)
    print(json.dumps({"documents":len(sources),"criteria":12}))


if __name__ == "__main__":
    main()
