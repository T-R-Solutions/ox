//! Entrada do executor: `servir` atende os pedidos; `sonda` roda dentro do isolamento.
#![forbid(unsafe_code)]

use std::process::ExitCode;

fn main() -> ExitCode {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    match ox_executor_ac09::run(&args) {
        Ok(text) => {
            print!("{text}");
            ExitCode::SUCCESS
        }
        Err(message) => {
            eprintln!("erro: {message}");
            ExitCode::from(2)
        }
    }
}
