//! Local F0 measurement harness; no acceptance thresholds are implied by these samples.
#![forbid(unsafe_code)]
use ox_agent::runtime::{Identity, Outcome, Runtime, State};
use ox_ui::{design::EvidenceState, local_task::Controller};
use ox_verification::engine::{Check, Engine, ResultKind};
use std::{
    fs,
    path::{Path, PathBuf},
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
    },
    time::{Duration, Instant},
};
fn main() {
    let binaries = PathBuf::from(
        std::env::args()
            .nth(1)
            .expect("absolute fixture bin directory"),
    );
    let root = PathBuf::from(std::env::args().nth(2).expect("fresh corpus directory"));
    fs::create_dir(&root).unwrap();
    println!("iteration,execute_ms,verify_ms,runtime_cancel_exit_ms,verify_cancel_exit_ms");
    for iteration in 0..23 {
        let directory = root.join(iteration.to_string());
        fs::create_dir(&directory).unwrap();
        let (execution, verification) = measure_task(&binaries, &directory);
        let mut runtime = Runtime::spawn(
            &binaries.join("local-agent"),
            "hang",
            &directory,
            Identity {
                session: 1,
                task: 1,
                attempt: iteration + 1,
            },
            Duration::from_secs(2),
        )
        .unwrap();
        let pid = runtime.pid();
        let start = Instant::now();
        assert_eq!(runtime.cancel().unwrap(), State::Cancelling);
        let terminal = loop {
            let state = runtime.poll().unwrap();
            if matches!(state, State::Finished(_)) {
                break state;
            }
            std::thread::yield_now();
        };
        let runtime_cancel = start.elapsed();
        assert_eq!(terminal, State::Finished(Outcome::Cancelled));
        assert!(!PathBuf::from(format!("/proc/{pid}")).exists());
        let ready = directory.join("ready");
        let check = Check {
            id: "cancel-benchmark".into(),
            description: "controlled cancellation".into(),
            executable: binaries.join("local-oracle"),
            arguments: vec!["barrier".into(), ready.to_str().unwrap().into()],
            directory: directory.clone(),
            inputs: vec![binaries.join("task-oracle")],
            expected_exit: 0,
        };
        let cancel = Arc::new(AtomicBool::new(false));
        let flag = cancel.clone();
        let worker = std::thread::spawn(move || {
            let mut engine = Engine::default();
            engine
                .execute_cancellable(&check, Duration::from_secs(2), &flag)
                .unwrap();
            engine
        });
        let until = Instant::now() + Duration::from_secs(5);
        let oracle_pid = loop {
            if let Ok(text) = fs::read_to_string(&ready)
                && let Ok(pid) = text.parse::<u32>()
            {
                break pid;
            }
            assert!(Instant::now() < until);
            std::thread::yield_now();
        };
        let start = Instant::now();
        cancel.store(true, Ordering::Relaxed);
        let engine = worker.join().unwrap();
        let verify_cancel = start.elapsed();
        assert_eq!(engine.observations()[0].result(), ResultKind::Cancelled);
        assert!(!PathBuf::from(format!("/proc/{oracle_pid}")).exists());
        if iteration >= 3 {
            println!(
                "{},{:.6},{:.6},{:.6},{:.6}",
                iteration - 3,
                execution.as_secs_f64() * 1000.,
                verification.as_secs_f64() * 1000.,
                runtime_cancel.as_secs_f64() * 1000.,
                verify_cancel.as_secs_f64() * 1000.
            );
        }
    }
}

fn measure_task(binaries: &Path, directory: &Path) -> (Duration, Duration) {
    let mut controller = Controller::new(binaries.to_path_buf());
    controller.select(directory).unwrap();
    let start = Instant::now();
    let executed = controller
        .execute("good", Arc::new(AtomicBool::new(false)))
        .unwrap();
    let execution = start.elapsed();
    assert!(executed.starts_with("Tentativa 1: concluída com sucesso; encerramento observado."));
    assert_eq!(
        EvidenceState::from_status(&executed),
        EvidenceState::Unverified
    );
    assert_eq!(
        EvidenceState::from_status(&controller.verify(false).unwrap()),
        EvidenceState::Unverified
    );
    let start = Instant::now();
    let verified = controller.verify(true).unwrap();
    let verification = start.elapsed();
    assert_eq!(
        EvidenceState::from_status(&verified),
        EvidenceState::Approved
    );
    assert!(verified.starts_with("Critério aprovado\nCritério: result:"));
    assert!(verified.contains("execução 1: result:"));
    assert!(verified.contains("código de saída 0"));
    let tasks = fs::read_dir(directory)
        .unwrap()
        .map(|entry| entry.unwrap().path())
        .filter(|path| path.is_dir())
        .collect::<Vec<_>>();
    assert_eq!(tasks.len(), 1);
    let request = fs::read_to_string(tasks[0].join("request.txt")).unwrap();
    let identity = request.strip_prefix("ox-task-v1:").unwrap().trim_end();
    assert!(identity.ends_with(":1:1"));
    assert!(verified.contains(&format!("Critério: result:{identity}\n")));
    assert_eq!(
        fs::read(tasks[0].join("result.txt")).unwrap(),
        format!("{request}result=42\n").as_bytes()
    );
    (execution, verification)
}
