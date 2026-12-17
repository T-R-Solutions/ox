//! Classifica, um a um, os achados nativos do Bandit da execução `ox-run-45Xv7TUa`.
//!
//! Uso: `bandit_classes <achados.tsv> <raiz>`; cada linha de entrada é
//! `regra<TAB>arquivo<TAB>primeira linha<TAB>última linha`, extraída por `jq` do relatório
//! nativo. A saída repete cada achado com a classe. Regra léxica e conservadora: basta o arquivo
//! escrever ou executar algo para o caminho fixo não contar como leitura. Achado sem regra
//! aplicável fica `SEM-CLASSE` e faz o processo sair com 1. Só lê; nenhum achado é suprimido aqui.
#![forbid(unsafe_code)]

use std::collections::BTreeMap;
use std::process::ExitCode;

/// Operações que criam, alteram, executam ou entregam algo a um processo filho.
const SINKS: &[&str] = &[
    ".mkdir(", ".write_text(", ".write_bytes(", ".touch(", ".symlink_to(", ".hardlink_to(",
    ".rename(", ".replace(", ".unlink(", ".rmdir(", ".chmod(", "rmtree(", "copytree(", "copy(",
    "copy2(", "copyfile(", "extractall(", "makedirs(", ".open(\"w", ".open(\"x", ".open(\"a",
    ".open('w", ".open('x", ".open('a", ", \"w", ", \"x", ", 'w", ", 'x", "cwd=", "env=",
    "CARGO_TARGET_DIR", "CARGO_HOME", "TMPDIR", "subprocess.", "run(",
    ".write(", "Popen(", "os.system(", "os.exec", "exec(", "mkstemp(", "open(mode", "runpy",
];

/// Junta linhas físicas enquanto houver parêntese, colchete, chave ou aspas triplas abertas.
fn statements(source: &str) -> Vec<(usize, usize, String)> {
    let (mut out, mut text, mut first, mut depth) = (Vec::new(), String::new(), 1, 0_i32);
    let mut quote: Option<String> = None;
    for (index, line) in source.lines().enumerate() {
        if text.is_empty() {
            first = index + 1;
        }
        text.push_str(line);
        text.push(' ');
        let chars: Vec<char> = line.chars().collect();
        let mut at = 0;
        while at < chars.len() {
            let c = chars[at];
            let triple = matches!(c, '"' | '\'') && chars[at..].iter().take(3).filter(|x| **x == c).count() == 3;
            match &quote {
                Some(_) if c == '\\' => at += 1,
                Some(q) if q.len() == 3 && triple && q.starts_with(c) => {
                    quote = None;
                    at += 2;
                }
                Some(q) if q.len() == 1 && q.starts_with(c) => quote = None,
                Some(_) => {}
                None => match c {
                    '#' => break,
                    '"' | '\'' if triple => {
                        quote = Some(c.to_string().repeat(3));
                        at += 2;
                    }
                    '"' | '\'' => quote = Some(c.to_string()),
                    '(' | '[' | '{' => depth += 1,
                    ')' | ']' | '}' => depth -= 1,
                    _ => {}
                },
            }
            at += 1;
        }
        if quote.as_ref().is_some_and(|q| q.len() == 1) {
            quote = None;
        }
        if depth <= 0 && quote.is_none() {
            out.push((first, index + 1, std::mem::take(&mut text)));
            depth = 0;
        }
    }
    if !text.is_empty() {
        out.push((first, source.lines().count(), text));
    }
    out
}

/// O arquivo inteiro está livre de escrita e de processo filho? Sem análise de fluxo, só isso
/// autoriza a classe de leitura: dicionários, funções e laços escapariam a um rastreio léxico.
fn only_reads(all: &[(usize, usize, String)]) -> bool {
    all.iter().all(|(_, _, statement)| !SINKS.iter().any(|sink| statement.contains(sink)))
}

