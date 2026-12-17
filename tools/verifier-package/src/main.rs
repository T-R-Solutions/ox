//! CLI do candidato A-4. Toda a lógica está na biblioteca.
#![forbid(unsafe_code)]

use std::io::Write;
use std::process::ExitCode;

fn main() -> ExitCode {
    let outcome = ox_verifier_package::run(std::env::args_os().skip(1).collect());
    let mut stdout = std::io::stdout().lock();
    if stdout
        .write_all(outcome.stdout.as_bytes())
        .and_then(|()| stdout.flush())
        .is_err()
    {
        // Sem saída completa não há resultado utilizável: bloqueia como erro.
        return ExitCode::from(2);
    }
    ExitCode::from(outcome.exit_code)
}
