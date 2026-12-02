#![forbid(unsafe_code)]
//! Neutral real-effect fixture. No storage engine, encoder or commit acknowledgement.
use std::env;
use std::fs::{self, File, OpenOptions};
use std::io::{self, Read, Write};
use std::path::{Component, Path, PathBuf};
use std::process::ExitCode;

const RUNS: &str = "/home/rodrigo/Projetos/ox/.local/build/persistence-experiment-preflight-20261201/neutral/runs";

fn identifier(value: &str) -> bool {
    !value.is_empty() && value.len() <= 64
        && value.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
}

fn frame(event: &str, operation: &str, sequence: u8, result: Option<u8>) -> io::Result<()> {
    let mut output = io::stdout().lock();
    match result {
        Some(code) => writeln!(output, "{event} {operation} {sequence} {code}"),
        None => writeln!(output, "{event} {operation} {sequence}"),
    }?;
    output.flush()
}

fn command(input: &mut impl Read, operation: &str) -> io::Result<String> {
    let mut bytes = Vec::new();
    loop {
        let mut byte = [0];
        input.read_exact(&mut byte)?;
        if byte[0] == b'\n' { break; }
        if bytes.len() >= 128 || !byte[0].is_ascii() {
            return Err(io::Error::other("invalid or oversized command frame"));
        }
        bytes.push(byte[0]);
    }
    let line = String::from_utf8(bytes).map_err(io::Error::other)?;
    let words: Vec<_> = line.split(' ').collect();
    if words.len() != 2 || words[1] != operation
        || !["ADMIT", "RELEASE", "CANCEL"].contains(&words[0]) {
        return Err(io::Error::other("invalid command or operation identity"));
    }
    Ok(words[0].to_owned())
}

fn owned_new_directory(path: &Path) -> io::Result<()> {
    // Exactly RUNS/<run-id>/<case-id>; reject links at every existing ancestor.
    let relative = path.strip_prefix(RUNS).map_err(io::Error::other)?;
    let parts: Vec<_> = relative.components().collect();
    if parts.len() != 2 || !parts.iter().all(|p| match p {
        Component::Normal(name) => name.to_str().is_some_and(identifier),
        _ => false,
    }) { return Err(io::Error::other("effect directory outside owned case boundary")); }
    for ancestor in path.ancestors() {
        if let Ok(meta) = fs::symlink_metadata(ancestor) {
            if meta.file_type().is_symlink() {
                return Err(io::Error::other("symlinked effect directory"));
            }
        }
    }
    fs::create_dir(path)?; // Existing cases always fail; never overwrite effects.
    Ok(())
}

fn run() -> io::Result<u8> {
    let args: Vec<_> = env::args().collect();
    if args.len() != 4 || !identifier(&args[2])
        || !["exit0", "exit17", "wait"].contains(&args[3].as_str()) {
        return Err(io::Error::other("usage: fixture NEW_CASE_DIRECTORY OPERATION_ID exit0|exit17|wait"));
    }
    let directory = PathBuf::from(&args[1]);
    owned_new_directory(&directory)?;
    let operation = &args[2];
    let mut input = io::stdin().lock();
    frame("READY", operation, 1, None)?; // No effect exists before ADMIT.
    match command(&mut input, operation)?.as_str() {
        "CANCEL" => { frame("CANCELLED", operation, 2, None)?; return Ok(130); }
        "ADMIT" => (),
        _ => return Err(io::Error::other("expected ADMIT or CANCEL at READY")),
    }
    let mut effect = OpenOptions::new().write(true).create_new(true)
        .open(directory.join("effect.txt"))?;
    writeln!(effect, "EFFECT {operation}")?;
    effect.sync_all()?;
    File::open(&directory)?.sync_all()?;
    frame("EFFECT", operation, 2, None)?;
    match command(&mut input, operation)?.as_str() {
        "CANCEL" => { frame("CANCELLED", operation, 3, None)?; return Ok(130); }
        "RELEASE" => (),
        _ => return Err(io::Error::other("expected RELEASE or CANCEL after EFFECT")),
    }
    if args[3] == "wait" {
        frame("WAIT", operation, 3, None)?;
        if command(&mut input, operation)? != "CANCEL" {
            return Err(io::Error::other("wait outcome accepts only CANCEL"));
        }
        frame("CANCELLED", operation, 4, None)?;
        return Ok(130);
    }
    let code = if args[3] == "exit17" { 17 } else { 0 };
    frame("RESULT", operation, 3, Some(code))?;
    Ok(code)
}

fn main() -> ExitCode {
    match run() {
        Ok(code) => ExitCode::from(code),
        Err(error) => { eprintln!("neutral fixture error: {error}"); ExitCode::from(64) }
    }
}