fn temporary_path(all: &[(usize, usize, String)], own: &str, line: &str) -> &'static str {
    let only_root = !line.contains("/tmp/") && !line.contains("/tmp\") /");
    let compares = ["==", "!=", "is_relative_to(", "relative_to(", "startswith(", ".count(",
        "assertEqual(", "lstat()"];
    let opens = ["read(", "read_bytes(", "read_text(", "sha(", "open(", ".write"];
    if own.contains("mkdtemp(") || own.contains("TemporaryDirectory(") {
        "T1-API-SEGURA"
    } else if only_root && (line.contains("TMPDIR") || line.contains("GIT_CEILING_DIRECTORIES")) {
        "T3-AMBIENTE-DO-FILHO"
    } else if !only_root && line.contains("binary") {
        "T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO" // exige o caminho do binário que o script executa
    } else if only_root
        || (compares.iter().any(|c| line.contains(c)) && !opens.iter().any(|o| own.contains(o)))
    {
        "T2-COMPARACAO"
    } else if only_reads(all) {
        "T4-NOME-PREVISIVEL-LEITURA"
    } else {
        "T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO"
    }
}

fn call(all: &[(usize, usize, String)], own: &str) -> &'static str {
    let flat: String = own.split_whitespace().collect::<Vec<_>>().join(" ");
    let argument = ["run(", "Popen(", "check_output("]
        .iter()
        .filter_map(|call| flat.split_once(call))
        .map(|(_, rest)| rest.trim_start())
        .next()
        .unwrap_or("");
    if flat.contains("shell=") {
        "SEM-CLASSE"
    } else if argument.starts_with("[\"/bin/bash\", \"-c\", ") || argument.starts_with("['/bin/bash', '-c', ") {
        let program = argument.splitn(3, ", ").nth(2).unwrap_or("");
        let name: String = program.chars().take_while(|c| c.is_alphanumeric() || *c == '_').collect();
        let constant = !name.is_empty() && program[name.len()..].starts_with([',', ']']);
        if constant { "S3-BASH-PROGRAMA-CONSTANTE" } else { "SEM-CLASSE" }
    } else if argument.starts_with('[') {
        "S1-ARGV-LITERAL"
    } else if all.iter().any(|(_, _, s)| s.contains("bash\", \"-c\"") || s.contains("bash', '-c'")) {
        "S5-BASH-EM-LISTA-VARIAVEL"
    } else if argument.starts_with(|c: char| c.is_alphabetic()) {
        "S2-ARGV-LISTA-SEM-SHELL"
    } else {
        "SEM-CLASSE"
    }
}

