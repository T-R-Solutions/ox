//! Demonstration fixture (REDESIGN-CANVAS-20261212, RQ-02): the example data
//! of the "Ox — Redesign v3 (desktop)" canvas, so captures can be compared
//! with the canvas side by side. Loaded only when `OX_DEMO=1`; never written
//! to the recent-projects history nor mixed with the user's projects, and
//! every window labels the session as a demonstration.
use super::kit::Tone;

/// True only when the process was started with `OX_DEMO=1`.
pub(super) fn requested() -> bool {
    std::env::var("OX_DEMO").is_ok_and(|value| value == "1")
}

pub(super) const LABEL: &str = "Demonstração";

pub(super) struct Recent {
    pub(super) name: &'static str,
    pub(super) path: &'static str,
    /// Canvas language mark (`i-f-*`) and its badge role.
    pub(super) mark: &'static str,
    pub(super) branch: &'static str,
    pub(super) state: (Tone, &'static str, &'static str),
    pub(super) opened: &'static str,
    pub(super) group: usize,
    pub(super) pinned: bool,
}

/// Canvas groups of the demonstration recents.
pub(super) const GROUPS: [(&str, &str); 5] = [
    ("i-pin", "Fixados"),
    ("i-clock", "Hoje"),
    ("i-clock", "Ontem"),
    ("i-clock", "Esta semana"),
    ("i-clock", "Mais antigos"),
];

pub(super) const RECENTS: [Recent; 7] = [
    Recent {
        name: "ox",
        path: "~/Projetos/ox",
        mark: "i-f-rust",
        branch: "development",
        state: (Tone::Running, "Em execução", "i-play"),
        opened: "14:32",
        group: 0,
        pinned: true,
    },
    Recent {
        name: "ox-plugin-echo",
        path: "~/Projetos/ox-plugin-echo",
        mark: "i-f-rust",
        branch: "main",
        state: (Tone::Success, "Verificada", "i-check"),
        opened: "11:08",
        group: 1,
        pinned: false,
    },
    Recent {
        name: "api-pagamentos",
        path: "~/Projetos/api-pagamentos",
        mark: "i-f-java",
        branch: "feature/pix",
        state: (Tone::Warning, "Autorização necessária", "i-lock"),
        opened: "18:40",
        group: 2,
        pinned: false,
    },
    Recent {
        name: "dashboard-web",
        path: "~/Projetos/dashboard-web",
        mark: "i-f-ts",
        branch: "main",
        state: (Tone::Success, "Verificada", "i-check"),
        opened: "ter., 09:15",
        group: 3,
        pinned: false,
    },
    Recent {
        name: "pipeline-dados",
        path: "~/Projetos/pipeline-dados",
        mark: "i-f-python",
        branch: "dev",
        state: (Tone::Error, "Falhou", "i-x"),
        opened: "seg., 16:02",
        group: 3,
        pinned: false,
    },
    Recent {
        name: "app-android-frota",
        path: "~/Projetos/app-android-frota",
        mark: "i-f-kotlin",
        branch: "release/2.3",
        state: (Tone::Info, "Aceita", "i-verified"),
        opened: "28/11/2026",
        group: 4,
        pinned: false,
    },
    Recent {
        name: "notas-arquitetura",
        path: "~/Documentos/notas-arquitetura",
        mark: "i-f-md",
        branch: "—",
        state: (Tone::Planned, "Planejada", "i-clock"),
        opened: "14/11/2026",
        group: 4,
        pinned: false,
    },
];

/// Language shares of the selected demonstration project (percent, label).
pub(super) const LANGUAGES: [(&str, u16); 5] = [
    ("Python", 36),
    ("Rust", 33),
    ("Markdown", 25),
    ("Shell", 3),
    ("TOML", 3),
];

/// Sessions per day over 14 days (day label, count).
pub(super) const SESSIONS: [(&str, u8); 14] = [
    ("29", 3),
    ("30", 5),
    ("01", 2),
    ("02", 8),
    ("03", 6),
    ("04", 4),
    ("05", 1),
    ("06", 0),
    ("07", 7),
    ("08", 9),
    ("09", 6),
    ("10", 8),
    ("11", 11),
    ("12", 6),
];

