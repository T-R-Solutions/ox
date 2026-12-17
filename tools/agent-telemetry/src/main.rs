//! CLI do candidato O-5 de telemetria local de agentes.
#![forbid(unsafe_code)]

use std::io::Write as _;
use std::process::ExitCode;

fn main() -> ExitCode {
    let outcome = ox_agent_telemetry::run(std::env::args_os().skip(1).collect());
    let mut stdout = std::io::stdout().lock();
    if stdout
        .write_all(outcome.stdout.as_bytes())
        .and_then(|()| stdout.flush())
        .is_err()
    {
        return ExitCode::from(2);
    }
    ExitCode::from(outcome.exit_code)
}