fn classify(rule: &str, all: &[(usize, usize, String)], own: &str, line: &str) -> &'static str {
    match rule {
        "B108" => temporary_path(all, own, line),
        "B603" => call(all, own),
        "B607" if own.contains("[\"git\", ") => "S4-GIT-PELO-PATH",
        "B404" if line.trim() == "import subprocess" => "S0-IMPORT",
        "B102" if line.contains("exec(compile(") => "X1-EXEC-DE-FONTE-DO-REPOSITORIO",
        "B112" if line.contains("except FileNotFoundError") || line.contains("except (OSError, ValueError)") => {
            "X2-CONTINUE-EM-EXCECAO-TIPADA"
        }
        "B324" if line.contains("Git object id") => "X3-SHA1-DE-OBJETO-GIT",
        "B101" if line.contains("assert s.count(old) == 1") => "X4-ASSERT-EM-FERRAMENTA-SUBSTITUIDA",
        _ => "SEM-CLASSE",
    }
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [list, root] = args.as_slice() else {
        eprintln!("uso: bandit_classes <achados.tsv> <raiz>");
        return ExitCode::from(2);
    };
    let rows = std::fs::read_to_string(list).expect("lista de achados");
    let mut cache = BTreeMap::new();
    let mut unclassified = 0;
    println!("regra\tarquivo\tlinha\tclasse");
    for row in rows.lines() {
        let fields: Vec<&str> = row.split('\t').collect();
        let [rule, file, first, _] = fields.as_slice() else { panic!("linha inválida: {row}") };
        let (lines, all) = cache.entry((*file).to_owned()).or_insert_with(|| {
            let text = std::fs::read_to_string(format!("{root}/{file}")).expect("fonte");
            (text.lines().map(str::to_owned).collect::<Vec<_>>(), statements(&text))
        });
        let number: usize = first.parse().expect("número de linha");
        let own = &all.iter().find(|(a, b, _)| (*a..=*b).contains(&number)).expect("instrução").2;
        let class = classify(rule, all, own, &lines[number - 1]);
        unclassified += usize::from(class == "SEM-CLASSE");
        println!("{rule}\t{file}\t{number}\t{class}");
    }
    eprintln!("achados: {}; sem classe: {unclassified}", rows.lines().count());
    ExitCode::from(u8::from(unclassified > 0))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn class(rule: &str, source: &str, number: usize) -> &'static str {
        let all = statements(source);
        let own = &all.iter().find(|(a, b, _)| (*a..=*b).contains(&number)).unwrap().2;
        classify(rule, &all, own, source.lines().nth(number - 1).unwrap())
    }

    #[test]
    fn so_arquivo_sem_escrita_nem_filho_e_leitura() {
        let path = "P = Path(\"/tmp/x-1/a\")\n";
        let cases = [
            ("print(P.read_text())\n", "T4-NOME-PREVISIVEL-LEITURA"),
            ("edits = {P: 1}\nfor p in edits:\n    p.write_text(\"\")\n", "T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO"),
            ("subprocess.run([str(P)])\n", "T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO"),
        ];
        for (rest, expected) in cases {
            assert_eq!(class("B108", &format!("{path}{rest}"), 1), expected);
        }
    }

    #[test]
    fn tmpdir_fixo_e_comparacao_que_le_nao_sao_menores() {
        assert_eq!(class("B108", "env.update(TMPDIR=\"/tmp/x-1\")\n", 1), "T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO");
        assert_eq!(class("B108", "env.update(TMPDIR=\"/tmp\")\n", 1), "T3-AMBIENTE-DO-FILHO");
        assert_eq!(class("B108", "ok = read(a) == read(\"/tmp/x-1\")\n", 1), "T4-NOME-PREVISIVEL-LEITURA");
    }

    #[test]
    fn comparacao_do_binario_executado_nao_e_so_comparacao() {
        let source = "need(binary == Path(\"/tmp/x-1/bin\"))\nrun([str(binary)])\n";
        assert_eq!(class("B108", source, 1), "T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO");
    }

    #[test]
    fn bash_por_variavel_e_destacado() {
        let source = "cmd = [\"/bin/bash\", \"-c\", code]\nsubprocess.run(cmd)\n";
        assert_eq!(class("B603", source, 2), "S5-BASH-EM-LISTA-VARIAVEL");
    }

    #[test]
    fn shell_e_programa_interpolado_ficam_sem_classe() {
        assert_eq!(class("B603", "subprocess.run(command, shell=True)\n", 1), "SEM-CLASSE");
        assert_eq!(class("B603", "subprocess.run([\"/bin/bash\", \"-c\", f\"rm {x}\"])\n", 1), "SEM-CLASSE");
        assert_eq!(class("B603", "subprocess.run([\"/bin/bash\", \"-c\", SHELL, \"_\"])\n", 1), "S3-BASH-PROGRAMA-CONSTANTE");
    }

    #[test]
    fn aspas_triplas_nao_desalinham_a_instrucao() {
        let source = "A = \'\'\'\nif (\n\'\'\'\nROOT = Path(\"/tmp/x-1\")\nROOT.mkdir()\n";
        assert_eq!(class("B108", source, 4), "T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO");
    }

    #[test]
    fn regra_desconhecida_fica_sem_classe() {
        assert_eq!(class("B602", "x = 1\n", 1), "SEM-CLASSE");
        assert_eq!(class("B324", "hashlib.sha1(password)\n", 1), "SEM-CLASSE");
        assert_eq!(class("B102", "exec(user_input)\n", 1), "SEM-CLASSE");
    }

    #[test]
    fn diretorio_aleatorio_e_comparacao_sao_distintos() {
        assert_eq!(class("B108", "t = tempfile.mkdtemp(dir=\"/tmp\")\n", 1), "T1-API-SEGURA");
        assert_eq!(class("B108", "ok = current == Path(\"/tmp\")\n", 1), "T2-COMPARACAO");
    }
}