pub(super) struct Plugin {
    pub(super) name: &'static str,
    pub(super) meta: &'static str,
    pub(super) mark: &'static str,
    pub(super) tag: Option<(Tone, &'static str)>,
    pub(super) enabled: bool,
}

pub(super) const PLUGINS: [Plugin; 8] = [
    Plugin {
        name: "Rust Analyzer Bridge",
        meta: "0.9.2 · Ox Labs",
        mark: "i-p-rust",
        tag: Some((Tone::Info, "Atualizar")),
        enabled: true,
    },
    Plugin {
        name: "Provedor Claude",
        meta: "1.4.0 · Ox Labs",
        mark: "i-p-ai",
        tag: None,
        enabled: true,
    },
    Plugin {
        name: "Git Avançado",
        meta: "2.1.0 · Ox Labs",
        mark: "i-p-git",
        tag: None,
        enabled: true,
    },
    Plugin {
        name: "Cobertura de Testes",
        meta: "0.6.1 · comunidade",
        mark: "i-p-test",
        tag: None,
        enabled: true,
    },
    Plugin {
        name: "Diagramas Mermaid",
        meta: "0.3.0 · comunidade",
        mark: "i-p-mermaid",
        tag: None,
        enabled: true,
    },
    Plugin {
        name: "ox-plugin-echo",
        meta: "0.1.0 · local",
        mark: "i-p-echo",
        tag: Some((Tone::Inferred, "Desenvolvimento")),
        enabled: true,
    },
    Plugin {
        name: "Java / Maven",
        meta: "1.2.3 · comunidade · desativado",
        mark: "i-p-java",
        tag: None,
        enabled: false,
    },
    Plugin {
        name: "Tema Noite Azul",
        meta: "1.0.0 · comunidade · desativado",
        mark: "i-p-theme",
        tag: None,
        enabled: false,
    },
];

pub(super) const PERMISSIONS: [(&str, &str, Tone, &str, &str); 4] = [
    (
        "i-f-folder-src",
        "Ler arquivos do workspace",
        Tone::Success,
        "Concedida · permanente",
        "i-check",
    ),
    (
        "i-f-shell",
        "Executar rust-analyzer",
        Tone::Success,
        "Concedida · por sessão",
        "i-check",
    ),
    (
        "i-globe",
        "Acesso à rede",
        Tone::Neutral,
        "Não solicitada",
        "i-clock",
    ),
    (
        "i-f-git",
        "Escrever arquivos",
        Tone::Warning,
        "Pedido a cada uso",
        "i-lock",
    ),
];

pub(super) const CONTRIBUTES: [(&str, &str); 5] = [
    ("i-chart", "Diagnósticos"),
    ("i-layers", "Grafo estrutural"),
    ("i-search", "Símbolos"),
    ("i-code", "3 comandos"),
    ("i-book", "Contexto"),
];

/// Memory over 24 h in MB, sampled every 4 h.
pub(super) const MEMORY: [f32; 7] = [62.0, 64.0, 118.0, 142.0, 131.0, 96.0, 70.0];
pub(super) const LATENCY: [(&str, f32); 5] = [
    ("180 ms", 180.0),
    ("12 ms", 12.0),
    ("24 ms", 24.0),
    ("61 ms", 61.0),
    ("38 ms", 38.0),
];
pub(super) const LATENCY_LABELS: [&str; 5] = ["init", "hover", "goto", "refs", "diag"];
/// Canvas consumption in December, thousands of tokens per model (max 1400).
pub(super) const CONSUMPTION: [(&str, f32); 4] = [
    ("1240k", 1240.0),
    ("610k", 610.0),
    ("380k", 380.0),
    ("95k", 95.0),
];
pub(super) const CONSUMPTION_LABELS: [&str; 4] = ["opus 5.5", "sonnet 5.5", "haiku 5.5", "local"];

pub(super) const HOST: [(&str, &str); 4] = [
    ("Protocolo", "textual 1.0 · Unix socket"),
    ("Processos", "6 ativos · 0 travados"),
    ("Memória total", "412 MB"),
    ("Último erro", "nenhum em 24 h"),
];

pub(super) const SUGGESTED: [(&str, &str, &str, usize); 4] = [
    (
        "i-p-docker",
        "Docker Compose",
        "Contêineres como alvos de execução",
        4,
    ),
    (
        "i-p-db",
        "Banco de Dados",
        "Consultas e esquema no grafo",
        5,
    ),
    ("i-p-kotlin", "Kotlin", "Build Gradle e diagnósticos", 4),
    (
        "i-p-shield",
        "Auditoria de Dependências",
        "Alerta de vulnerabilidades",
        5,
    ),
];

/// Detail line of a demonstration plugin, as in the canvas header.
pub(super) fn plugin_meta(plugin: &Plugin) -> String {
    let mut parts = plugin.meta.split(" · ");
    let version = parts.next().unwrap_or_default();
    let author = parts.next().unwrap_or_default();
    if plugin.tag.is_some_and(|(_, tag)| tag == "Atualizar") {
        format!("{author} · {version} instalada · 0.9.3 disponível · protocolo textual 1.0")
    } else {
        format!("{author} · {version} instalada · protocolo textual 1.0")
    }
}
