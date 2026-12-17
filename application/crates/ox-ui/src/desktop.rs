use crate::design::{Appearance, ButtonRole, Density, EvidenceState};
use crate::local_task::Controller;
use crate::workbench::Surface;
use iced::time::{Duration, Instant};
use iced::{Element, Task, widget::button};
use std::{
    fmt::Write as _,
    path::PathBuf,
    sync::{
        Arc, Mutex,
        atomic::{AtomicBool, Ordering},
    },
};
pub type Result = iced::Result;
mod canvas_icons;
mod charts;
mod chrome;
mod demo;
mod dock;
mod folder_picker;
mod hint;
mod icons;
mod identity;
mod kit;
mod plugins;
mod project_facts;
mod project_store;
mod settings;
mod splitter;
mod start;
mod views;

/// Width of the collapsed explorer: the canvas rail is separate, so the
/// explorer panel collapses completely.
const SIDEBAR_RAIL_WIDTH: f32 = 0.0;
// Half the base motion duration in docs/design/tokens.json.
const SIDEBAR_TRANSITION_DURATION: Duration = Duration::from_millis(115);

struct SidebarTransition {
    animation: iced::Animation<f32>,
    frame: Instant,
}

#[expect(
    clippy::struct_excessive_bools,
    reason = "Independent transient UI toggles; domain state lives in Controller"
)]
struct Desktop {
    controller: Arc<Mutex<Controller>>,
    cancel: Arc<AtomicBool>,
    path: String,
    selected: bool,
    workspace_error: Option<String>,
    picker: Option<folder_picker::Request>,
    picker_serial: u64,
    picker_error: Option<String>,
    picker_parent: bool,
    manual_path: bool,
    project_name: String,
    project_parent: String,
    project_request: Option<Arc<AtomicBool>>,
    recent: Vec<project_store::RecentEntry>,
    history_busy: bool,
    history_serial: u64,
    history_error: Option<String>,
    reset_confirmation: bool,
    result: bool,
    busy: bool,
    closing: bool,
    generation: u64,
    status: String,
    details: bool,
    focus: Option<usize>,
    validation_label: Option<String>,
    appearance: Appearance,
    density: Density,
    surface: Surface,
    settings_origin: Option<SettingsOrigin>,
    settings_page: settings::Page,
    settings_query: String,
    /// Filter of the Settings shortcut table (text and category).
    shortcut_query: String,
    shortcut_category: Option<&'static str>,
    plugin_tab: usize,
    /// Recent project inspected on S01 (pointer or keyboard focus).
    start_selection: Option<PathBuf>,
    /// Session cache of bounded project scans, by stored canonical path.
    facts: std::collections::HashMap<
        PathBuf,
        std::result::Result<project_facts::ProjectFacts, String>,
    >,
    facts_request: Option<FactsRequest>,
    facts_serial: u64,
    navigation_open: bool,
    navigation_width: f32,
    navigation_transition: Option<SidebarTransition>,
    reduced_motion: bool,
    navigation_drag: bool,
    navigation_grab: f32,
    width: f32,
    command_open: bool,
    command: String,
    command_selection: usize,
    return_focus: Option<usize>,
    draft: String,
    graph_exploratory: bool,
    demo_document: usize,
    /// Open command menu; while set, traversal is modal to its items.
    menu: Option<chrome::Menu>,
    dock_open: bool,
    dock_tool: Surface,
    recent_filter: String,
    /// Demonstration session (`OX_DEMO=1`): canvas fixture, no history IO.
    demo: bool,
    /// Surfaces visited before and after the current one (toolbar Back/Forward).
    back_stack: Vec<Surface>,
    forward_stack: Vec<Surface>,
    /// Inspector "more actions" row on S01.
    start_more: bool,
    /// Language filter of the recents grid (dominant language label).
    language_filter: Option<&'static str>,
    plugin_selected: usize,
    plugin_detail_tab: usize,
    plugin_query: String,
    /// Local profile initials for the title bar.
    initials: String,
}
/// Why a demonstration session refuses real folders (RQ-02).
const DEMO_REFUSAL: &str =
    "A demonstração não abre, cria nem executa em pastas reais; inicie o Ox sem OX_DEMO.";

impl Default for Desktop {
    fn default() -> Self {
        let binaries = std::env::current_exe()
            .ok()
            .and_then(|p| p.parent().map(PathBuf::from))
            .unwrap_or_default();
        Self {
            controller: Arc::new(Mutex::new(Controller::new(binaries))),
            cancel: Arc::new(AtomicBool::new(false)),
            path: String::new(),
            selected: false,
            workspace_error: None,
            picker: None,
            picker_serial: 0,
            picker_error: None,
            picker_parent: false,
            manual_path: false,
            project_name: String::new(),
            project_parent: String::new(),
            project_request: None,
            recent: Vec::new(),
            history_busy: false,
            history_serial: 0,
            history_error: None,
            reset_confirmation: false,
            result: false,
            busy: false,
            closing: false,
            generation: 0,
            status:
                "UNVERIFIED. Controlled fixture; no sandbox or remote agents. Task history is session-only."
                    .into(),
            details: false,
            focus: None,
            validation_label: std::env::var("OX_VALIDATION_SESSION").ok(),
            appearance: Appearance::default(),
            density: Density::default(),
            surface: Surface::default(),
            settings_origin: None,
            settings_page: settings::Page::default(),
            settings_query: String::new(),
            shortcut_query: String::new(),
            shortcut_category: None,
            plugin_tab: 0,
            start_selection: None,
            facts: std::collections::HashMap::new(),
            facts_request: None,
            facts_serial: 0,
            navigation_open: false,
            navigation_width: 256.0,
            navigation_transition: None,
            reduced_motion: false,
            navigation_drag: false,
            navigation_grab: 0.0,
            width: 1280.0,
            command_open: false,
            command: String::new(),
            command_selection: 0,
            return_focus: None,
            draft: String::new(),
            graph_exploratory: false,
            demo_document: 0,
            menu: None,
            dock_open: false,
            dock_tool: Surface::Problems,
            recent_filter: String::new(),
            demo: false,
            back_stack: Vec::new(),
            forward_stack: Vec::new(),
            start_more: false,
            language_filter: None,
            initials: profile_initials(),
            plugin_selected: 0,
            plugin_detail_tab: 0,
            plugin_query: String::new(),
        }
    }
}
/// Preferences when the settings window opened (or were last applied) and
/// the surface to return to. Cancel restores them; Apply moves the baseline.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct SettingsOrigin {
    appearance: Appearance,
    density: Density,
    reduced_motion: bool,
    surface: Surface,
}
/// One in-flight project scan; a result with another serial is stale.
struct FactsRequest {
    serial: u64,
    path: PathBuf,
    cancel: Arc<AtomicBool>,
}
/// Tab presses from the navigation button to the last plugin tab on S12
/// without a project; mirrored by the native keyboard journey.
#[cfg(test)]
const PLUGIN_TAB_STOPS: usize = 25;
/// Action of a Ctrl+letter workbench shortcut.
#[derive(Clone, Copy, PartialEq, Eq)]
enum ControlAction {
    Command,
    Navigation,
    Dock,
}
/// Physical binding of a shortcut. The single source for both the label
/// listed in Settings and the event recognition in `map_event`.
#[derive(Clone, Copy)]
enum Binding {
    /// Ctrl plus a letter on workbench surfaces, when no widget captured it.
    Control(&'static str, ControlAction),
    ControlAltArrows,
    Tab,
    EnterOrSpace,
    Escape,
    UpDown,
    PageUpDown,
    DroppedFolder,
}
impl Binding {
    const fn label(self) -> &'static str {
        match self {
            Self::Control(_, ControlAction::Command) => "Ctrl+K",
            Self::Control(_, ControlAction::Navigation) => "Ctrl+B",
            Self::Control(_, ControlAction::Dock) => "Ctrl+J",
            Self::ControlAltArrows => "Ctrl+Alt+← / →",
            Self::Tab => "Tab / Shift+Tab",
            Self::EnterOrSpace => "Enter / Espaço",
            Self::Escape => "Esc",
            Self::UpDown => "↑ / ↓",
            Self::PageUpDown => "Page Up / Page Down",
            Self::DroppedFolder => "Arrastar pasta",
        }
    }
    /// The message this binding produces for a key press, if it matches.
    fn key(
        self,
        key: &iced::keyboard::Key,
        modifiers: iced::keyboard::Modifiers,
        status: iced::event::Status,
        scope: KeyScope,
    ) -> Option<Message> {
        use iced::keyboard::{Key, key::Named};
        let ignored = status == iced::event::Status::Ignored;
        let workbench = scope == KeyScope::Workbench && ignored;
        // The project hub has the canvas "Pesquisar … Ctrl+K" field too.
        let palette = (scope != KeyScope::Form) && ignored;
        match (self, key) {
            (Self::Control(letter, action), Key::Character(ch))
                if modifiers.control()
                    && ch.eq_ignore_ascii_case(letter)
                    && (workbench || (palette && action == ControlAction::Command)) =>
            {
                Some(match action {
                    ControlAction::Command => Message::Command,
                    ControlAction::Navigation => Message::Navigation,
                    ControlAction::Dock => Message::Dock,
                })
            }
            (Self::ControlAltArrows, Key::Named(Named::ArrowLeft))
                if workbench && modifiers.control() && modifiers.alt() =>
            {
                Some(Message::SidebarAdjust(-24.0))
            }
            (Self::ControlAltArrows, Key::Named(Named::ArrowRight))
                if workbench && modifiers.control() && modifiers.alt() =>
            {
                Some(Message::SidebarAdjust(24.0))
            }
            (Self::Tab, Key::Named(Named::Tab)) => Some(Message::Focus(modifiers.shift())),
            (Self::EnterOrSpace, Key::Named(Named::Enter | Named::Space)) if ignored => {
                Some(Message::Activate)
            }
            (Self::Escape, Key::Named(Named::Escape)) => Some(Message::Escape),
            (Self::UpDown, Key::Named(Named::ArrowUp)) => Some(Message::CommandMove(true)),
            (Self::UpDown, Key::Named(Named::ArrowDown)) => Some(Message::CommandMove(false)),
            (Self::PageUpDown, Key::Named(Named::PageDown)) if ignored => {
                Some(Message::Scroll(240.0))
            }
            (Self::PageUpDown, Key::Named(Named::PageUp)) if ignored => {
                Some(Message::Scroll(-240.0))
            }
            _ => None,
        }
    }
}
/// Keyboard shortcuts and gestures: `map_event` recognizes exactly these
/// bindings, and Settings lists them with the same labels.
struct Shortcut {
    binding: Binding,
    category: &'static str,
    action: &'static str,
    scope: &'static str,
}
impl Shortcut {
    const fn keys(&self) -> &'static str {
        self.binding.label()
    }
}
const SHORTCUTS: [Shortcut; 10] = [
    Shortcut {
        binding: Binding::Control("k", ControlAction::Command),
        category: "Geral",
        action: "Ir para… (paleta de destinos)",
        // The workbench and both entry surfaces (S01, S02).
        scope: "Bancada e início",
    },
    Shortcut {
        binding: Binding::Control("b", ControlAction::Navigation),
        category: "Janela",
        action: "Recolher ou expandir a navegação",
        scope: "Bancada",
    },
    Shortcut {
        binding: Binding::Control("j", ControlAction::Dock),
        category: "Janela",
        action: "Mostrar ou ocultar o painel de ferramentas",
        scope: "Bancada",
    },
    Shortcut {
        binding: Binding::ControlAltArrows,
        category: "Janela",
        action: "Estreitar ou alargar a navegação",
        scope: "Bancada",
    },
    Shortcut {
        binding: Binding::Tab,
        category: "Navegação",
        action: "Mover o foco entre controles",
        scope: "Todas as janelas",
    },
    Shortcut {
        binding: Binding::EnterOrSpace,
        category: "Navegação",
        action: "Ativar o controle em foco",
        scope: "Todas as janelas",
    },
    Shortcut {
        binding: Binding::Escape,
        category: "Geral",
        action: "Fechar menu, paleta ou configurações sem salvar",
        scope: "Todas as janelas",
    },
    Shortcut {
        binding: Binding::UpDown,
        category: "Navegação",
        action: "Mover a seleção em menus e na paleta",
        scope: "Menus e paleta",
    },
    Shortcut {
        binding: Binding::PageUpDown,
        category: "Navegação",
        action: "Rolar o documento",
        scope: "Todas as janelas",
    },
    Shortcut {
        binding: Binding::DroppedFolder,
        category: "Projeto",
        action: "Abrir a pasta solta na janela",
        scope: "Tela inicial",
    },
];
#[derive(Clone, Debug)]
enum Message {
    Path(String),
    Select,
    ChooseFolder,
    ProjectName(String),
    ProjectParent(String),
    CreateProject,
    OpenRecent(PathBuf),
    History(HistoryAction),
    ResetConfirmation(bool),
    HistoryDone(
        u64,
        std::result::Result<Vec<project_store::RecentEntry>, String>,
    ),
    ProjectDone(u64, OpenOutcome),
    FolderChosen(u64, folder_picker::Selection),
    Start(&'static str),
    Verify,
    Refresh,
    Cancel,
    Close,
    Toggle,
    Focus(bool),
    Activate,
    InputFocused(usize),
    Scroll(f32),
    Navigate(Surface),
    /// Toolbar history of visited surfaces.
    GoBack,
    GoForward,
    SaveSettings,
    BackSettings,
    Appearance(Appearance),
    CycleAppearance,
    Density(Density),
    CycleDensity,
    Navigation,
    NavigationFrame(Instant),
    ToggleReducedMotion,
    Resize(f32),
    SidebarStart(f32),
    SidebarMove(f32),
    SidebarEnd,
    SidebarAdjust(f32),
    Command,
    CommandInput(String),
    CommandGo,
    CommandMove(bool),
    Escape,
    Draft(String),
    GraphMode(bool),
    DemoDocument(usize),
    /// Open, toggle (same menu) or close (`None`) a command menu.
    Menu(Option<chrome::Menu>),
    /// Execute the menu item with this control id, then close the menu.
    MenuItem(usize),
    Dock,
    OpenFolder,
    RecentFilter(String),
    /// Inspect this recent project on S01 (pointer or focus).
    SelectRecent(PathBuf),
    FactsDone(
        u64,
        PathBuf,
        std::result::Result<project_facts::ProjectFacts, String>,
    ),
    /// Discard the cached scan of a project and read it again.
    Rescan(PathBuf),
    /// A file or folder dropped on the window.
    Dropped(PathBuf),
    PluginTab(usize),
    /// Cycle the recents language filter (all, then each detected language).
    LanguageFilter,
    /// Show or hide the inspector's extra project actions.
    StartMore,
    PluginSelect(usize),
    PluginDetailTab(usize),
    PluginQuery(String),
    /// A demonstration-only button: reports that nothing changes.
    DemoNotice,
    SettingsPage(settings::Page),
    SettingsQuery(String),
    ShortcutQuery(String),
    /// Cycle the shortcut table's category filter.
    ShortcutCategory,
    SettingsPlugins,
    ApplySettings,
    RestoreSettings,
    Done(u64, Action, std::result::Result<String, String>),
}
#[derive(Clone, Copy, Debug)]
enum Action {
    Start,
    Verify,
    Refresh,
}
#[derive(Clone, Debug)]
enum HistoryAction {
    Load,
    Remove(PathBuf),
    Pin(PathBuf, bool),
    Reset,
}
#[derive(Clone, Debug)]
struct OpenOutcome {
    result: std::result::Result<String, String>,
    canonical: Option<PathBuf>,
    history: Option<std::result::Result<Vec<project_store::RecentEntry>, String>>,
    created: Option<PathBuf>,
}

// Query the actual layout rather than estimating row heights. Full paths and
// diagnostics may wrap to arbitrary heights at the minimum window size.
struct RevealControl {
    scroller: &'static str,
    target: iced::widget::Id,
    bounds: Option<iced::Rectangle>,
    viewport: Option<(iced::Rectangle, iced::Vector)>,
}
impl iced::advanced::widget::Operation<Message> for RevealControl {
    fn traverse(
        &mut self,
        operate: &mut dyn FnMut(&mut dyn iced::advanced::widget::Operation<Message>),
    ) {
        operate(self);
    }
    fn container(&mut self, id: Option<&iced::widget::Id>, bounds: iced::Rectangle) {
        if id == Some(&self.target) {
            self.bounds = Some(bounds);
        }
    }
    fn scrollable(
        &mut self,
        id: Option<&iced::widget::Id>,
        bounds: iced::Rectangle,
        _: iced::Rectangle,
        translation: iced::Vector,
        _: &mut dyn iced::advanced::widget::operation::Scrollable,
    ) {
        if id == Some(&iced::widget::Id::new(self.scroller)) {
            self.viewport = Some((bounds, translation));
        }
    }
    fn finish(&self) -> iced::advanced::widget::operation::Outcome<Message> {
        use iced::advanced::widget::operation::{Outcome, scrollable};
        if let (Some(target), Some((viewport, translation))) = (self.bounds, self.viewport) {
            let top = target.y - translation.y;
            let bottom = top + target.height;
            let delta = if top < viewport.y + 8.0 {
                top - viewport.y - 8.0
            } else if bottom > viewport.y + viewport.height - 8.0 {
                bottom - viewport.y - viewport.height + 8.0
            } else {
                0.0
            };
            if delta.abs() > 0.5 {
                return Outcome::Chain(Box::new(scrollable::scroll_by(
                    iced::widget::Id::new(self.scroller),
                    scrollable::AbsoluteOffset { x: 0.0, y: delta },
                )));
            }
        }
        Outcome::None
    }
}
impl Desktop {
    const fn entry(&self) -> bool {
        matches!(self.surface, Surface::Start | Surface::NewProject)
    }
    /// Recent projects matching the session filter, with their stable list
    /// index (control ids derive from it). Order remains most-recent first.
    fn visible_recent(&self) -> Vec<(usize, &project_store::RecentEntry)> {
        let filter = self.recent_filter.trim().to_lowercase();
        self.recent
            .iter()
            .enumerate()
            .filter(|(_, entry)| {
                filter.is_empty()
                    || entry
                        .path
                        .to_string_lossy()
                        .to_lowercase()
                        .contains(&filter)
            })
            .collect()
    }
    const fn project_available(&self) -> bool {
        !self.busy && !self.history_busy && !self.closing && self.picker.is_none()
    }
    /// The S01 recents filter field: operable exactly when it is in the
    /// focus order.
    const fn recent_filter_enabled(&self) -> bool {
        self.demo || (self.project_available() && !self.recent.is_empty())
    }
    /// The S01 language filter: operable exactly when it is in the focus
    /// order.
    fn language_filter_enabled(&self) -> bool {
        self.demo
            || (self.recent_filter_enabled()
                && (!self.filter_languages().is_empty() || self.language_filter.is_some()))
    }
    fn reveal_scroller(&self, id: usize) -> &'static str {
        if self.surface == Surface::Start
            && matches!(
                id,
                2 | 3 | 273 | 274 | 276 | 285 | 286 | start::MORE | start::PIN | start::REMOVE
            )
        {
            "welcome-sidebar"
        } else if matches!(self.surface, Surface::Settings | Surface::Appearance)
            && (settings::SEARCH == id || (710..=718).contains(&id))
        {
            "settings-tree"
        } else {
            "main"
        }
    }
    fn reveal(&self, id: usize) -> Task<Message> {
        iced::advanced::widget::operate(RevealControl {
            scroller: self.reveal_scroller(id),
            target: iced::widget::Id::from(format!("welcome-control-{id}")),
            bounds: None,
            viewport: None,
        })
    }
    fn initialize() -> (Self, Task<Message>) {
        let mut state = Self {
            demo: demo::requested(),
            ..Self::default()
        };
        if state.demo {
            // Canvas fixture profile; the real account stays out of the demonstration.
            state.initials = "RB".into();
        }
        let task = state.history(HistoryAction::Load);
        (state, task)
    }
    fn history(&mut self, action: HistoryAction) -> Task<Message> {
        if self.demo || self.history_busy || self.busy || self.closing || self.picker.is_some() {
            // A demonstration session never reads or writes the user's history.
            return Task::none();
        }
        self.history_busy = true;
        self.history_serial += 1;
        self.reset_confirmation = false;
        let id = self.history_serial;
        let (send, receive) = iced::futures::channel::oneshot::channel();
        let spawn = std::thread::Builder::new()
            .name("ox-recent-projects".into())
            .spawn(move || {
                let result = project_store::history_path().and_then(|p| {
                    let store = project_store::RecentStore::new(p);
                    match action {
                        HistoryAction::Load => store.load(),
                        HistoryAction::Remove(path) => store.remove(&path),
                        HistoryAction::Pin(path, pinned) => store.pin(&path, pinned),
                        HistoryAction::Reset => store.reset(),
                    }
                });
                let _ = send.send(result);
            });
        if let Err(error) = spawn {
            self.history_busy = false;
            self.history_error = Some(format!("Histórico indisponível: {error}"));
            return Task::none();
        }
        Task::perform(
            async move {
                receive
                    .await
                    .unwrap_or_else(|_| Err("Worker de histórico terminou sem resposta".into()))
            },
            move |result| Message::HistoryDone(id, result),
        )
    }
    /// Starts the next bounded project scan: the inspected project first,
    /// then visible recents in rendered order. One scan runs at a time; a
    /// newer inspection cancels an unrelated one and its late result is
    /// discarded by serial.
    fn scan_next(&mut self) -> Task<Message> {
        if self.surface != Surface::Start || self.closing {
            return Task::none();
        }
        let selected = self
            .selected_recent()
            .map(|entry| entry.path.clone())
            .filter(|path| !self.facts.contains_key(path));
        if let Some(request) = &self.facts_request {
            match &selected {
                Some(path) if *path != request.path => {
                    request.cancel.store(true, Ordering::Relaxed);
                    self.facts_request = None;
                }
                _ => return Task::none(),
            }
        }
        let target = selected.or_else(|| {
            self.ordered_recent()
                .into_iter()
                .map(|(_, _, entry)| entry.path.clone())
                .find(|path| !self.facts.contains_key(path))
        });
        let Some(path) = target else {
            return Task::none();
        };
        self.facts_serial += 1;
        let serial = self.facts_serial;
        let cancel = Arc::new(AtomicBool::new(false));
        self.facts_request = Some(FactsRequest {
            serial,
            path: path.clone(),
            cancel: cancel.clone(),
        });
        let (send, receive) = iced::futures::channel::oneshot::channel();
        let root = path.clone();
        let spawn = std::thread::Builder::new()
            .name("ox-project-facts".into())
            .spawn(move || {
                let limits = project_facts::Limits::default();
                let _ = send.send(project_facts::scan(&root, &limits, &cancel));
            });
        if let Err(error) = spawn {
            self.facts_request = None;
            self.facts
                .insert(path, Err(format!("Leitura indisponível: {error}")));
            return Task::none();
        }
        Task::perform(
            async move {
                receive
                    .await
                    .unwrap_or_else(|_| Err("A leitura terminou sem resposta.".into()))
            },
            move |result| Message::FactsDone(serial, path, result),
        )
    }
    /// Keyboard focus on a recent row inspects that project.
    fn focus_selects(&mut self) -> Task<Message> {
        if self.surface != Surface::Start {
            return Task::none();
        }
        let index = match self.focus {
            Some(id @ 400..440) => (id - 400) / 2,
            _ => return Task::none(),
        };
        if self.demo {
            if let Some(recent) = demo::RECENTS.get(index) {
                self.start_selection = Some(PathBuf::from(recent.path));
            }
            return Task::none();
        }
        match self.recent.get(index) {
            Some(entry) => {
                self.start_selection = Some(entry.path.clone());
                self.scan_next()
            }
            None => Task::none(),
        }
    }
    fn open_project(&mut self, create: bool) -> Task<Message> {
        if !self.project_available() {
            return Task::none();
        }
        if self.demo {
            // A demonstration never opens, creates or runs in a real folder.
            self.workspace_error = Some(DEMO_REFUSAL.into());
            return self.update(Message::DemoNotice);
        }
        if create && !std::path::Path::new(&self.project_parent).is_absolute() {
            self.workspace_error = Some("Informe o caminho absoluto da pasta de destino.".into());
            return Task::none();
        }
        self.busy = true;
        self.selected = false;
        self.result = false;
        self.generation += 1;
        let generation = self.generation;
        let flag = Arc::new(AtomicBool::new(false));
        self.project_request = Some(flag.clone());
        self.workspace_error = None;
        self.status = if create {
            "Criando a pasta vazia…"
        } else {
            "Validando o diretório do projeto…"
        }
        .into();
        let path = self.path.clone();
        let parent = self.project_parent.clone();
        let name = self.project_name.clone();
        let controller = self.controller.clone();
        let demo = self.demo;
        let (send, receive) = iced::futures::channel::oneshot::channel();
        let spawn = std::thread::Builder::new()
            .name("ox-open-project".into())
            .spawn(move || {
                let mut outcome = OpenOutcome {
                    result: Err("Abertura cancelada".into()),
                    canonical: None,
                    history: None,
                    created: None,
                };
                let result = (|| {
                    if flag.load(Ordering::Relaxed) {
                        return Err("Abertura cancelada".into());
                    }
                    let path = if create {
                        let destination =
                            project_store::create_project(std::path::Path::new(&parent), &name)?;
                        outcome.created = Some(destination.clone());
                        destination
                    } else {
                        PathBuf::from(path)
                    };
                    if flag.load(Ordering::Relaxed) {
                        return Err("Abertura cancelada".into());
                    }
                    let path = path.canonicalize().map_err(|e| e.to_string())?;
                    if path.to_str().is_none() {
                        return Err("O caminho real não é UTF-8; escolha outra pasta".into());
                    }
                    let mut controller = controller
                        .lock()
                        .map_err(|_| "Estado do projeto indisponível".to_owned())?;
                    let status = controller.select(&path).map_err(|e| e.to_string())?;
                    let canonical = controller
                        .workspace
                        .clone()
                        .ok_or_else(|| "Diretório validado ausente".to_owned())?;
                    drop(controller);
                    if !demo {
                        outcome.history =
                            Some(project_store::history_path().and_then(|p| {
                                project_store::RecentStore::new(p).record(&canonical)
                            }));
                    }
                    outcome.canonical = Some(canonical);
                    Ok(status)
                })();
                outcome.result = result;
                let _ = send.send(outcome);
            });
        if let Err(error) = spawn {
            self.busy = false;
            self.project_request = None;
            self.workspace_error = Some(format!("Não foi possível iniciar a abertura: {error}"));
            return Task::none();
        }
        Task::perform(
            async move {
                receive.await.unwrap_or_else(|_| OpenOutcome {result: Err("Worker terminou sem resposta; confira o destino antes de tentar criar novamente".into()), canonical: None, history: None, created: None})
            },
            move |result| Message::ProjectDone(generation, result),
        )
    }
    // Visual/tab order. Iced 0.14 buttons do not implement native keyboard focus.
    fn sidebar_max(&self) -> f32 {
        (self.width - 326.0).clamp(200.0, 420.0)
    }
    fn sidebar_width(&self) -> f32 {
        let expanded = self.navigation_width.clamp(200.0, self.sidebar_max());
        let openness = self.sidebar_openness();
        openness.mul_add(expanded - SIDEBAR_RAIL_WIDTH, SIDEBAR_RAIL_WIDTH)
    }
    fn sidebar_openness(&self) -> f32 {
        self.navigation_transition.as_ref().map_or_else(
            || f32::from(u8::from(self.navigation_open)),
            |transition| {
                transition
                    .animation
                    .interpolate_with(|value| value, transition.frame)
            },
        )
    }
    fn toggle_sidebar(&mut self, at: Instant) {
        let from = self.sidebar_openness();
        self.navigation_open = !self.navigation_open;
        let to = f32::from(u8::from(self.navigation_open));
        self.navigation_transition = (!self.reduced_motion && (from - to).abs() > f32::EPSILON)
            .then(|| SidebarTransition {
                animation: iced::Animation::new(from)
                    .duration(SIDEBAR_TRANSITION_DURATION)
                    .easing(iced::animation::Easing::EaseInOut)
                    .go(to, at),
                frame: at,
            });
    }
    fn advance_sidebar(&mut self, at: Instant) {
        if let Some(transition) = &mut self.navigation_transition {
            transition.frame = transition.frame.max(at);
            if !transition.animation.is_animating(transition.frame) {
                self.navigation_transition = None;
            }
        }
    }
    /// Sidebar destinations. Project entry, preferences and tool windows are
    /// reached through the menus, the project selector, the bottom dock and Ctrl+K.
    fn navigation_order() -> Vec<Surface> {
        ["PROJETO", "TRABALHO", "CAPACIDADES", "BANCADA"]
            .into_iter()
            .flat_map(|group| {
                Surface::ALL
                    .into_iter()
                    .filter(move |s| s.group() == group && Self::in_sidebar(*s))
            })
            .collect()
    }
    const fn in_sidebar(surface: Surface) -> bool {
        !matches!(
            surface,
            Surface::Start
                | Surface::NewProject
                | Surface::Settings
                | Surface::Appearance
                | Surface::Problems
                | Surface::Tests
                | Surface::Trace
                | Surface::Terminal
        )
    }
    fn reveal_navigation_focus(&self) -> Task<Message> {
        if self.entry() || self.command_open {
            return Task::none();
        }
        self.focus
            .filter(|id| (100..127).contains(id))
            .map_or_else(Task::none, |id| {
                iced::advanced::widget::operate(RevealControl {
                    scroller: "navigation",
                    target: iced::widget::Id::from(format!("navigation-control-{id}")),
                    bounds: None,
                    viewport: None,
                })
            })
    }
    fn focused_label(&self) -> Option<&str> {
        match self.focus? {
            272 => None,
            chrome::RAIL_EXPLORER => Some("Explorador · Ctrl+B"),
            id @ 771..=778 => chrome::RAIL.get(id - 771).map(|(s, _, _)| s.title()),
            chrome::RAIL_SETTINGS => Some("Configurações"),
            chrome::TAB_CLOSE => Some("Fechar e voltar ao documento anterior"),
            213 => Some("Ir para… · Ctrl+K"),
            603 => Some("Projeto atual · abrir a Central de projetos"),
            chrome::TAB_DEMO_TASK if self.surface == Surface::Tasks => {
                Some("Plugins · demonstração")
            }
            chrome::TAB_DEMO_TASK => Some("T-128 · demonstração"),
            645 => Some("Ocultar painel de ferramentas"),
            id if chrome::Menu::from_id(id).is_some() => {
                chrome::Menu::from_id(id).map(chrome::Menu::label)
            }
            id @ (560..=589 | 610..=639) => self.menu.and_then(|m| {
                self.menu_items(m)
                    .into_iter()
                    .find(|item| item.id == id)
                    .map(|item| item.label)
            }),
            id @ 640..=643 => dock::DOCK_TOOLS.get(id - 640).map(|s| s.title()),
            275 => Some("Plugins"),
            284 => Some("Filtrar projetos recentes"),
            285 => Some("Abrir o projeto selecionado"),
            286 => Some("Ler novamente branch e linguagens"),
            400..440 => Some("Abrir projeto recente"),
            start::PIN => Some("Fixar ou desafixar projeto"),
            start::REMOVE => Some("Remover dos recentes"),
            start::MORE => Some("Mais ações do projeto"),
            start::LANGUAGE_FILTER => Some("Filtrar por linguagem"),
            270 => Some(self.resume_label()),
            id => Surface::ALL
                .iter()
                .find(|s| s.id() == id)
                .map(|s| s.title()),
        }
    }
    fn controls(&self) -> Vec<(usize, Message)> {
        if let Some(menu) = self.menu {
            return self
                .menu_items(menu)
                .into_iter()
                .filter(|item| item.action.is_some())
                .map(|item| (item.id, Message::MenuItem(item.id)))
                .collect();
        }
        if self.command_open {
            // Visual order: Fechar sits above the search field.
            let mut controls = vec![(301, Message::Escape), (300, Message::Activate)];
            controls.extend(
                self.command_matches()
                    .iter()
                    .map(|s| (s.id(), Message::Navigate(*s))),
            );
            return controls;
        }
        if matches!(self.surface, Surface::Settings | Surface::Appearance) {
            return self.settings_controls();
        }
        if self.entry() {
            return self.entry_controls();
        }
        // Title bar, toolbar, rail, explorer, then the document: rendered order.
        let mut controls: Vec<(usize, Message)> = chrome::Menu::ALL
            .iter()
            .map(|m| (m.id(), Message::Menu(Some(*m))))
            .collect();
        controls.extend([
            (603, Message::Navigate(Surface::Start)),
            (213, Message::Command),
            (272, Message::Navigate(Surface::Settings)),
        ]);
        controls.extend(
            self.toolbar_actions()
                .into_iter()
                .filter_map(|(id, action)| action.map(|action| (id, action))),
        );
        if self.busy {
            controls.push((214, Message::Cancel));
        }
        controls.extend(Self::rail_controls());
        if self.navigation_open {
            controls.extend(
                Self::navigation_order()
                    .iter()
                    .map(|s| (s.id(), Message::Navigate(*s))),
            );
        }
        if !self.back_stack.is_empty() {
            controls.push((chrome::TAB_CLOSE, Message::GoBack));
        }
        if self.demo {
            controls.push((
                chrome::TAB_DEMO_TASK,
                Message::Navigate(if self.surface == Surface::Tasks {
                    Surface::Tools
                } else {
                    Surface::Tasks
                }),
            ));
        }
        let workspace = matches!(
            self.surface,
            Surface::Start | Surface::Project | Surface::Tasks
        );
        if self.project_available() && workspace {
            controls.push((2, Message::Activate));
            if self.surface == Surface::Start && self.picker.is_none() {
                controls.push((273, Message::ChooseFolder));
            }
            controls.push((3, Message::Select));
            if self.selected && self.surface == Surface::Tasks {
                controls.extend([
                    (4, Message::Start("good")),
                    (5, Message::Start("bad")),
                    (6, Message::Start("failure")),
                    (7, Message::Start("hang")),
                ]);
            }
            if self.result && self.surface == Surface::Tasks {
                controls.extend([(9, Message::Verify), (10, Message::Refresh)]);
            }
        }
        if self.busy && self.surface == Surface::Tasks {
            controls.push((8, Message::Cancel));
        }
        controls.extend(self.surface_controls());
        controls.extend(self.dock_controls());
        controls
    }
    /// Controls owned by the active document, in rendered order.
    fn surface_controls(&self) -> Vec<(usize, Message)> {
        let mut controls = Vec::new();

        match self.surface {
            Surface::Start => {
                if self.selected && !self.closing {
                    controls.push((270, Message::Navigate(Surface::Tasks)));
                }
                controls.extend([
                    (271, Message::Navigate(Surface::Activity)),
                    (272, Message::Navigate(Surface::Appearance)),
                ]);
            }
            Surface::Appearance | Surface::Settings => {
                controls.extend(
                    Appearance::ALL
                        .iter()
                        .enumerate()
                        .map(|(i, a)| (220 + i, Message::Appearance(*a))),
                );
                controls.extend([
                    (223, Message::Density(Density::Comfortable)),
                    (224, Message::Density(Density::Compact)),
                ]);
            }
            Surface::Editor | Surface::Focus => {
                controls.extend((0..3).map(|i| (250 + i, Message::DemoDocument(i))));
                controls.extend((0..3).map(|i| (253 + i, Message::DemoDocument(i))));
            }
            Surface::NewTask => controls.push((230, Message::Activate)),
            Surface::Tools => controls.extend(self.plugin_controls()),
            Surface::Architecture => controls.extend([
                (240, Message::GraphMode(false)),
                (241, Message::GraphMode(true)),
            ]),
            _ => {}
        }
        controls
    }
    /// Entry focus order follows the rendered order: header, welcome band,
    /// recents (grouped rows), then the start pane and the inspector.
    #[expect(
        clippy::too_many_lines,
        reason = "entry focus order mirrors the rendered canvas layout"
    )]
    fn entry_controls(&self) -> Vec<(usize, Message)> {
        if self.surface == Surface::NewProject {
            let mut controls = vec![(213, Message::Command)];
            if !self.busy && !self.closing {
                controls.push((275, Message::Navigate(Surface::Tools)));
            }
            controls.push((272, Message::Navigate(Surface::Settings)));
            if self.project_available() {
                controls.extend([
                    (290, Message::Activate),
                    (291, Message::Activate),
                    (292, Message::ChooseFolder),
                    (293, Message::CreateProject),
                ]);
            }
            if !self.busy && !self.closing {
                controls.push((294, Message::Navigate(Surface::Start)));
            }
            return controls;
        }
        // Same predicate as the header's Plugins button.
        let mut controls = vec![(213, Message::Command)];
        if !self.busy && !self.closing {
            controls.push((275, Message::Navigate(Surface::Tools)));
        }
        controls.push((272, Message::Navigate(Surface::Settings)));
        if let Some(action) = self.resume_action() {
            controls.push((270, action));
        }
        if self.demo {
            controls.push((284, Message::Activate));
            if self.language_filter_enabled() {
                controls.push((start::LANGUAGE_FILTER, Message::LanguageFilter));
            }
            controls.extend(
                self.demo_rows()
                    .into_iter()
                    .map(|(i, _)| (400 + i * 2, Message::DemoNotice)),
            );
            if self.selected_demo().is_some() {
                controls.extend([
                    (285, Message::DemoNotice),
                    (start::MORE, Message::StartMore),
                ]);
                if self.start_more {
                    controls.extend([
                        (start::PIN, Message::DemoNotice),
                        (286, Message::DemoNotice),
                        (start::REMOVE, Message::DemoNotice),
                    ]);
                }
            }
            controls.extend([
                (274, Message::Navigate(Surface::NewProject)),
                (273, Message::ChooseFolder),
            ]);
            if self.manual_path {
                controls.extend([(2, Message::Activate), (3, Message::Select)]);
            }
            return controls;
        }
        let available = self.project_available();
        if !available {
            return controls;
        }
        // The filters sit in the recents header, above the history notice.
        if self.recent_filter_enabled() {
            controls.push((284, Message::Activate));
        }
        if self.language_filter_enabled() {
            controls.push((start::LANGUAGE_FILTER, Message::LanguageFilter));
        }
        if self.history_error.is_some() {
            controls.extend([
                (280, Message::History(HistoryAction::Load)),
                (281, Message::ResetConfirmation(true)),
            ]);
            if self.reset_confirmation {
                controls.extend([
                    (282, Message::History(HistoryAction::Reset)),
                    (283, Message::ResetConfirmation(false)),
                ]);
            }
        }
        for (_, i, entry) in self.ordered_recent() {
            controls.push((400 + i * 2, Message::OpenRecent(entry.path.clone())));
        }
        if let Some(entry) = self.selected_recent() {
            // An unreadable folder cannot be opened from the inspector.
            if !matches!(self.facts.get(&entry.path), Some(Err(_))) {
                controls.push((285, Message::OpenRecent(entry.path.clone())));
            }
            controls.push((start::MORE, Message::StartMore));
            if self.start_more {
                controls.push((
                    start::PIN,
                    Message::History(HistoryAction::Pin(entry.path.clone(), !entry.pinned)),
                ));
                if self.facts.contains_key(&entry.path) {
                    controls.push((286, Message::Rescan(entry.path.clone())));
                }
                controls.push((
                    start::REMOVE,
                    Message::History(HistoryAction::Remove(entry.path.clone())),
                ));
            }
        }
        controls.extend([
            (274, Message::Navigate(Surface::NewProject)),
            (273, Message::ChooseFolder),
        ]);
        if self.manual_path {
            controls.extend([(2, Message::Activate), (3, Message::Select)]);
        }
        controls
    }
    fn control<'a>(
        &self,
        index: usize,
        label: &'a str,
        message: Option<Message>,
    ) -> iced::widget::Button<'a, Message> {
        self.styled_control(index, label, message, ButtonRole::Secondary)
    }
    fn styled_control<'a>(
        &self,
        index: usize,
        label: &'a str,
        message: Option<Message>,
        role: ButtonRole,
    ) -> iced::widget::Button<'a, Message> {
        let focused = self.focus == Some(index);
        let p = self.appearance.palette();
        let kind = match index {
            273 | 292 => Some(icons::Kind::Folder),
            274 => Some(icons::Kind::Plus),
            272 => Some(icons::Kind::Settings),
            213 => Some(icons::Kind::Search),
            276 => Some(icons::Kind::Repository),
            270 => Some(icons::Kind::Activity),
            _ => None,
        };
        let mut content = iced::widget::row![]
            .spacing(8)
            .align_y(iced::Alignment::Center);
        if let Some(kind) = kind {
            content = content.push(icons::icon(kind));
        }
        content = content.push(iced::widget::text(label).size(14));
        button(content)
            .padding(self.density.control_padding())
            .on_press_maybe(message)
            .style(move |_, status| crate::design::button_style(p, role, focused, status))
    }
    fn command_matches(&self) -> Vec<Surface> {
        let query = self.command.trim().to_lowercase();
        Surface::ALL
            .iter()
            .copied()
            .filter(|s| {
                s.title().to_lowercase().contains(&query) || s.code().to_lowercase() == query
            })
            .collect()
    }
    fn restore_visible_focus(&mut self) {
        if self
            .focus
            .is_some_and(|id| !self.controls().iter().any(|(i, _)| *i == id))
        {
            self.focus = if matches!(self.surface, Surface::Settings | Surface::Appearance) {
                None
            } else {
                Some(213)
            };
        }
    }
    fn cancel_picker(&self) {
        if let Some(picker) = &self.picker {
            picker.cancel.store(true, Ordering::Relaxed);
        }
    }
    fn choose_folder(&mut self) -> Task<Message> {
        if !self.entry() || !self.project_available() {
            return Task::none();
        }
        if self.demo {
            self.workspace_error = Some(DEMO_REFUSAL.into());
            return self.update(Message::DemoNotice);
        }
        self.picker_parent = self.surface == Surface::NewProject;
        self.picker_serial += 1;
        let id = self.picker_serial;
        let cancel = Arc::new(AtomicBool::new(false));
        let flag = cancel.clone();
        let (send, receive) = iced::futures::channel::oneshot::channel();
        let spawn = std::thread::Builder::new()
            .name("ox-folder-picker".into())
            .spawn(move || {
                let result = folder_picker::choose(&flag);
                let _ = send.send(result);
            });
        if let Err(error) = spawn {
            self.picker_error = Some(format!(
                "Não foi possível abrir o seletor: {error}. Digite o caminho manualmente."
            ));
            if !self.picker_parent {
                self.manual_path = true;
            }
            let id = if self.picker_parent { 291 } else { 2 };
            self.focus = Some(id);
            return Task::batch([
                iced::widget::operation::focus(if self.picker_parent {
                    "project-parent"
                } else {
                    "workspace"
                }),
                self.reveal(id),
            ]);
        }
        self.picker = Some(folder_picker::Request {
            id,
            generation: self.generation,
            cancel,
        });
        // Opening/cancelling a dialog never modifies domain or draft state.
        Task::perform(
            async move {
                receive.await.unwrap_or_else(|_| {
                    Err("O seletor terminou sem uma resposta. Digite o caminho manualmente.".into())
                })
            },
            move |result| Message::FolderChosen(id, result),
        )
    }
    fn launch(&mut self, action: Action, mode: &'static str) -> Task<Message> {
        if self.demo {
            return self.update(Message::DemoNotice);
        }
        if self.busy || self.closing {
            return Task::none();
        }
        self.cancel_picker();
        self.busy = true;
        self.generation += 1;
        let generation = self.generation;
        self.cancel.store(false, Ordering::Relaxed);
        self.status = match action {
            Action::Start => "Em execução: tarefa controlada; prazo do subprocesso de 10 segundos. Cancelar solicita término observado.",
            Action::Verify => "Verificando a tentativa atual; prazo do subprocesso de 10 segundos…",
            Action::Refresh => "Observando os inputs atuais…",
        }.into();
        let controller = self.controller.clone();
        let cancel = self.cancel.clone();
        let (send, receive) = iced::futures::channel::oneshot::channel();
        let spawn = std::thread::Builder::new()
            .name("ox-local-task".into())
            .spawn(move || {
                let result = controller
                    .lock()
                    .map_err(|_| "Worker state unavailable".to_owned())
                    .and_then(|mut c| {
                        match action {
                            Action::Start => c.execute(mode, cancel),
                            Action::Verify => c.verify_cancellable(true, &cancel),
                            Action::Refresh => c.verify(false),
                        }
                        .map_err(|e| e.to_string())
                    });
                let _ = send.send(result);
            });
        if let Err(e) = spawn {
            self.busy = false;
            self.status = e.to_string();
            return Task::none();
        }
        Task::perform(
            async move {
                receive
                    .await
                    .unwrap_or_else(|_| Err("Worker terminated unexpectedly".into()))
            },
            move |result| Message::Done(generation, action, result),
        )
    }
    #[expect(
        clippy::too_many_lines,
        reason = "Exhaustive UI message dispatch delegates domain work to Controller"
    )]
    fn update(&mut self, message: Message) -> Task<Message> {
        match message {
            Message::Navigate(surface) if dock::DOCK_TOOLS.contains(&surface) => {
                // Tool windows dock below the active document instead of replacing it.
                self.menu = None;
                if self.entry() || matches!(self.surface, Surface::Settings | Surface::Appearance) {
                    let _ = self.update(Message::Navigate(Surface::Project));
                }
                self.dock_open = true;
                self.dock_tool = surface;
                if self.command_open {
                    self.command_open = false;
                    self.command.clear();
                    self.focus = Some(213);
                }
                self.restore_visible_focus();
            }
            Message::GoBack | Message::GoForward => {
                let back = matches!(message, Message::GoBack);
                let (from, to) = if back {
                    (&mut self.back_stack, &mut self.forward_stack)
                } else {
                    (&mut self.forward_stack, &mut self.back_stack)
                };
                let Some(target) = from.pop() else {
                    return Task::none();
                };
                to.push(self.surface);
                let (kept_back, kept_forward) =
                    (self.back_stack.clone(), self.forward_stack.clone());
                let task = self.update(Message::Navigate(target));
                self.back_stack = kept_back;
                self.forward_stack = kept_forward;
                return task;
            }
            Message::Navigate(surface) => {
                if surface != self.surface {
                    self.back_stack.push(self.surface);
                    if self.back_stack.len() > 50 {
                        self.back_stack.remove(0);
                    }
                    self.forward_stack.clear();
                }
                self.menu = None;
                self.cancel_picker();
                if let Some(flag) = &self.project_request {
                    flag.store(true, Ordering::Relaxed);
                }
                if surface == Surface::NewProject {
                    self.workspace_error = None;
                    self.picker_error = None;
                }
                if surface == Surface::Start && self.surface == Surface::NewProject {
                    self.workspace_error = None;
                    self.picker_error = None;
                }

                let settings = |s| matches!(s, Surface::Settings | Surface::Appearance);
                if settings(surface) && !settings(self.surface) {
                    self.settings_origin = Some(SettingsOrigin {
                        appearance: self.appearance,
                        density: self.density,
                        reduced_motion: self.reduced_motion,
                        surface: self.surface,
                    });
                    self.settings_page = settings::Page::General;
                    self.settings_query.clear();
                    self.shortcut_query.clear();
                    self.shortcut_category = None;
                    // Keyboard users land on the open page's tree entry.
                    self.focus = Some(settings::Page::General.category().1.id);
                } else if !settings(surface)
                    && let Some(origin) = self.settings_origin.take()
                {
                    self.appearance = origin.appearance;
                    self.density = origin.density;
                    self.reduced_motion = origin.reduced_motion;
                }
                self.surface = surface;
                if self.command_open {
                    self.command_open = false;
                    self.command.clear();
                    // Back to the go-to field, except in Settings, whose
                    // keyboard entry point is the open page's tree entry.
                    if !settings(surface) {
                        self.focus = Some(213);
                    }
                }
                self.navigation_drag = false;
                if surface == Surface::Focus {
                    self.navigation_open = false;
                }
                if self.entry() || settings(surface) || surface == Surface::Focus {
                    self.navigation_transition = None;
                }
                if self.entry() {
                    self.focus = Some(if surface == Surface::NewProject {
                        290
                    } else {
                        273
                    });
                }
                self.restore_visible_focus();
                if surface == Surface::NewProject {
                    return Task::batch([
                        iced::widget::operation::focus("project-name"),
                        iced::widget::operation::snap_to(
                            "main",
                            iced::widget::scrollable::RelativeOffset::START,
                        ),
                    ]);
                }
                return Task::batch([
                    iced::widget::operation::snap_to(
                        "main",
                        iced::widget::scrollable::RelativeOffset::START,
                    ),
                    self.scan_next(),
                ]);
            }
            Message::SaveSettings | Message::BackSettings => {
                if let Some(origin) = self.settings_origin.take() {
                    if matches!(message, Message::BackSettings) {
                        self.appearance = origin.appearance;
                        self.density = origin.density;
                        self.reduced_motion = origin.reduced_motion;
                    }
                    return self.update(Message::Navigate(origin.surface));
                }
            }
            Message::ApplySettings => {
                if let Some(origin) = &mut self.settings_origin {
                    origin.appearance = self.appearance;
                    origin.density = self.density;
                    origin.reduced_motion = self.reduced_motion;
                    // Apply disappears once nothing differs; keep focus on the footer.
                    if self.focus == Some(settings::APPLY) {
                        self.focus = Some(226);
                    }
                }
            }
            Message::RestoreSettings if self.settings_origin.is_some() => {
                self.appearance = Appearance::default();
                self.density = Density::default();
                self.reduced_motion = false;
                self.navigation_transition = None;
                if self.focus == Some(settings::RESTORE) {
                    self.focus = Some(220);
                }
            }
            Message::SettingsPage(page) if self.settings_origin.is_some() => {
                self.settings_page = page;
                self.restore_visible_focus();
                return iced::widget::operation::snap_to(
                    "main",
                    iced::widget::scrollable::RelativeOffset::START,
                );
            }
            Message::SettingsQuery(query) => {
                self.settings_query = query;
                self.focus = Some(settings::SEARCH);
            }
            Message::ShortcutQuery(query) => {
                self.shortcut_query = query;
                self.focus = Some(settings::SHORTCUT_SEARCH);
            }
            Message::ShortcutCategory => {
                self.shortcut_category = settings::next_shortcut_category(self.shortcut_category);
            }
            Message::SettingsPlugins => {
                // Leaving through a link keeps the previewed preferences, as OK does.
                if let Some(origin) = &mut self.settings_origin {
                    origin.appearance = self.appearance;
                    origin.density = self.density;
                    origin.reduced_motion = self.reduced_motion;
                }
                self.settings_origin = None;
                return self.update(Message::Navigate(Surface::Tools));
            }
            Message::PluginTab(tab) if tab < plugins::TABS.len() => {
                self.plugin_tab = tab;
                self.focus = Some(plugins::TAB_BASE + tab);
            }
            Message::PluginSelect(index) if self.demo && index < demo::PLUGINS.len() => {
                self.plugin_selected = index;
                self.plugin_detail_tab = 0;
                self.focus = Some(plugins::ROW_BASE + index);
            }
            Message::PluginDetailTab(tab) if tab < plugins::DETAIL_TABS.len() => {
                self.plugin_detail_tab = tab;
                self.focus = Some(plugins::DETAIL_TAB_BASE + tab);
            }
            Message::PluginQuery(query) => self.plugin_query = query,
            Message::DemoNotice => {
                self.status = format!("{}: a ação não altera nada nesta sessão.", demo::LABEL);
            }
            Message::LanguageFilter => {
                self.language_filter = self.next_language_filter();
                self.focus = Some(start::LANGUAGE_FILTER);
                return self.scan_next();
            }
            Message::StartMore if self.demo || self.project_available() => {
                self.start_more = !self.start_more;
                self.focus = Some(start::MORE);
            }
            Message::SelectRecent(path)
                if self.demo
                    && demo::RECENTS
                        .iter()
                        .any(|recent| std::path::Path::new(recent.path) == path) =>
            {
                self.start_selection = Some(path);
            }
            Message::SelectRecent(path) => {
                if self.surface == Surface::Start
                    && self.project_available()
                    && self.recent.iter().any(|e| e.path == path)
                {
                    self.start_selection = Some(path);
                    return self.scan_next();
                }
            }
            Message::FactsDone(serial, path, result) => {
                if self
                    .facts_request
                    .as_ref()
                    .is_some_and(|request| request.serial == serial && request.path == path)
                {
                    self.facts_request = None;
                    self.facts.insert(path, result);
                    return self.scan_next();
                }
            }
            Message::Rescan(path) if !self.closing => {
                self.facts.remove(&path);
                if let Some(request) = self.facts_request.take() {
                    request.cancel.store(true, Ordering::Relaxed);
                }
                self.start_selection = Some(path);
                return self.scan_next();
            }
            Message::Dropped(path)
                if self.surface == Surface::Start && self.project_available() =>
            {
                match path.to_str() {
                    Some(text) => {
                        let _ = self.update(Message::Path(text.into()));
                        return self.update(Message::Select);
                    }
                    None => {
                        self.workspace_error =
                            Some("O caminho solto não é UTF-8; escolha outra pasta.".into());
                    }
                }
            }
            Message::Appearance(appearance) => self.appearance = appearance,
            Message::CycleAppearance => self.appearance = self.appearance.next(),
            Message::Density(density) => self.density = density,
            Message::CycleDensity => self.density = self.density.next(),
            Message::Navigation => {
                self.cancel_picker();
                self.navigation_drag = false;
                self.toggle_sidebar(Instant::now());
                // Collapsing the explorer hands focus inside it to the rail
                // toggle that reopens it, as in the canvas activity bar.
                let hidden = self
                    .focus
                    .is_some_and(|id| !self.controls().iter().any(|(c, _)| *c == id));
                if hidden && !self.navigation_open && !self.entry() {
                    self.focus = Some(chrome::RAIL_EXPLORER);
                }
                self.restore_visible_focus();
            }
            Message::NavigationFrame(at) => self.advance_sidebar(at),
            Message::ToggleReducedMotion => {
                self.reduced_motion = !self.reduced_motion;
                self.navigation_transition = None;
            }
            Message::Resize(width) => {
                self.width = width;
                self.navigation_drag = false;
                self.restore_visible_focus();
                return self.reveal_navigation_focus();
            }
            Message::SidebarStart(offset) => {
                self.navigation_grab = if offset.is_finite() {
                    offset.clamp(0.0, 6.0)
                } else {
                    0.0
                };
                self.navigation_drag = self.navigation_open
                    && self.navigation_transition.is_none()
                    && !self.entry()
                    && !self.command_open;
            }
            Message::SidebarMove(x) => {
                if self.navigation_drag && x.is_finite() {
                    self.navigation_width =
                        (x - self.navigation_grab).clamp(200.0, self.sidebar_max());
                }
            }
            Message::SidebarEnd => self.navigation_drag = false,
            Message::SidebarAdjust(delta) => {
                self.navigation_drag = false;
                self.navigation_open = true;
                self.navigation_transition = None;
                self.navigation_width = (self.navigation_width.clamp(200.0, self.sidebar_max())
                    + delta)
                    .clamp(200.0, self.sidebar_max());
                self.restore_visible_focus();
                return self.reveal_navigation_focus();
            }
            Message::Command => {
                self.menu = None;
                self.navigation_drag = false;
                self.navigation_transition = None;
                self.cancel_picker();
                self.return_focus = self.focus;
                self.command_open = true;
                self.command.clear();
                self.command_selection = 0;
                self.focus = Some(300);
                return iced::widget::operation::focus("command");
            }
            Message::CommandInput(query) => {
                self.command = query;
                self.command_selection = 0;
            }
            Message::CommandGo => {
                if let Some(surface) = self.command_matches().get(self.command_selection).copied() {
                    return self.update(Message::Navigate(surface));
                }
            }
            Message::CommandMove(backwards) if self.menu.is_some() => {
                let controls = self.controls();
                if !controls.is_empty() {
                    let position = controls.iter().position(|(id, _)| Some(*id) == self.focus);
                    let next = match (position, backwards) {
                        (Some(p), false) => (p + 1) % controls.len(),
                        (Some(p), true) => (p + controls.len() - 1) % controls.len(),
                        (None, false) => 0,
                        (None, true) => controls.len() - 1,
                    };
                    self.focus = Some(controls[next].0);
                }
            }
            Message::CommandMove(backwards) if self.command_open => {
                let count = self.command_matches().len();
                if count > 0 {
                    self.command_selection = if backwards {
                        (self.command_selection + count - 1) % count
                    } else {
                        (self.command_selection + 1) % count
                    };
                }
            }
            Message::Escape => {
                self.navigation_drag = false;
                if self.menu.is_some() {
                    return self.toggle_menu(None);
                }
                if self.command_open {
                    self.command_open = false;
                    self.focus = self.return_focus.take();
                    self.restore_visible_focus();
                } else if matches!(self.surface, Surface::Settings | Surface::Appearance) {
                    return self.update(Message::BackSettings);
                } else if self.surface == Surface::NewProject && !self.busy {
                    return self.update(Message::Navigate(Surface::Start));
                }
            }
            Message::ProjectName(name) if self.project_available() => {
                self.project_name = name;
                self.workspace_error = None;
                self.focus = Some(290);
            }
            Message::ProjectParent(parent) if !self.busy && !self.closing => {
                self.cancel_picker();
                self.project_parent = parent;
                self.workspace_error = None;
                self.focus = Some(291);
            }
            Message::CreateProject if self.surface == Surface::NewProject => {
                return self.open_project(true);
            }
            Message::OpenRecent(path)
                if self.project_available() && self.surface == Surface::Start =>
            {
                self.path = path.to_str().expect("history accepts only UTF-8").into();
                self.selected = false;
                self.result = false;
                return self.open_project(false);
            }
            Message::History(action) => return self.history(action),
            Message::ResetConfirmation(confirm) if !self.history_busy => {
                self.reset_confirmation = confirm;
            }
            Message::HistoryDone(id, result) if self.history_busy && id == self.history_serial => {
                self.history_busy = false;
                match result {
                    Ok(paths) => {
                        self.recent = paths;
                        self.history_error = None;
                    }
                    Err(error) => self.history_error = Some(error),
                }
                self.restore_visible_focus();
                if self.closing && !self.busy && self.picker.is_none() {
                    return iced::exit();
                }
                return self.scan_next();
            }
            Message::ProjectDone(id, outcome)
                if self.busy && id == self.generation && self.project_request.is_some() =>
            {
                self.busy = false;
                let canceled = self
                    .project_request
                    .take()
                    .expect("checked request")
                    .load(Ordering::Relaxed);
                if let Some(history) = outcome.history {
                    match history {
                        Ok(paths) => {
                            self.recent = paths;
                            self.history_error = None;
                        }
                        Err(error) => {
                            self.history_error = Some(format!(
                                "O projeto foi aberto, mas o histórico não foi salvo: {error}"
                            ));
                        }
                    }
                }
                self.selected = outcome.result.is_ok() && !canceled;
                if self.selected {
                    self.path = outcome
                        .canonical
                        .expect("successful open has canonical path")
                        .to_str()
                        .expect("canonical UTF-8 validated by store or selection")
                        .into();
                    self.surface = Surface::Tasks;
                    self.workspace_error = None;
                } else {
                    let mut error = outcome
                        .result
                        .as_ref()
                        .err()
                        .cloned()
                        .unwrap_or_else(|| "Abertura cancelada".into());
                    if let Some(created) = outcome.created {
                        let _ = write!(
                            error,
                            ". A pasta foi criada e preservada em {}. Abra-a como pasta existente; não repita a criação.",
                            created.display()
                        );
                    }
                    self.workspace_error = Some(error);
                }
                self.status = outcome
                    .result
                    .unwrap_or_else(|e| format!("UNVERIFIED — {e}"));
                self.restore_visible_focus();
                if self.closing && self.picker.is_none() && !self.history_busy {
                    return iced::exit();
                }
            }
            Message::Draft(draft) => self.draft = draft,
            Message::DemoDocument(index) if index < 3 => self.demo_document = index,
            Message::Menu(menu) => return self.toggle_menu(menu),
            Message::MenuItem(id) => return self.run_menu_item(id),
            Message::Dock => {
                self.menu = None;
                self.dock_open = !self.dock_open;
                self.restore_visible_focus();
            }
            Message::OpenFolder => {
                let navigate = self.update(Message::Navigate(Surface::Start));
                return Task::batch([navigate, self.choose_folder()]);
            }
            Message::RecentFilter(filter) => {
                self.recent_filter = filter;
                self.focus = Some(284);
            }
            Message::GraphMode(exploratory) => self.graph_exploratory = exploratory,
            Message::Scroll(y) => {
                return iced::widget::operation::scroll_by(
                    "main",
                    iced::widget::scrollable::AbsoluteOffset { x: 0.0, y },
                );
            }
            Message::Focus(backwards) => {
                let controls = self.controls();
                // A menu with no available action has nothing to focus.
                if controls.is_empty() {
                    return Task::none();
                }
                let position = controls.iter().position(|(id, _)| Some(*id) == self.focus);
                let next = match (position, backwards) {
                    (Some(p), false) => (p + 1) % controls.len(),
                    (Some(p), true) => (p + controls.len() - 1) % controls.len(),
                    (None, false) => 0,
                    (None, true) => controls.len() - 1,
                };
                self.focus = Some(controls[next].0);
                let target = match self.focus {
                    Some(2) => "workspace",
                    Some(230) => "task-draft",
                    Some(300) => "command",
                    Some(290) => "project-name",
                    Some(291) => "project-parent",
                    Some(284) => "recent-filter",
                    Some(plugins::SEARCH) => "plugin-search",
                    Some(settings::SEARCH) => "settings-search",
                    Some(settings::SHORTCUT_SEARCH) => "shortcut-search",
                    _ => "no-text-input",
                };
                let focus = iced::widget::operation::focus(target);
                if self.entry() || matches!(self.surface, Surface::Settings | Surface::Appearance) {
                    let select = self.focus_selects();
                    return Task::batch([focus, self.reveal(controls[next].0), select]);
                }
                if self.surface == Surface::Start
                    && self
                        .focus
                        .is_some_and(|id| matches!(id, 2 | 3 | 273 | 270..=272))
                {
                    return Task::batch([
                        focus,
                        iced::widget::operation::snap_to(
                            "main",
                            if self.focus.is_some_and(|id| (270..=272).contains(&id)) {
                                iced::widget::scrollable::RelativeOffset::END
                            } else {
                                iced::widget::scrollable::RelativeOffset::START
                            },
                        ),
                    ]);
                }
                if self.focus.is_some_and(|id| (100..127).contains(&id)) {
                    return Task::batch([focus, self.reveal_navigation_focus()]);
                }
                if self.surface == Surface::Tools
                    && let Some(id) = self
                        .focus
                        .filter(|id| (plugins::TAB_BASE..plugins::TAB_BASE + 3).contains(id))
                {
                    // Plugin tabs scroll into view in the stacked composition.
                    return Task::batch([focus, self.reveal(id)]);
                }
                return focus;
            }
            Message::InputFocused(id) => {
                // Mouse focus and explicit non-submitting Enter must agree with
                // the same traversal order used by keyboard button activation.
                if self.controls().iter().any(|(control, _)| *control == id) {
                    self.focus = Some(id);
                }
            }
            Message::Activate => {
                if let Some((_, action)) = self.controls().into_iter().find(|(id, _)| {
                    Some(*id) == self.focus
                        && ![
                            2,
                            230,
                            284,
                            290,
                            291,
                            300,
                            plugins::SEARCH,
                            settings::SEARCH,
                            settings::SHORTCUT_SEARCH,
                        ]
                        .contains(id)
                }) {
                    return self.update(action);
                }
            }
            Message::Toggle => self.details = !self.details,
            Message::ChooseFolder => return self.choose_folder(),
            Message::FolderChosen(id, result) => {
                if self.picker.as_ref().is_none_or(|p| p.id != id) {
                    return Task::none();
                }
                let picker = self.picker.take().expect("matching request");
                let current = !picker.cancel.load(Ordering::Relaxed)
                    && picker.generation == self.generation
                    && self.surface
                        == if self.picker_parent {
                            Surface::NewProject
                        } else {
                            Surface::Start
                        }
                    && !self.busy
                    && !self.closing;
                if self.closing && !self.busy {
                    return iced::exit();
                }
                if !current {
                    return Task::none();
                }
                match result {
                    Ok(Some(path)) if self.picker_parent => {
                        self.project_parent = path;
                        self.focus = Some(293);
                        return Task::batch([
                            iced::widget::operation::focus("no-text-input"),
                            self.reveal(293),
                        ]);
                    }
                    Ok(Some(path)) => {
                        let _ = self.update(Message::Path(path));
                        return self.update(Message::Select);
                    }
                    Ok(None) => {}
                    Err(error) => {
                        self.picker_error = Some(error);
                        if !self.picker_parent {
                            self.manual_path = true;
                            self.focus = Some(2);
                            return Task::batch([
                                iced::widget::operation::focus("workspace"),
                                self.reveal(2),
                            ]);
                        }
                    }
                }
                let id = if self.picker_parent { 291 } else { 273 };
                self.focus = Some(id);
                return Task::batch([
                    iced::widget::operation::focus(if self.picker_parent {
                        "project-parent"
                    } else {
                        "no-text-input"
                    }),
                    self.reveal(id),
                ]);
            }
            Message::Path(path) if !self.busy && !self.closing => {
                self.cancel_picker();
                self.picker_error = None;
                self.generation += 1;
                self.path = path;
                self.focus = Some(2);
                self.selected = false;
                self.workspace_error = None;
                self.result = false;
                self.status = "UNVERIFIED — valide o diretório do projeto".into();
            }
            Message::Select if self.project_available() => {
                self.cancel_picker();
                self.selected = false;
                self.workspace_error = None;
                self.result = false;
                return self.open_project(false);
            }
            Message::Start(mode) if self.selected && !self.busy => {
                self.result = false;
                return self.launch(Action::Start, mode);
            }
            Message::Verify if self.result => return self.launch(Action::Verify, ""),
            Message::Refresh if self.result => return self.launch(Action::Refresh, ""),
            Message::Cancel if self.busy => {
                self.cancel.store(true, Ordering::Relaxed);
                if let Some(flag) = &self.project_request {
                    flag.store(true, Ordering::Relaxed);
                }
                self.status =
                    "Cancelamento solicitado; aguardando o término observado do processo supervisionado."
                        .into();
            }
            Message::Close => {
                self.cancel_picker();
                if let Some(request) = self.facts_request.take() {
                    request.cancel.store(true, Ordering::Relaxed);
                }
                self.closing = true;
                self.cancel.store(true, Ordering::Relaxed);
                if let Some(flag) = &self.project_request {
                    flag.store(true, Ordering::Relaxed);
                }
                if !self.busy && !self.history_busy && self.picker.is_none() {
                    return iced::exit();
                }
                self.status = "Encerrando: aguardando o término do trabalho supervisionado…".into();
            }
            Message::Done(g, action, result) if g == self.generation && self.busy => {
                self.busy = false;
                if matches!(action, Action::Start) {
                    self.result = result.is_ok();
                }
                self.status = result.unwrap_or_else(|e| format!("UNVERIFIED — {e}"));
                self.restore_visible_focus();
                if self.closing && self.picker.is_none() {
                    return iced::exit();
                }
            }
            _ => {}
        }
        Task::none()
    }
}
/// Which global shortcuts a window accepts.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum KeyScope {
    /// Workbench: every shortcut.
    Workbench,
    /// Entry surfaces (S01, S02): the go-to palette (Ctrl+K) only.
    Hub,
    /// Forms and preferences: no Ctrl shortcuts.
    Form,
}
fn map_event(event: iced::Event, status: iced::event::Status, scope: KeyScope) -> Option<Message> {
    if let iced::Event::Window(iced::window::Event::Resized(size)) = &event {
        return Some(Message::Resize(size.width));
    }
    if let iced::Event::Window(iced::window::Event::FileDropped(path)) = &event {
        return SHORTCUTS
            .iter()
            .any(|shortcut| matches!(shortcut.binding, Binding::DroppedFolder))
            .then(|| Message::Dropped(path.clone()));
    }
    match &event {
        iced::Event::Mouse(
            iced::mouse::Event::ButtonReleased(iced::mouse::Button::Left)
            | iced::mouse::Event::CursorLeft,
        )
        | iced::Event::Window(iced::window::Event::Unfocused) => {
            return Some(Message::SidebarEnd);
        }
        _ => {}
    }
    if let iced::Event::Keyboard(iced::keyboard::Event::KeyPressed { key, modifiers, .. }) = event {
        // The listed shortcuts are the only keyboard bindings.
        return SHORTCUTS
            .iter()
            .find_map(|shortcut| shortcut.binding.key(&key, modifiers, status, scope));
    }
    None
}

const fn map_drag(event: &iced::Event) -> Option<Message> {
    match event {
        iced::Event::Mouse(iced::mouse::Event::CursorMoved { position }) => {
            Some(Message::SidebarMove(position.x))
        }
        _ => None,
    }
}

/// Initials of the local account for the title-bar profile badge: the
/// account's full name from the passwd entry when present, else its login.
fn profile_initials() -> String {
    // The real uid from /proc, so a launcher's environment cannot change it.
    let uid = std::fs::read_to_string("/proc/self/status")
        .ok()
        .and_then(|status| {
            status
                .lines()
                .find_map(|line| line.strip_prefix("Uid:"))
                .and_then(|ids| ids.split_whitespace().next().map(str::to_owned))
        })
        .unwrap_or_default();
    let full = std::fs::read_to_string("/etc/passwd")
        .ok()
        .and_then(|passwd| {
            passwd.lines().find_map(|line| {
                let fields: Vec<&str> = line.split(':').collect();
                (fields.len() > 4 && fields[2] == uid).then(|| {
                    let gecos = fields[4].split(',').next().unwrap_or("").trim();
                    if gecos.is_empty() { fields[0] } else { gecos }.to_owned()
                })
            })
        })
        .unwrap_or_default();
    let words: Vec<&str> = full.split_whitespace().collect();
    let initials: String = match words.as_slice() {
        [] => String::new(),
        [one] => one.chars().take(2).collect(),
        [first, .., last] => first.chars().take(1).chain(last.chars().take(1)).collect(),
    };
    initials.to_uppercase()
}

/// # Errors
/// Returns the Iced initialization or event-loop error when the native desktop cannot run.
pub fn run() -> Result {
    iced::application(Desktop::initialize, Desktop::update, Desktop::view)
        .title(Desktop::window_title)
        .window_size((1280.0, 820.0))
        .default_font(crate::design::UI_FONT)
        .font(include_bytes!("../assets/fonts/IBMPlexSans-Regular.ttf").as_slice())
        .font(include_bytes!("../assets/fonts/IBMPlexSans-SemiBold.ttf").as_slice())
        .font(include_bytes!("../assets/fonts/IBMPlexMono-Regular.ttf").as_slice())
        .theme(|s: &Desktop| s.appearance.theme())
        .exit_on_close_request(false)
        .subscription(|s: &Desktop| {
            iced::Subscription::batch([
                iced::window::close_requests().map(|_| Message::Close),
                // Both entry surfaces show the go-to field with its Ctrl+K hint.
                if s.entry() {
                    iced::event::listen_with(|event, status, _| {
                        map_event(event, status, KeyScope::Hub)
                    })
                } else if matches!(s.surface, Surface::Settings | Surface::Appearance) {
                    iced::event::listen_with(|event, status, _| {
                        map_event(event, status, KeyScope::Form)
                    })
                } else {
                    iced::event::listen_with(|event, status, _| {
                        map_event(event, status, KeyScope::Workbench)
                    })
                },
                if s.navigation_drag {
                    iced::event::listen_with(|event, _, _| map_drag(&event))
                } else {
                    iced::Subscription::none()
                },
                if s.navigation_transition.is_some() {
                    iced::window::frames().map(Message::NavigationFrame)
                } else {
                    iced::Subscription::none()
                },
            ])
        })
        .run()
}

#[cfg(test)]
mod tests {
    use super::*;
    fn pending_ui() -> Desktop {
        Desktop {
            picker: Some(folder_picker::Request {
                id: 5,
                generation: 8,
                cancel: Arc::new(AtomicBool::new(false)),
            }),
            picker_serial: 5,
            generation: 8,
            selected: true,
            result: true,
            path: "/original".into(),
            status: "prior verification".into(),
            workspace_error: Some("prior error".into()),
            navigation_open: false,
            ..Desktop::default()
        }
    }
    #[test]
    fn preferences_save_and_back_restore_the_origin_without_domain_effects() {
        let mut ui = Desktop::default();
        let _ = ui.update(Message::Navigate(Surface::Settings));
        assert_eq!(
            ui.controls().iter().map(|(id, _)| *id).collect::<Vec<_>>(),
            vec![
                701, 700, 710, 711, 714, 715, 716, 717, 718, 220, 221, 222, 224, 223, 704, 225, 226
            ]
        );
        let _ = ui.update(Message::Appearance(Appearance::Dark));
        let _ = ui.update(Message::Density(Density::Compact));
        let _ = ui.update(Message::BackSettings);
        assert_eq!(ui.surface, Surface::Start);
        assert_eq!(ui.appearance, Appearance::Light);
        assert_eq!(ui.density, Density::Comfortable);
        let _ = ui.update(Message::Navigate(Surface::Settings));
        let _ = ui.update(Message::Appearance(Appearance::Dark));
        let _ = ui.update(Message::SaveSettings);
        assert_eq!(ui.surface, Surface::Start);
        assert_eq!(ui.appearance, Appearance::Dark);
        let _ = ui.update(Message::Navigate(Surface::Appearance));
        let _ = ui.update(Message::Appearance(Appearance::HighContrast));
        let _ = ui.update(Message::Escape);
        assert_eq!(ui.appearance, Appearance::Dark);
        assert_eq!(ui.surface, Surface::Start);
        assert_eq!(ui.controller.lock().unwrap().attempt, 0);
    }

    #[test]
    fn sidebar_drag_is_bounded_and_stops_without_domain_effects() {
        let mut ui = Desktop {
            surface: Surface::Editor,
            navigation_open: true,
            ..Desktop::default()
        };
        let _ = ui.update(Message::SidebarMove(400.0));
        assert_eq!(ui.sidebar_width(), 256.0);
        let _ = ui.update(Message::SidebarStart(3.0));
        let _ = ui.update(Message::SidebarMove(259.0));
        assert_eq!(ui.sidebar_width(), 256.0);
        let _ = ui.update(Message::SidebarMove(339.0));
        assert_eq!(ui.sidebar_width(), 336.0);
        let _ = ui.update(Message::SidebarEnd);
        let _ = ui.update(Message::SidebarStart(0.0));
        assert!(ui.navigation_drag);
        let _ = ui.update(Message::SidebarMove(900.0));
        assert_eq!(ui.sidebar_width(), 420.0);
        let _ = ui.update(Message::SidebarMove(-50.0));
        assert_eq!(ui.sidebar_width(), 200.0);
        let _ = ui.update(Message::SidebarMove(f32::NAN));
        assert_eq!(ui.sidebar_width(), 200.0);
        let _ = ui.update(Message::SidebarEnd);
        let _ = ui.update(Message::SidebarMove(320.0));
        assert_eq!(ui.sidebar_width(), 200.0);
        let _ = ui.update(Message::SidebarStart(0.0));
        let _ = ui.update(Message::Resize(640.0));
        assert!(!ui.navigation_drag);
        let _ = ui.update(Message::SidebarStart(0.0));
        let _ = ui.update(Message::Escape);
        assert!(!ui.navigation_drag);
        assert_eq!(ui.generation, 0);
        assert!(!ui.busy);
        assert!(!ui.selected);
    }
    #[test]
    fn rail_restores_width_and_keeps_navigation_keyboard_accessible() {
        let mut ui = Desktop {
            surface: Surface::Editor,
            navigation_width: 340.0,
            navigation_open: true,
            reduced_motion: true,
            ..Desktop::default()
        };
        assert!(
            Desktop::navigation_order()
                .iter()
                .all(|s| ui.controls().iter().any(|(id, _)| *id == s.id()))
        );
        let _ = ui.update(Message::Navigation);
        assert_eq!(ui.sidebar_width(), SIDEBAR_RAIL_WIDTH);
        // Collapsed, the activity rail keeps the explorer toggle and the
        // canvas destinations in the tab order.
        let ids: Vec<_> = ui.controls().into_iter().map(|(id, _)| id).collect();
        assert!(
            Desktop::rail_controls()
                .iter()
                .all(|(id, _)| ids.contains(id))
        );
        let _ = ui.update(Message::Navigation);
        assert_eq!(ui.sidebar_width(), 340.0);
        let _ = ui.update(Message::Resize(640.0));
        assert_eq!(ui.sidebar_width(), 314.0);
        let _ = ui.update(Message::Resize(1366.0));
        assert_eq!(ui.sidebar_width(), 340.0);
        let _ = ui.update(Message::Navigation);
        let _ = ui.update(Message::SidebarAdjust(-24.0));
        assert!(ui.navigation_open);
        assert_eq!(ui.sidebar_width(), 316.0);
        ui.focus = Some(Surface::Skills.id());
        let _ = ui.update(Message::Navigation);
        assert_eq!(ui.focus, Some(chrome::RAIL_EXPLORER));
    }
    #[test]
    fn sidebar_distributes_motion_across_the_115_ms_transition() {
        let mut ui = Desktop {
            navigation_open: true,
            ..Desktop::default()
        };
        let mut start = Instant::now();
        for (from, to) in [(1.0, 0.0), (0.0, 1.0)] {
            ui.toggle_sidebar(start);
            assert_eq!(ui.sidebar_openness(), from);
            // Sine easing covers about 15% and 85% at the two quarter points.
            ui.advance_sidebar(start + Duration::from_millis(29));
            assert!((0.14..0.16).contains(&(ui.sidebar_openness() - from).abs()));
            ui.advance_sidebar(start + Duration::from_millis(86));
            assert!((0.84..0.86).contains(&(ui.sidebar_openness() - from).abs()));
            ui.advance_sidebar(start + Duration::from_millis(114));
            assert!(ui.navigation_transition.is_some());
            start += Duration::from_millis(115);
            ui.advance_sidebar(start);
            assert_eq!(ui.sidebar_openness(), to);
            assert!(ui.navigation_transition.is_none());
        }
    }
    #[test]
    fn sidebar_reverses_from_the_visible_width_and_finishes_without_more_frames() {
        let mut ui = Desktop {
            surface: Surface::Editor,
            navigation_open: true,
            focus: Some(Surface::Tasks.id()),
            ..Desktop::default()
        };
        let start = Instant::now();
        ui.toggle_sidebar(start);
        assert_eq!(ui.sidebar_width(), 256.0);
        ui.advance_sidebar(start + SIDEBAR_TRANSITION_DURATION / 4);
        let early = ui.sidebar_width();
        let midpoint = start + SIDEBAR_TRANSITION_DURATION / 2;
        ui.advance_sidebar(midpoint);
        let before_reverse = ui.sidebar_width();
        assert!(SIDEBAR_RAIL_WIDTH < before_reverse && before_reverse < early && early < 256.0);

        ui.toggle_sidebar(midpoint);
        assert_eq!(ui.sidebar_width(), before_reverse);
        ui.advance_sidebar(start); // A queued frame from before the reversal has no effect.
        assert_eq!(ui.sidebar_width(), before_reverse);
        ui.advance_sidebar(midpoint + SIDEBAR_TRANSITION_DURATION / 2);
        assert!(before_reverse < ui.sidebar_width() && ui.sidebar_width() < 256.0);
        ui.advance_sidebar(midpoint + SIDEBAR_TRANSITION_DURATION);
        assert_eq!(ui.sidebar_width(), 256.0);
        assert!(ui.navigation_transition.is_none());
        assert_eq!(ui.focus, Some(Surface::Tasks.id()));
    }
    #[test]
    fn reduced_motion_from_the_view_menu_settles_the_sidebar_immediately() {
        let mut ui = Desktop {
            surface: Surface::Editor,
            navigation_open: true,
            ..Desktop::default()
        };
        let _ = ui.update(Message::Navigation);
        assert!(ui.navigation_transition.is_some());
        let _ = ui.update(Message::Menu(Some(chrome::Menu::View)));
        let _ = ui.update(Message::MenuItem(628));
        assert!(ui.reduced_motion);
        assert!(ui.navigation_transition.is_none());
        assert_eq!(ui.sidebar_width(), SIDEBAR_RAIL_WIDTH);
        let _ = ui.update(Message::Navigation);
        assert!(ui.navigation_transition.is_none());
        assert_eq!(ui.sidebar_width(), 256.0);
        let _ = ui.update(Message::Navigation);
        assert!(ui.navigation_transition.is_none());
        assert_eq!(ui.sidebar_width(), SIDEBAR_RAIL_WIDTH);
    }
    #[test]
    fn toggling_the_rail_keeps_scroll_while_other_geometry_changes_reveal_focus() {
        let rail = chrome::RAIL_EXPLORER + 1;
        let mut ui = Desktop {
            surface: Surface::Editor,
            focus: Some(rail),
            ..Desktop::default()
        };
        for _ in 0..2 {
            assert_eq!(ui.update(Message::Navigation).units(), 0);
            assert_eq!(ui.focus, Some(rail));
        }
        ui.focus = Some(Surface::Skills.id());
        let _ = ui.update(Message::Navigation);
        for change in [Message::SidebarAdjust(-24.0), Message::Resize(640.0)] {
            let task = ui.update(change);
            assert!(
                task.units() > 0,
                "geometry changes must schedule actual-bounds reveal"
            );
            assert_eq!(ui.focus, Some(Surface::Skills.id()));
        }
        ui.focus = Some(213);
        assert_eq!(ui.update(Message::Navigation).units(), 0);
        ui.command_open = true;
        ui.focus = Some(Surface::Skills.id());
        assert_eq!(ui.update(Message::Resize(1366.0)).units(), 0);
    }
    #[test]
    fn navigation_groups_are_contiguous_without_changing_destination_ids() {
        let ordered = Desktop::navigation_order();
        let excluded: Vec<_> = Surface::ALL
            .into_iter()
            .filter(|s| !ordered.contains(s))
            .collect();
        assert_eq!(
            excluded,
            [
                Surface::Start,
                Surface::NewProject,
                Surface::Settings,
                Surface::Appearance,
                Surface::Problems,
                Surface::Tests,
                Surface::Trace,
                Surface::Terminal,
            ]
        );
        let mut seen = std::collections::HashSet::new();
        let mut group = "";
        for s in ordered {
            assert_eq!(Surface::ALL[s.id() - 100], s);
            if s.group() != group {
                assert!(seen.insert(s.group()));
                group = s.group();
            }
        }
    }
    #[test]
    fn folder_cancel_preserves_workspace_evidence_and_rejects_duplicates() {
        let mut ui = pending_ui();
        let _ = ui.update(Message::ChooseFolder);
        assert_eq!(ui.picker_serial, 5);
        let _ = ui.update(Message::FolderChosen(4, Ok(Some("/late".into()))));
        assert!(ui.picker.is_some());
        let _ = ui.update(Message::FolderChosen(5, Ok(None)));
        assert!(ui.picker.is_none());
        assert_eq!(ui.path, "/original");
        assert!(ui.selected);
        assert!(ui.result);
        assert_eq!(ui.status, "prior verification");
        assert_eq!(ui.workspace_error.as_deref(), Some("prior error"));
        assert_eq!(ui.focus, Some(273));
        assert_eq!(ui.generation, 8);
    }
    #[test]
    fn folder_error_is_recoverable_without_mutating_prior_selection() {
        let mut ui = pending_ui();
        let _ = ui.update(Message::FolderChosen(5, Err("desktop unavailable".into())));
        assert_eq!(ui.picker_error.as_deref(), Some("desktop unavailable"));
        assert!(ui.manual_path);
        assert_eq!(ui.focus, Some(2));
        assert!(ui.controls().iter().any(|(id, _)| *id == 2));
        assert_eq!(ui.reveal_scroller(2), "welcome-sidebar");
        assert_eq!(ui.path, "/original");
        assert!(ui.selected);
        assert!(ui.result);
        assert_eq!(ui.status, "prior verification");
        let _ = ui.update(Message::Path("/manual".into()));
        assert!(ui.picker_error.is_none());
    }

    #[test]
    fn folder_parent_error_keeps_the_existing_parent_input_available() {
        let mut ui = pending_ui();
        ui.surface = Surface::NewProject;
        ui.picker_parent = true;
        let _ = ui.update(Message::FolderChosen(5, Err("desktop unavailable".into())));
        assert!(!ui.manual_path);
        assert_eq!(ui.focus, Some(291));
        assert!(ui.controls().iter().any(|(id, _)| *id == 291));
        assert_eq!(ui.reveal_scroller(291), "main");
    }

    #[test]
    fn event_mapping_keeps_pointer_motion_in_the_drag_subscription() {
        let motion = iced::Event::Mouse(iced::mouse::Event::CursorMoved {
            position: iced::Point::new(240.0, 100.0),
        });
        assert!(
            map_event(
                motion.clone(),
                iced::event::Status::Ignored,
                KeyScope::Workbench
            )
            .is_none()
        );
        assert!(matches!(
            map_drag(&motion),
            Some(Message::SidebarMove(240.0))
        ));
        for event in [
            iced::Event::Mouse(iced::mouse::Event::CursorLeft),
            iced::Event::Mouse(iced::mouse::Event::ButtonReleased(
                iced::mouse::Button::Left,
            )),
            iced::Event::Window(iced::window::Event::Unfocused),
        ] {
            assert!(matches!(
                map_event(event, iced::event::Status::Captured, KeyScope::Workbench),
                Some(Message::SidebarEnd)
            ));
        }
        assert!(matches!(
            map_event(
                iced::Event::Window(iced::window::Event::Resized(iced::Size::new(640.0, 480.0))),
                iced::event::Status::Ignored,
                KeyScope::Workbench
            ),
            Some(Message::Resize(640.0))
        ));
    }

    #[test]
    fn navigation_shortcuts_respect_capture_and_visible_surface() {
        use iced::keyboard::{Event, Key, Location, Modifiers, key};
        for key in [
            Key::Character("b".into()),
            Key::Character("k".into()),
            Key::Named(key::Named::ArrowLeft),
            Key::Named(key::Named::ArrowRight),
        ] {
            let event = iced::Event::Keyboard(Event::KeyPressed {
                modified_key: key.clone(),
                key,
                physical_key: key::Physical::Code(key::Code::KeyB),
                location: Location::Standard,
                modifiers: Modifiers::CTRL | Modifiers::ALT,
                text: None,
                repeat: false,
            });
            assert!(
                map_event(
                    event.clone(),
                    iced::event::Status::Captured,
                    KeyScope::Workbench
                )
                .is_none()
            );
            assert!(
                map_event(event.clone(), iced::event::Status::Ignored, KeyScope::Form).is_none()
            );
            assert!(map_event(event, iced::event::Status::Ignored, KeyScope::Workbench).is_some());
        }
    }

    #[test]
    fn reveal_selects_the_panel_that_contains_the_focused_control() {
        let mut ui = Desktop::default();
        for id in [2, 3, 273, 274] {
            assert_eq!(ui.reveal_scroller(id), "welcome-sidebar");
        }
        for id in [270, 275, 400, 401] {
            assert_eq!(ui.reveal_scroller(id), "main");
        }
        for id in [285, 286] {
            assert_eq!(ui.reveal_scroller(id), "welcome-sidebar");
        }
        assert_eq!(ui.reveal_scroller(start::PIN), "welcome-sidebar");
        ui.surface = Surface::Settings;
        for id in [220, 221, 222, 223, 224, settings::MOTION, settings::RESTORE] {
            assert_eq!(ui.reveal_scroller(id), "main");
        }
        for id in [settings::SEARCH, 710, 718] {
            assert_eq!(ui.reveal_scroller(id), "settings-tree");
        }
    }
    #[test]
    fn folder_late_results_after_edit_navigation_or_close_have_no_effect() {
        for action in [
            Message::Path("/edited".into()),
            Message::Navigate(Surface::Tasks),
            Message::Close,
        ] {
            let mut ui = pending_ui();
            let flag = ui.picker.as_ref().unwrap().cancel.clone();
            let _ = ui.update(action);
            assert!(flag.load(Ordering::Relaxed));
            let path = ui.path.clone();
            let selected = ui.selected;
            let _ = ui.update(Message::FolderChosen(5, Ok(Some("/late".into()))));
            assert!(ui.picker.is_none());
            assert!(!ui.busy);
            assert_eq!(ui.path, path);
            assert_eq!(ui.selected, selected);
        }
    }
    #[test]
    fn folder_confirmation_enters_validation_without_executing_task() {
        let mut ui = pending_ui();
        let _ = ui.update(Message::FolderChosen(
            5,
            Ok(Some("/not-an-existing-folder-for-ox".into())),
        ));
        assert_eq!(ui.path, "/not-an-existing-folder-for-ox");
        assert!(ui.busy);
        assert!(!ui.result);
        assert!(!ui.selected);
        assert_eq!(ui.surface, Surface::Start);
        assert!(ui.status.contains("Validando"));
    }
    #[test]
    fn parent_picker_only_edits_the_creation_destination_and_never_creates() {
        let mut ui = pending_ui();
        ui.surface = Surface::NewProject;
        ui.picker_parent = true;
        let _ = ui.update(Message::FolderChosen(5, Ok(Some("/chosen-parent".into()))));
        assert_eq!(ui.project_parent, "/chosen-parent");
        assert_eq!(ui.path, "/original");
        assert!(ui.selected);
        assert!(ui.result);
        assert!(!ui.busy);
        assert!(ui.project_request.is_none());
        assert_eq!(ui.focus, Some(293));
        assert_eq!(ui.controller.lock().unwrap().attempt, 0);
    }
    #[test]
    fn folder_controls_match_visibility_busy_and_keyboard_order() {
        let mut ui = Desktop {
            navigation_open: false,
            ..Desktop::default()
        };
        let ids: Vec<_> = ui.controls().into_iter().map(|(id, _)| id).collect();
        assert_eq!(&ids[..5], &[213, 275, 272, 274, 273]);
        assert!(!ids.contains(&276));
        assert!(!ids.contains(&2));
        ui.manual_path = true; // Automatic fallback after chooser failure.
        let ids: Vec<_> = ui.controls().into_iter().map(|(id, _)| id).collect();
        let input = ids.iter().position(|id| *id == 2).unwrap();
        assert_eq!(&ids[input..input + 2], &[2, 3]);
        ui.busy = true;
        assert!(!ui.controls().iter().any(|(id, _)| *id == 273));
        // The header's Plugins button is disabled while a project opens.
        assert!(!ui.controls().iter().any(|(id, _)| *id == 275));
        let _ = ui.update(Message::ChooseFolder);
        assert!(ui.picker.is_none());
        ui.busy = false;
        ui.closing = true;
        let _ = ui.update(Message::ChooseFolder);
        assert!(ui.picker.is_none());
    }
    #[test]
    fn start_resume_is_available_only_for_a_validated_visible_session() {
        let mut ui = Desktop {
            surface: Surface::Start,
            navigation_open: false,
            ..Desktop::default()
        };
        assert!(!ui.controls().iter().any(|(id, _)| *id == 270));
        assert!(ui.controls().iter().any(|(id, _)| *id == 272));
        ui.selected = true;
        ui.busy = true;
        ui.generation = 7;
        ui.focus = Some(270);
        let _ = ui.update(Message::Activate);
        assert_eq!(ui.surface, Surface::Tasks);
        assert!(ui.busy);
        assert!(ui.selected);
        assert_eq!(ui.generation, 7);
        assert!(!ui.cancel.load(Ordering::Relaxed));
        let _ = ui.update(Message::Navigate(Surface::Start));
        let _ = ui.update(Message::Resize(640.0));
        let _ = ui.update(Message::Navigation);
        assert!(ui.controls().iter().any(|(id, _)| *id == 270));
        let _ = ui.update(Message::Navigation);
        ui.busy = false;
        let _ = ui.update(Message::Path("/different".into()));
        assert!(!ui.selected);
        assert!(!ui.controls().iter().any(|(id, _)| *id == 270));
        assert_eq!(ui.focus, Some(2));
    }

    #[test]
    fn failed_workspace_selection_stays_at_entry_with_recoverable_error() {
        let mut ui = opening_ui();
        let _ = ui.update(Message::ProjectDone(
            9,
            OpenOutcome {
                result: Err("missing directory".into()),
                canonical: None,
                history: None,
                created: None,
            },
        ));
        assert_eq!(ui.surface, Surface::Start);
        assert!(!ui.selected);
        assert!(!ui.busy);
        assert_eq!(ui.workspace_error.as_deref(), Some("missing directory"));
        let _ = ui.update(Message::Path("/corrected".into()));
        assert!(ui.workspace_error.is_none());
        assert!(!ui.selected);
    }

    fn opening_ui() -> Desktop {
        Desktop {
            busy: true,
            generation: 9,
            project_request: Some(Arc::new(AtomicBool::new(false))),
            ..Desktop::default()
        }
    }
    fn recents(paths: &[&str]) -> Vec<project_store::RecentEntry> {
        paths
            .iter()
            .map(|path| project_store::RecentEntry::new(*path, None, false))
            .collect()
    }
    fn opened(
        history: std::result::Result<Vec<project_store::RecentEntry>, String>,
    ) -> OpenOutcome {
        OpenOutcome {
            result: Ok("Workspace selected".into()),
            canonical: Some(PathBuf::from("/canonical/project")),
            history: Some(history),
            created: None,
        }
    }
    #[test]
    fn history_load_serializes_project_actions_and_rejects_old_completions() {
        let mut ui = Desktop {
            history_busy: true,
            history_serial: 3,
            ..Desktop::default()
        };
        let _ = ui.update(Message::Select);
        let _ = ui.update(Message::CreateProject);
        let _ = ui.update(Message::History(HistoryAction::Remove(PathBuf::from(
            "/saved",
        ))));
        assert!(!ui.busy);
        assert!(ui.history_busy);
        assert_eq!(ui.history_serial, 3);
        let _ = ui.update(Message::HistoryDone(2, Ok(recents(&["/old"]))));
        assert_eq!(ui.recent, Vec::<project_store::RecentEntry>::new());
        assert!(ui.history_busy);
        let _ = ui.update(Message::HistoryDone(3, Ok(recents(&["/saved"]))));
        assert!(!ui.history_busy);
        assert_eq!(ui.recent, recents(&["/saved"]));
        let _ = ui.update(Message::HistoryDone(3, Ok(vec![])));
        assert_eq!(ui.recent.len(), 1);
    }
    #[test]
    fn successful_open_survives_history_failure_without_starting_a_task() {
        let mut ui = opening_ui();
        let _ = ui.update(Message::ProjectDone(
            9,
            opened(Err("read only store".into())),
        ));
        assert_eq!(ui.surface, Surface::Tasks);
        assert_eq!(ui.path, "/canonical/project");
        assert!(ui.selected);
        assert!(!ui.busy);
        assert!(
            ui.history_error
                .as_ref()
                .unwrap()
                .contains("read only store")
        );
        assert!(ui.workspace_error.is_none());
        assert_eq!(ui.controller.lock().unwrap().attempt, 0);
        let _ = ui.update(Message::ProjectDone(9, opened(Ok(vec![]))));
        assert!(ui.history_error.is_some());
    }
    #[test]
    fn navigating_during_open_prevents_a_late_automatic_navigation() {
        let mut ui = opening_ui();
        let flag = ui.project_request.as_ref().unwrap().clone();
        let _ = ui.update(Message::Navigate(Surface::Settings));
        assert!(flag.load(Ordering::Relaxed));
        let _ = ui.update(Message::ProjectDone(
            9,
            opened(Ok(recents(&["/canonical/project"]))),
        ));
        assert_eq!(ui.surface, Surface::Settings);
        assert!(!ui.selected);
        assert!(!ui.busy);
        assert_eq!(ui.controller.lock().unwrap().attempt, 0);
    }
    #[test]
    fn creation_requires_confirmation_and_reports_preserved_destination_on_failure() {
        let mut ui = Desktop::default();
        let _ = ui.update(Message::Navigate(Surface::NewProject));
        let _ = ui.update(Message::ProjectName("new-project".into()));
        let _ = ui.update(Message::ProjectParent("/some/parent".into()));
        assert!(!ui.busy);
        assert!(ui.project_request.is_none());
        let _ = ui.update(Message::Escape);
        assert_eq!(ui.surface, Surface::Start);
        assert!(!ui.busy);
        ui = opening_ui();
        ui.surface = Surface::NewProject;
        let _ = ui.update(Message::ProjectDone(
            9,
            OpenOutcome {
                result: Err("directory unavailable after creation".into()),
                canonical: None,
                history: None,
                created: Some(PathBuf::from("/parent/created")),
            },
        ));
        assert_eq!(ui.surface, Surface::NewProject);
        assert!(!ui.selected);
        let error = ui.workspace_error.as_ref().unwrap();
        assert!(error.contains("/parent/created"));
        assert!(error.contains("preservada"));
    }
    #[test]
    fn recent_controls_follow_each_item_and_creation_has_no_implicit_submit() {
        let mut ui = Desktop {
            recent: (0..20)
                .map(|i| project_store::RecentEntry::new(format!("/project-{i}"), None, false))
                .collect(),
            width: 640.0,
            ..Desktop::default()
        };
        let ids: Vec<_> = ui.controls().into_iter().map(|(id, _)| id).collect();
        // Rows 18 and 19, the inspector (Abrir, ⋯), then the start cards.
        assert_eq!(&ids[ids.len() - 6..], &[436, 438, 285, 288, 274, 273]);
        ui.focus = Some(436);
        let _ = ui.update(Message::Focus(false));
        assert_eq!(ui.focus, Some(438));
        assert_eq!(ui.start_selection, Some(PathBuf::from("/project-19")));
        let _ = ui.update(Message::Focus(true));
        assert_eq!(ui.focus, Some(436));
        assert_eq!(ui.start_selection, Some(PathBuf::from("/project-18")));
        let _ = ui.update(Message::Navigate(Surface::NewProject));
        let ids: Vec<_> = ui.controls().into_iter().map(|(id, _)| id).collect();
        assert_eq!(ids, vec![213, 275, 272, 290, 291, 292, 293, 294]);
        assert_eq!(ui.focus, Some(290));
        let _ = ui.update(Message::Activate);
        assert!(!ui.busy);
    }
    #[test]
    fn reveal_uses_the_focused_controls_actual_bounds_including_scroll_translation() {
        use iced::advanced::widget::{
            Operation,
            operation::{
                Outcome, Scrollable,
                scrollable::{AbsoluteOffset, RelativeOffset},
            },
        };
        #[derive(Default)]
        struct DummyScroll;
        impl Scrollable for DummyScroll {
            fn snap_to(&mut self, _: RelativeOffset<Option<f32>>) {}
            fn scroll_to(&mut self, _: AbsoluteOffset<Option<f32>>) {}
            fn scroll_by(&mut self, _: AbsoluteOffset, _: iced::Rectangle, _: iced::Rectangle) {}
        }
        let mut reveal = RevealControl {
            scroller: "main",
            target: iced::widget::Id::new("welcome-control-438"),
            bounds: None,
            viewport: None,
        };
        reveal.container(
            Some(&iced::widget::Id::new("welcome-control-438")),
            iced::Rectangle {
                x: 20.0,
                y: 2400.0,
                width: 400.0,
                height: 40.0,
            },
        );
        reveal.scrollable(
            Some(&iced::widget::Id::new("main")),
            iced::Rectangle {
                x: 0.0,
                y: 60.0,
                width: 640.0,
                height: 360.0,
            },
            iced::Rectangle::default(),
            iced::Vector::new(0.0, 2300.0),
            &mut DummyScroll,
        );
        assert!(matches!(reveal.finish(), Outcome::None));
        reveal.bounds.as_mut().unwrap().y = 2800.0;
        assert!(matches!(reveal.finish(), Outcome::Chain(_)));
        reveal.bounds.as_mut().unwrap().y = 2300.0;
        assert!(matches!(reveal.finish(), Outcome::Chain(_)));
    }

    #[test]
    fn captured_input_click_replaces_stale_button_focus_and_enter_never_confirms_creation() {
        let cases = [
            (
                Surface::NewProject,
                false,
                false,
                "project-name",
                290,
                291,
                true,
            ),
            (
                Surface::NewProject,
                false,
                false,
                "project-parent",
                291,
                292,
                true,
            ),
            (Surface::NewTask, false, false, "task-draft", 230, 600, true),
            (Surface::Tasks, false, false, "workspace", 2, 3, false),
            (Surface::Start, true, false, "workspace", 2, 3, false),
            // Palette: Fechar, search, then the first result (Tela inicial).
            (Surface::Start, false, true, "command", 300, 100, false),
        ];
        for (surface, manual_path, command_open, native_id, id, next, non_submitting) in cases {
            let mut ui = Desktop {
                surface,
                manual_path,
                command_open,
                focus: Some(293),
                project_name: "must-not-create".into(),
                project_parent: "/tmp".into(),
                ..Desktop::default()
            };
            exercise_input_click(&mut ui, native_id, id, next, non_submitting);
        }
    }

    struct Bounds {
        target: iced::widget::Id,
        found: Option<iced::Rectangle>,
    }
    impl iced::advanced::widget::Operation for Bounds {
        fn traverse(
            &mut self,
            operate: &mut dyn FnMut(&mut dyn iced::advanced::widget::Operation),
        ) {
            operate(self);
        }
        fn focusable(
            &mut self,
            id: Option<&iced::widget::Id>,
            bounds: iced::Rectangle,
            _: &mut dyn iced::advanced::widget::operation::Focusable,
        ) {
            if id == Some(&self.target) {
                self.found = Some(bounds);
            }
        }
    }
    #[test]
    fn welcome_chrome_preserves_work_area_at_desktop_sizes() {
        use iced::advanced::{layout, widget::Tree};
        let renderer = iced::Renderer::new(crate::design::UI_FONT, iced::Pixels(16.0));
        for (width, height) in [(640.0, 480.0), (1440.0, 900.0), (2560.0, 1080.0)] {
            let ui = Desktop {
                width,
                ..Desktop::default()
            };
            let mut element = ui.view();
            let mut tree = Tree::new(element.as_widget());
            let node = element.as_widget_mut().layout(
                &mut tree,
                &renderer,
                &layout::Limits::new(iced::Size::ZERO, iced::Size::new(width, height)),
            );
            let regions = node.children()[0].children();
            assert!(
                regions[0].bounds().height <= 60.0,
                "chrome consumes work area at {width}"
            );
            assert!(
                regions[1].bounds().height >= height - 100.0,
                "project area compressed at {width}"
            );
        }
    }
    fn exercise_input_click(
        ui: &mut Desktop,
        native_id: &'static str,
        id: usize,
        next: usize,
        non_submitting: bool,
    ) {
        use iced::advanced::{Layout, Shell, layout, widget::Tree};
        let mut element = ui.view();
        let mut tree = Tree::new(element.as_widget());
        let renderer = iced::Renderer::new(crate::design::UI_FONT, iced::Pixels(16.0));
        let viewport = iced::Rectangle {
            x: 0.0,
            y: 0.0,
            width: 1280.0,
            height: 820.0,
        };
        let node = element.as_widget_mut().layout(
            &mut tree,
            &renderer,
            &layout::Limits::new(iced::Size::ZERO, viewport.size()),
        );
        let layout = Layout::new(&node);
        let mut bounds = Bounds {
            target: iced::widget::Id::new(native_id),
            found: None,
        };
        element
            .as_widget_mut()
            .operate(&mut tree, layout, &renderer, &mut bounds);
        let cursor =
            iced::mouse::Cursor::Available(bounds.found.expect("visible native input").center());
        let mut click_messages = Vec::new();
        let mut shell = Shell::new(&mut click_messages);
        element.as_widget_mut().update(
            &mut tree,
            &iced::Event::Mouse(iced::mouse::Event::ButtonPressed(iced::mouse::Button::Left)),
            layout,
            cursor,
            &renderer,
            &mut iced::advanced::clipboard::Null,
            &mut shell,
            &viewport,
        );
        assert!(
            shell.is_event_captured(),
            "input must capture click: {native_id}"
        );
        assert!(
            click_messages
                .iter()
                .any(|m| matches!(m, Message::InputFocused(focused) if *focused == id)),
            "captured click must synchronize focus: {native_id}"
        );
        let mut submit_messages = Vec::new();
        if non_submitting {
            let event = enter_key_event();
            let mut shell = Shell::new(&mut submit_messages);
            element.as_widget_mut().update(
                &mut tree,
                &event,
                layout,
                cursor,
                &renderer,
                &mut iced::advanced::clipboard::Null,
                &mut shell,
                &viewport,
            );
            assert!(
                shell.is_event_captured(),
                "Enter must not reach global button activation: {native_id}"
            );
            assert!(
                submit_messages
                    .iter()
                    .all(|m| matches!(m, Message::InputFocused(focused) if *focused == id))
            );
        }
        drop(element);
        for message in click_messages {
            let _ = ui.update(message);
        }
        assert_eq!(ui.focus, Some(id));
        for message in submit_messages {
            let _ = ui.update(message);
        }
        assert!(!ui.busy);
        assert!(!ui.closing);
        assert!(ui.project_request.is_none());
        assert_eq!(ui.controller.lock().unwrap().attempt, 0);
        assert_eq!(ui.project_name, "must-not-create");
        assert_eq!(ui.project_parent, "/tmp");
        let _ = ui.update(Message::Focus(false));
        assert_eq!(
            ui.focus,
            Some(next),
            "Tab starts at actual clicked input: {native_id}"
        );
    }

    fn enter_key_event() -> iced::Event {
        let key = iced::keyboard::Key::Named(iced::keyboard::key::Named::Enter);
        iced::Event::Keyboard(iced::keyboard::Event::KeyPressed {
            key: key.clone(),
            modified_key: key,
            physical_key: iced::keyboard::key::Physical::Unidentified(
                iced::keyboard::key::NativeCode::Unidentified,
            ),
            location: iced::keyboard::Location::Standard,
            modifiers: iced::keyboard::Modifiers::empty(),
            text: None,
            repeat: false,
        })
    }

    #[test]
    fn demo_selection_is_bounded_and_has_no_domain_effect() {
        let mut ui = Desktop {
            surface: Surface::Editor,
            selected: true,
            generation: 7,
            ..Desktop::default()
        };
        let _ = ui.update(Message::DemoDocument(1));
        assert_eq!(ui.demo_document, 1);
        let _ = ui.update(Message::DemoDocument(99));
        assert_eq!(ui.demo_document, 1);
        assert!(ui.selected);
        assert_eq!(ui.generation, 7);
        assert!(!ui.busy);
        assert!(ui.controls().iter().any(|(id, _)| *id == 251));
        let _ = ui.update(Message::Navigate(Surface::Tasks));
        assert!(!ui.controls().iter().any(|(id, _)| *id == 251));
        assert_eq!(ui.demo_document, 1);
    }

    #[test]
    fn hidden_controls_and_modal_focus_preserve_domain_state() {
        let mut ui = Desktop {
            width: 800.0,
            surface: Surface::Tasks,
            navigation_open: true,
            navigation_width: 256.0,
            navigation_drag: false,
            navigation_grab: 0.0,
            busy: true,
            ..Desktop::default()
        };
        assert!(!ui.controls().iter().any(|(id, _)| *id == 2));
        assert!(ui.controls().iter().any(|(id, _)| *id == 214));
        ui.focus = Some(601);
        let _ = ui.update(Message::Command);
        assert!(
            ui.controls()
                .iter()
                .all(|(_, m)| !matches!(m, Message::Start(_) | Message::Cancel))
        );
        let _ = ui.update(Message::Escape);
        assert_eq!(ui.focus, Some(601));
        assert!(ui.busy);
        let _ = ui.update(Message::Navigate(Surface::Observability));
        assert!(ui.busy);
        assert!(!ui.cancel.load(Ordering::Relaxed));
        let _ = ui.update(Message::Activate);
        assert!(ui.busy);
    }

    #[test]
    fn busy_and_stale_events_do_not_change_identity_or_workspace() {
        let mut ui = Desktop {
            busy: true,
            selected: true,
            generation: 4,
            path: "/original".into(),
            ..Desktop::default()
        };
        let _ = ui.update(Message::Path("/other".into()));
        let _ = ui.update(Message::Start("good"));
        let _ = ui.update(Message::Verify);
        let _ = ui.update(Message::Done(3, Action::Start, Ok("old".into())));
        assert_eq!(ui.path, "/original");
        assert_eq!(ui.generation, 4);
        assert!(ui.busy);
        let _ = ui.update(Message::Cancel);
        assert!(ui.busy);
        assert!(ui.cancel.load(Ordering::Relaxed));
        let _ = ui.update(Message::Toggle);
        assert!(ui.details);
        let _ = ui.update(Message::Close);
        assert!(ui.closing);
        assert!(ui.busy);
        let _ = ui.update(Message::Done(
            4,
            Action::Start,
            Ok("Cancelled; observed exit".into()),
        ));
        assert!(!ui.busy);
        let _ = ui.update(Message::Done(4, Action::Start, Ok("duplicate".into())));
        assert_ne!(ui.status, "duplicate");
        ui.closing = false;
        let _ = ui.update(Message::Path("/new".into()));
        let _ = ui.update(Message::Done(4, Action::Start, Ok("late workspace".into())));
        assert!(!ui.selected);
        assert_eq!(ui.path, "/new");
    }

    #[test]
    fn every_destination_stays_reachable_outside_the_sidebar() {
        let mut ui = Desktop {
            surface: Surface::Tasks,
            ..Desktop::default()
        };
        let mut targets: Vec<Surface> = Desktop::navigation_order();
        for menu in chrome::Menu::ALL {
            for item in ui.menu_items(menu) {
                if let Some(Message::Navigate(s)) = item.action {
                    targets.push(s);
                }
            }
        }
        ui.command_open = true;
        targets.extend(ui.command_matches());
        for surface in Surface::ALL {
            assert!(targets.contains(&surface), "{surface:?} unreachable");
        }
    }
    #[test]
    fn menus_are_modal_and_escape_or_outside_click_return_focus() {
        let mut ui = Desktop {
            surface: Surface::Tasks,
            selected: true,
            ..Desktop::default()
        };
        let _ = ui.update(Message::Menu(Some(chrome::Menu::View)));
        assert_eq!(ui.menu, Some(chrome::Menu::View));
        assert_eq!(ui.focus, Some(620));
        assert!(
            ui.controls()
                .iter()
                .all(|(id, m)| (610..640).contains(id) && matches!(m, Message::MenuItem(_)))
        );
        let _ = ui.update(Message::CommandMove(false));
        assert_eq!(ui.focus, Some(621));
        let _ = ui.update(Message::CommandMove(true));
        let _ = ui.update(Message::CommandMove(true));
        assert_eq!(ui.focus, Some(627));
        let _ = ui.update(Message::Escape);
        assert_eq!((ui.menu, ui.focus), (None, Some(601)));
        // Outside click closes without executing any item.
        let _ = ui.update(Message::Menu(Some(chrome::Menu::File)));
        let _ = ui.update(Message::Menu(None));
        assert_eq!((ui.menu, ui.focus), (None, Some(600)));
        assert!(!ui.closing);
        // Activating an item runs its existing message and closes the menu.
        let _ = ui.update(Message::Menu(Some(chrome::Menu::View)));
        ui.focus = Some(624);
        let _ = ui.update(Message::Activate);
        assert_eq!(ui.appearance, Appearance::Dark);
        assert_eq!((ui.menu, ui.focus), (None, Some(601)));
        // Menus do not open over the command palette or on project entry.
        ui.command_open = true;
        let _ = ui.update(Message::Menu(Some(chrome::Menu::File)));
        assert_eq!(ui.menu, None);
    }
    #[test]
    fn navigation_replaces_the_current_document_and_keeps_one_sidebar_target() {
        let mut ui = Desktop {
            surface: Surface::Tools,
            navigation_open: true,
            ..Desktop::default()
        };
        for surface in [
            Surface::Activity,
            Surface::AgentSettings,
            Surface::Context,
            Surface::Architecture,
            Surface::Tools,
        ] {
            let actions: Vec<_> = ui
                .controls()
                .into_iter()
                .filter(|(id, action)| {
                    !(chrome::RAIL_EXPLORER..=chrome::RAIL_SETTINGS).contains(id)
                        && matches!(action, Message::Navigate(s) if *s == surface)
                })
                .collect();
            assert_eq!(actions.len(), 1, "one explorer target for {surface:?}");
            assert_eq!(actions[0].0, surface.id());
            let _ = ui.update(actions[0].1.clone());
            assert_eq!(ui.surface, surface);
            assert!(!ui.dock_visible());
        }
        let _ = ui.update(Message::Command);
        let _ = ui.update(Message::CommandInput("Arquitetura".into()));
        let _ = ui.update(Message::CommandGo);
        assert_eq!(ui.surface, Surface::Architecture);
        assert!(!ui.command_open);
        assert!(
            ui.controls()
                .iter()
                .all(|(id, _)| !(500..=553).contains(id))
        );
    }
    #[test]
    fn tool_windows_dock_without_replacing_the_document() {
        let mut ui = Desktop {
            surface: Surface::NewTask,
            busy: true,
            ..Desktop::default()
        };
        assert!(!ui.dock_visible());
        let _ = ui.update(Message::Navigate(Surface::Trace));
        assert_eq!(ui.surface, Surface::NewTask);
        assert!(ui.dock_visible());
        assert_eq!(ui.dock_tool, Surface::Trace);
        assert!(ui.busy, "docking never changes execution state");
        assert!(ui.controls().iter().any(|(id, _)| *id == 642));
        let _ = ui.update(Message::Dock);
        assert!(!ui.dock_visible());
        assert!(
            !ui.controls()
                .iter()
                .any(|(id, _)| matches!(id, 640..=643 | 645))
        );
        assert_eq!(
            map_event(
                iced::Event::Keyboard(iced::keyboard::Event::KeyPressed {
                    key: iced::keyboard::Key::Character("j".into()),
                    modified_key: iced::keyboard::Key::Character("j".into()),
                    physical_key: iced::keyboard::key::Physical::Unidentified(
                        iced::keyboard::key::NativeCode::Unidentified
                    ),
                    location: iced::keyboard::Location::Standard,
                    modifiers: iced::keyboard::Modifiers::CTRL,
                    text: None,
                    repeat: false,
                }),
                iced::event::Status::Ignored,
                KeyScope::Workbench,
            )
            .map(|m| matches!(m, Message::Dock)),
            Some(true)
        );
    }
    #[test]
    fn title_and_evidence_badge_carry_only_relevant_context() {
        let mut ui = Desktop {
            surface: Surface::Tools,
            appearance: Appearance::Dark,
            validation_label: None,
            ..Desktop::default()
        };
        assert_eq!(ui.window_title(), "Ferramentas e plugins — Ox");
        ui.selected = true;
        ui.path = "/home/user/meu-projeto".into();
        assert_eq!(
            ui.window_title(),
            "Ferramentas e plugins — meu-projeto — Ox"
        );
        ui.surface = Surface::Start;
        assert_eq!(ui.window_title(), "Central de projetos — Ox");
        for surface in Surface::ALL {
            assert_eq!(
                Desktop::shows_task_evidence(surface),
                matches!(
                    surface,
                    Surface::Project | Surface::Tasks | Surface::Activity | Surface::Recovery
                )
            );
        }
    }
    #[test]
    fn recent_filter_keeps_stable_ids_and_order() {
        let mut ui = Desktop {
            recent: recents(&["/a/ox", "/b/site", "/c/ox-docs"]),
            ..Desktop::default()
        };
        let _ = ui.update(Message::RecentFilter("OX".into()));
        let ids: Vec<_> = ui
            .controls()
            .into_iter()
            .map(|(id, _)| id)
            .filter(|id| *id >= 400)
            .collect();
        assert_eq!(ids, [400, 404]);
        assert!(ui.controls().iter().any(|(id, _)| *id == 284));
        assert_eq!(ui.focus, Some(284));
    }
    #[test]
    fn page_reading_width_is_bounded_on_wide_windows() {
        use iced::advanced::{layout, widget::Tree};
        #[derive(Default)]
        struct Canvas {
            canvas: Option<iced::Rectangle>,
            content: Option<iced::Rectangle>,
        }
        impl iced::advanced::widget::Operation for Canvas {
            fn traverse(
                &mut self,
                operate: &mut dyn FnMut(&mut dyn iced::advanced::widget::Operation),
            ) {
                operate(self);
            }
            fn container(&mut self, id: Option<&iced::widget::Id>, bounds: iced::Rectangle) {
                if id == Some(&iced::widget::Id::new("document-canvas")) {
                    self.canvas = Some(bounds);
                } else if id == Some(&iced::widget::Id::new("document-content")) {
                    self.content = Some(bounds);
                }
            }
        }
        let renderer = iced::Renderer::new(crate::design::UI_FONT, iced::Pixels(16.0));
        for (surface, bounded) in [
            (Surface::Context, true),
            (Surface::Tools, false),
            (Surface::Editor, false),
        ] {
            let ui = Desktop {
                surface,
                width: 2560.0,
                ..Desktop::default()
            };
            let mut element = ui.view();
            let mut tree = Tree::new(element.as_widget());
            let node = element.as_widget_mut().layout(
                &mut tree,
                &renderer,
                &layout::Limits::new(iced::Size::ZERO, iced::Size::new(2560.0, 1080.0)),
            );
            let mut found = Canvas::default();
            element.as_widget_mut().operate(
                &mut tree,
                iced::advanced::Layout::new(&node),
                &renderer,
                &mut found,
            );
            let canvas = found.canvas.expect("document canvas present");
            let content = found.content.expect("document content present");
            assert!(canvas.width > 1800.0, "{surface:?} canvas {}", canvas.width);
            if bounded {
                assert!(
                    content.width <= 1200.0,
                    "{surface:?} content {}",
                    content.width
                );
            } else {
                assert!(
                    content.width > 1800.0,
                    "{surface:?} content {}",
                    content.width
                );
            }
        }
    }

    /// Lays out the current view and returns every rendered text fragment
    /// with its bounds, as the native renderer would place it.
    fn rendered(ui: &Desktop, width: f32, height: f32) -> Vec<(String, iced::Rectangle)> {
        use iced::advanced::{layout, widget::Tree};
        #[derive(Default)]
        struct Texts(Vec<(String, iced::Rectangle)>);
        impl iced::advanced::widget::Operation for Texts {
            fn traverse(
                &mut self,
                operate: &mut dyn FnMut(&mut dyn iced::advanced::widget::Operation),
            ) {
                operate(self);
            }
            fn container(&mut self, _: Option<&iced::widget::Id>, _: iced::Rectangle) {}
            fn text(&mut self, _: Option<&iced::widget::Id>, bounds: iced::Rectangle, text: &str) {
                self.0.push((text.to_owned(), bounds));
            }
        }
        let renderer = iced::Renderer::new(crate::design::UI_FONT, iced::Pixels(16.0));
        let mut element = ui.view();
        let mut tree = Tree::new(element.as_widget());
        let node = element.as_widget_mut().layout(
            &mut tree,
            &renderer,
            &layout::Limits::new(iced::Size::ZERO, iced::Size::new(width, height)),
        );
        let mut texts = Texts::default();
        element.as_widget_mut().operate(
            &mut tree,
            iced::advanced::Layout::new(&node),
            &renderer,
            &mut texts,
        );
        texts.0
    }
    fn has(texts: &[(String, iced::Rectangle)], needle: &str) -> bool {
        texts.iter().any(|(text, _)| text.contains(needle))
    }
    fn measured_facts() -> project_facts::ProjectFacts {
        project_facts::ProjectFacts {
            languages: vec![
                project_facts::LanguageShare {
                    language: project_facts::Language::Rust,
                    bytes: 750,
                    files: 3,
                },
                project_facts::LanguageShare {
                    language: project_facts::Language::Markdown,
                    bytes: 250,
                    files: 1,
                },
            ],
            branch: project_facts::Branch::Named("development".into()),
            files: 7,
            limited: false,
            unreadable: false,
        }
    }
    #[test]
    fn redesigned_surfaces_show_only_real_or_unavailable_values_without_overflow() {
        let now = project_store::now_seconds();
        let mut ui = Desktop {
            recent: vec![
                project_store::RecentEntry::new("/work/ox", Some(now - 120), true),
                project_store::RecentEntry::new("/work/site", Some(now - 3 * 86_400), false),
                project_store::RecentEntry::new("/work/old", None, false),
            ],
            ..Desktop::default()
        };
        ui.facts.insert("/work/ox".into(), Ok(measured_facts()));
        ui.facts.insert(
            "/work/site".into(),
            Err("Pasta indisponível: removida".into()),
        );
        for (width, height) in [(1024.0, 768.0), (1600.0, 1000.0)] {
            ui.width = width;
            for appearance in Appearance::ALL {
                ui.appearance = appearance;
                let texts = rendered(&ui, width, height);
                for group in ["Fixados", "Últimos 7 dias", "Mais antigos"] {
                    assert!(has(&texts, group), "{group} at {width}");
                }
                for value in [
                    "development",
                    "há 2 min",
                    "Data desconhecida",
                    "Pasta indisponível",
                    "Rust",
                    "75%",
                    "25%",
                    "Nenhuma tarefa registrada",
                ] {
                    assert!(has(&texts, value), "{value} at {width}");
                }
                for (text, bounds) in &texts {
                    assert!(
                        bounds.x + bounds.width <= width + 0.5,
                        "{text:?} overflows {width}: {bounds:?}"
                    );
                }
            }
        }
        // Unscanned selection reports reading, never invented shares.
        ui.facts.clear();
        let texts = rendered(&ui, 1600.0, 1000.0);
        assert!(has(&texts, "Lendo arquivos do projeto"));
        assert!(!has(&texts, "%"));
        // Empty history: honest empty state and no inspector values.
        let empty = Desktop::default();
        let texts = rendered(&empty, 1024.0, 768.0);
        assert!(has(&texts, "Nenhum projeto recente"));
        assert!(has(&texts, "Nenhum projeto selecionado"));
    }
    #[test]
    fn plugins_and_settings_pages_render_empty_or_unavailable_states() {
        let mut ui = Desktop {
            surface: Surface::Tools,
            selected: true,
            ..Desktop::default()
        };
        assert!(
            ui.controls()
                .iter()
                .map(|(id, _)| *id)
                .collect::<Vec<_>>()
                .ends_with(&[750, 751, 752])
        );
        // Without a project the native journey reaches the last tab by
        // pressing Tab from the navigation button (redesigned_surfaces_*).
        let plain = Desktop {
            surface: Surface::Tools,
            ..Desktop::default()
        };
        let order: Vec<_> = plain.controls().iter().map(|(id, _)| *id).collect();
        assert_eq!(order.first(), Some(&600));
        assert_eq!(
            order.iter().position(|id| *id == 752),
            Some(PLUGIN_TAB_STOPS)
        );
        for (tab, expected) in [
            (0, "Nenhum plugin instalado"),
            (1, "Marketplace indisponível"),
            (2, "Nenhuma atualização"),
        ] {
            let _ = ui.update(Message::PluginTab(tab));
            for width in [1024.0, 1600.0] {
                ui.width = width;
                let texts = rendered(&ui, width, 900.0);
                assert!(has(&texts, expected));
                assert!(has(&texts, "Não conectado"));
                assert!(has(&texts, "Indisponível · host não iniciado"));
            }
        }
        let _ = ui.update(Message::PluginTab(7));
        assert_eq!(ui.plugin_tab, 2);
        let _ = ui.update(Message::Navigate(Surface::Settings));
        for (page, expected) in [
            (settings::Page::General, "IBM Plex Sans"),
            (settings::Page::Keyboard, "Ox (padrão)"),
            (settings::Page::Models, "Nenhum provedor configurado"),
            (settings::Page::Agents, "Nenhum agente configurado"),
            (settings::Page::Permissions, "Não aplicada"),
            (settings::Page::Execution, "10 segundos"),
        ] {
            let _ = ui.update(Message::SettingsPage(page));
            for (width, height) in [(1024.0, 768.0), (1600.0, 1000.0)] {
                ui.width = width;
                let texts = rendered(&ui, width, height);
                assert!(has(&texts, expected), "{page:?} at {width}");
                assert!(has(&texts, "Esta sessão"));
                for (text, bounds) in &texts {
                    assert!(
                        bounds.x + bounds.width <= width + 0.5,
                        "{page:?} {text:?} overflows {width}: {bounds:?}"
                    );
                }
            }
        }
        let keyboard = {
            let _ = ui.update(Message::SettingsPage(settings::Page::Keyboard));
            rendered(&ui, 1600.0, 1000.0)
        };
        for shortcut in SHORTCUTS {
            assert!(has(&keyboard, shortcut.action), "{}", shortcut.action);
            // One cap per key; alternatives are separated by a slash.
            for key in shortcut.keys().split(" / ").flat_map(|alt| alt.split('+')) {
                assert!(has(&keyboard, key.trim()), "{}", shortcut.keys());
            }
        }
    }
    #[test]
    fn settings_cancel_apply_ok_restore_and_plugins_link() {
        let mut ui = Desktop::default();
        let _ = ui.update(Message::Navigate(Surface::Settings));
        // Opening lands focus on the open page's tree entry, visibly.
        assert_eq!(ui.focus, Some(710));
        assert!(!ui.controls().iter().any(|(id, _)| *id == settings::APPLY));
        let _ = ui.update(Message::Appearance(Appearance::Dark));
        let _ = ui.update(Message::ToggleReducedMotion);
        assert!(ui.controls().iter().any(|(id, _)| *id == settings::APPLY));
        ui.focus = Some(settings::APPLY);
        let _ = ui.update(Message::Activate);
        assert!(!ui.settings_dirty());
        assert_eq!(ui.focus, Some(226));
        assert_eq!(ui.surface, Surface::Settings);
        let _ = ui.update(Message::Appearance(Appearance::HighContrast));
        let _ = ui.update(Message::Escape);
        assert_eq!(ui.surface, Surface::Start);
        assert_eq!(
            ui.appearance,
            Appearance::Dark,
            "Cancel keeps the applied baseline"
        );
        assert!(ui.reduced_motion);
        let _ = ui.update(Message::Navigate(Surface::Settings));
        assert_eq!(ui.settings_page, settings::Page::General);
        assert!(ui.controls().iter().any(|(id, _)| *id == settings::RESTORE));
        let _ = ui.update(Message::RestoreSettings);
        assert_eq!(ui.appearance, Appearance::Light);
        assert!(!ui.reduced_motion);
        assert!(!ui.controls().iter().any(|(id, _)| *id == settings::RESTORE));
        let _ = ui.update(Message::SaveSettings);
        assert_eq!(
            ui.appearance,
            Appearance::Light,
            "OK keeps the restored preview"
        );
        let _ = ui.update(Message::Navigate(Surface::Settings));
        let _ = ui.update(Message::SettingsPage(settings::Page::Keyboard));
        let ids: Vec<_> = ui.controls().into_iter().map(|(id, _)| id).collect();
        assert!(!ids.contains(&220) && !ids.contains(&settings::RESTORE));
        let _ = ui.update(Message::SettingsQuery("atalho".into()));
        let ids: Vec<_> = ui.controls().into_iter().map(|(id, _)| id).collect();
        assert_eq!(ids, vec![701, 700, 711, 705, 706, 225, 226]);
        assert_eq!(ui.focus, Some(settings::SEARCH));
        let _ = ui.update(Message::SettingsQuery(String::new()));
        let _ = ui.update(Message::Appearance(Appearance::Dark));
        let _ = ui.update(Message::SettingsPlugins);
        assert_eq!(ui.surface, Surface::Tools);
        assert_eq!(
            ui.appearance,
            Appearance::Dark,
            "the link keeps the preview"
        );
        assert!(ui.settings_origin.is_none());
    }
    #[test]
    fn project_scans_follow_selection_and_discard_stale_results() {
        let mut ui = Desktop {
            recent: recents(&["/scan/a", "/scan/b"]),
            ..Desktop::default()
        };
        let _ = ui.update(Message::SelectRecent("/scan/missing".into()));
        assert!(ui.facts_request.is_none() && ui.start_selection.is_none());
        let _ = ui.update(Message::SelectRecent("/scan/a".into()));
        let first = ui
            .facts_request
            .as_ref()
            .map(|r| (r.serial, r.path.clone()));
        assert_eq!(first, Some((1, PathBuf::from("/scan/a"))));
        let first_cancel = ui.facts_request.as_ref().unwrap().cancel.clone();
        let _ = ui.update(Message::SelectRecent("/scan/b".into()));
        assert!(
            first_cancel.load(Ordering::Relaxed),
            "unrelated scan is canceled"
        );
        assert_eq!(ui.facts_request.as_ref().unwrap().serial, 2);
        let _ = ui.update(Message::FactsDone(
            1,
            "/scan/a".into(),
            Ok(measured_facts()),
        ));
        assert!(ui.facts.is_empty(), "stale result is discarded");
        let _ = ui.update(Message::FactsDone(2, "/scan/b".into(), Err("gone".into())));
        assert!(matches!(
            ui.facts.get(std::path::Path::new("/scan/b")),
            Some(Err(_))
        ));
        // The chain continues with the next unscanned visible project.
        assert_eq!(
            ui.facts_request.as_ref().map(|r| r.path.clone()),
            Some(PathBuf::from("/scan/a"))
        );
        let serial = ui.facts_request.as_ref().unwrap().serial;
        let _ = ui.update(Message::FactsDone(
            serial,
            "/scan/a".into(),
            Ok(measured_facts()),
        ));
        assert!(ui.facts_request.is_none());
        let _ = ui.update(Message::Rescan("/scan/a".into()));
        assert!(!ui.facts.contains_key(std::path::Path::new("/scan/a")));
        assert_eq!(
            ui.facts_request.as_ref().map(|r| r.path.clone()),
            Some(PathBuf::from("/scan/a"))
        );
        let _ = ui.update(Message::Navigate(Surface::Tasks));
        let _ = ui.update(Message::Close);
        assert!(ui.facts_request.is_none());
    }
    #[test]
    fn pinned_rows_lead_the_tab_order_and_pin_requests_go_to_the_store() {
        let now = project_store::now_seconds();
        let ui = Desktop {
            recent: vec![
                project_store::RecentEntry::new("/r/new", Some(now), false),
                project_store::RecentEntry::new("/r/pinned", Some(now - 30 * 86_400), true),
            ],
            ..Desktop::default()
        };
        let controls = ui.controls();
        let ids: Vec<_> = controls
            .iter()
            .map(|(id, _)| *id)
            .filter(|id| *id >= 400)
            .collect();
        assert_eq!(ids, vec![402, 400]);
        // Pin and removal live in the inspector's ⋯ menu for the selection.
        let mut ui = ui;
        ui.start_selection = Some(PathBuf::from("/r/pinned"));
        ui.start_more = true;
        let controls = ui.controls();
        let pin = controls.iter().find(|(id, _)| *id == start::PIN).unwrap();
        assert!(matches!(
            &pin.1,
            Message::History(HistoryAction::Pin(path, false)) if path == std::path::Path::new("/r/pinned")
        ));
        // The pinned row leads the list, but the default inspected project
        // is still the most recently opened one.
        ui.start_selection = None;
        assert_eq!(ui.selected_recent().unwrap().path, PathBuf::from("/r/new"));
    }
    #[test]
    fn demonstration_never_touches_history_and_labels_its_data() {
        let mut ui = Desktop {
            demo: true,
            ..Desktop::default()
        };
        let _ = ui.history(HistoryAction::Load);
        assert!(!ui.history_busy, "no history read in a demonstration");
        assert_eq!(ui.history_serial, 0);
        let _ = ui.history(HistoryAction::Pin("/x".into(), true));
        assert!(!ui.history_busy, "no history write in a demonstration");
        let texts = rendered(&ui, 1600.0, 1000.0);
        assert!(has(&texts, demo::LABEL));
        assert!(has(&texts, demo::RECENTS[0].name));
        // Every demonstration row can be inspected; only ox has details.
        for recent in &demo::RECENTS {
            ui.start_selection = Some(PathBuf::from(recent.path));
            let texts = rendered(&ui, 1600.0, 1000.0);
            assert_eq!(
                has(&texts, "Agrupar comandos da barra"),
                recent.name == "ox",
                "{}",
                recent.name
            );
        }
        ui.start_selection = None;
        // Real mode never shows the fixture.
        let real = Desktop::default();
        let texts = rendered(&real, 1600.0, 1000.0);
        assert!(!has(&texts, demo::LABEL));
        assert!(!demo::RECENTS.iter().any(|r| has(&texts, r.path)));
    }
    #[test]
    fn demonstration_labels_settings_and_review_and_keeps_real_mode_honest() {
        for page in [
            settings::Page::General,
            settings::Page::Models,
            settings::Page::Agents,
            settings::Page::Permissions,
            settings::Page::Execution,
        ] {
            let mut ui = Desktop {
                demo: true,
                ..Desktop::default()
            };
            let _ = ui.update(Message::Navigate(Surface::Settings));
            let _ = ui.update(Message::SettingsPage(page));
            assert!(has(&rendered(&ui, 1600.0, 1000.0), demo::LABEL), "{page:?}");
            let mut real = Desktop::default();
            let _ = real.update(Message::Navigate(Surface::Settings));
            let _ = real.update(Message::SettingsPage(page));
            let texts = rendered(&real, 1600.0, 1000.0);
            for fixture in ["Conectado", "200 000", "Revogar", "~/.cache/ox", "opus 5.5"] {
                assert!(!has(&texts, fixture), "{page:?} shows {fixture}");
            }
        }
        let review = Desktop {
            surface: Surface::Review,
            ..Desktop::default()
        };
        let texts = rendered(&review, 1600.0, 1000.0);
        assert!(!has(&texts, "demonstracao: cor"));
        assert!(has(&texts, "Nada para revisar"));
    }
    #[test]
    fn demonstration_keeps_manual_path_and_document_tabs_in_the_focus_order() {
        let mut ui = Desktop {
            demo: true,
            ..Desktop::default()
        };
        ui.manual_path = true;
        let order: Vec<_> = ui.controls().iter().map(|(id, _)| *id).collect();
        assert_eq!(&order[order.len() - 2..], &[2, 3]);
        let tasks = Desktop {
            demo: true,
            surface: Surface::Tasks,
            ..Desktop::default()
        };
        let tab = tasks
            .controls()
            .into_iter()
            .find(|(id, _)| *id == chrome::TAB_DEMO_TASK)
            .expect("the other demonstration tab is focusable");
        assert!(matches!(tab.1, Message::Navigate(Surface::Tools)));
        let texts = rendered(&tasks, 1600.0, 1000.0);
        assert!(has(&texts, "T-128 · Agrupar comandos"));
        assert!(has(&texts, "Tentativa #3 em execução"));
        let mut agents = Desktop {
            demo: true,
            ..Desktop::default()
        };
        let _ = agents.update(Message::Navigate(Surface::Settings));
        let _ = agents.update(Message::SettingsPage(settings::Page::Agents));
        let texts = rendered(&agents, 1600.0, 1000.0);
        assert!(has(&texts, "Instruções do papel"));
        assert!(!has(&texts, "Papéis de referência"));
        let mut real = Desktop::default();
        let _ = real.update(Message::Navigate(Surface::Settings));
        let _ = real.update(Message::SettingsPage(settings::Page::Agents));
        let texts = rendered(&real, 1600.0, 1000.0);
        // Real mode keeps the canvas rows, unavailable with their reason,
        // and never shows the fixture agent.
        assert!(has(&texts, "Instruções do papel"));
        assert!(has(
            &texts,
            "Indisponível · nenhum agente definido nesta versão"
        ));
        assert!(!has(&texts, "Implementador"));
    }
    #[test]
    fn plugin_search_keeps_hidden_rows_out_of_the_focus_order() {
        let mut ui = Desktop {
            demo: true,
            surface: Surface::Tools,
            ..Desktop::default()
        };
        ui.plugin_query = "sem correspondência".into();
        assert!(
            !ui.controls()
                .iter()
                .any(|(id, _)| (plugins::ROW_BASE..plugins::ROW_BASE + 8).contains(id))
        );
        ui.plugin_query = "claude".into();
        let rows = ui
            .controls()
            .iter()
            .filter(|(id, _)| (plugins::ROW_BASE..plugins::ROW_BASE + 8).contains(id))
            .count();
        assert_eq!(rows, 1);
    }
    #[test]
    fn tab_in_a_menu_without_actions_keeps_focus_without_panicking() {
        for menu in [chrome::Menu::Edit, chrome::Menu::Git] {
            let mut ui = Desktop {
                surface: Surface::Editor,
                ..Desktop::default()
            };
            let _ = ui.update(Message::Menu(Some(menu)));
            assert!(ui.controls().is_empty(), "{menu:?} has no available action");
            let before = ui.focus;
            let _ = ui.update(Message::Focus(false));
            let _ = ui.update(Message::Focus(true));
            assert_eq!(ui.focus, before);
        }
    }
    #[test]
    fn demonstration_refuses_real_folders_and_runs() {
        let mut ui = Desktop {
            demo: true,
            ..Desktop::default()
        };
        ui.manual_path = true;
        ui.path = std::env::temp_dir().to_string_lossy().into_owned();
        let _ = ui.update(Message::Select);
        assert!(!ui.busy);
        assert!(!ui.selected);
        assert_eq!(ui.workspace_error.as_deref(), Some(DEMO_REFUSAL));
        let _ = ui.update(Message::ChooseFolder);
        assert!(ui.picker.is_none());
        ui.selected = true;
        let _ = ui.update(Message::Start("correct"));
        assert!(!ui.busy);
    }
    #[test]
    fn hover_does_not_inspect_recents_while_they_are_out_of_the_focus_order() {
        let mut ui = Desktop {
            recent: vec![project_store::RecentEntry {
                path: "/tmp/ox-a".into(),
                opened: None,
                pinned: false,
            }],
            history_busy: true,
            ..Desktop::default()
        };
        let _ = ui.update(Message::SelectRecent("/tmp/ox-a".into()));
        assert!(ui.start_selection.is_none());
        assert!(!ui.controls().iter().any(|(id, _)| *id == 400));
    }

    #[test]
    fn history_notice_follows_the_filters_in_the_focus_order() {
        let mut ui = Desktop {
            recent: vec![project_store::RecentEntry {
                path: "/tmp/ox-a".into(),
                opened: None,
                pinned: false,
            }],
            history_error: Some("falha".into()),
            reset_confirmation: true,
            ..Desktop::default()
        };
        let ids: Vec<usize> = ui.controls().iter().map(|(id, _)| *id).collect();
        let at = |id: usize| ids.iter().position(|x| *x == id).unwrap();
        assert!(at(284) < at(280) && at(280) < at(281) && at(281) < at(282));
        assert!(at(282) < at(283) && at(283) < at(400));
        ui.reset_confirmation = false;
        assert!(!ui.controls().iter().any(|(id, _)| *id == 282));
    }

    #[test]
    fn start_filters_are_operable_only_when_they_are_in_the_focus_order() {
        // A filter left over after the last recent was removed.
        let mut ui = Desktop {
            language_filter: Some("Rust"),
            ..Desktop::default()
        };
        let ids: Vec<usize> = ui.controls().iter().map(|(id, _)| *id).collect();
        assert!(!ui.language_filter_enabled() && !ids.contains(&start::LANGUAGE_FILTER));
        assert!(!ui.recent_filter_enabled() && !ids.contains(&284));
        ui.recent = vec![project_store::RecentEntry {
            path: "/tmp/ox-a".into(),
            opened: None,
            pinned: false,
        }];
        let ids: Vec<usize> = ui.controls().iter().map(|(id, _)| *id).collect();
        assert!(ui.language_filter_enabled() && ids.contains(&start::LANGUAGE_FILTER));
        assert!(ui.recent_filter_enabled() && ids.contains(&284));
        ui.history_busy = true;
        assert!(!ui.language_filter_enabled() && !ui.recent_filter_enabled());
    }

    #[test]
    fn more_actions_is_clickable_only_when_it_is_in_the_focus_order() {
        let mut ui = Desktop {
            history_busy: true,
            ..Desktop::default()
        };
        ui.recent = vec![project_store::RecentEntry {
            path: std::env::temp_dir(),
            opened: None,
            pinned: false,
        }];
        assert!(!ui.controls().iter().any(|(id, _)| *id == start::MORE));
        let _ = ui.update(Message::StartMore);
        assert!(!ui.start_more);
        ui.history_busy = false;
        let _ = ui.update(Message::StartMore);
        assert!(ui.start_more);
    }
    #[test]
    fn demonstration_plugin_actions_follow_the_visual_tab_order() {
        let ui = Desktop {
            demo: true,
            surface: Surface::Tools,
            ..Desktop::default()
        };
        let order: Vec<_> = ui.controls().iter().map(|(id, _)| *id).collect();
        let at = |id: usize| order.iter().position(|x| *x == id).expect("in order");
        assert!(at(plugins::ROW_BASE) < at(plugins::DETAIL_ACTION_BASE));
        assert!(at(plugins::DETAIL_ACTION_BASE + 2) < at(plugins::DETAIL_TAB_BASE));
        assert!(at(plugins::DETAIL_TAB_BASE + 4) < at(plugins::SUGGESTION_BASE));
        assert!(order.contains(&(plugins::SUGGESTION_BASE + demo::SUGGESTED.len() - 1)));
        assert!(order.contains(&chrome::TAB_DEMO_TASK));
        assert!(
            !Desktop::default()
                .controls()
                .iter()
                .any(|(id, _)| *id == chrome::TAB_DEMO_TASK)
        );
    }
    #[test]
    fn shortcut_table_filters_by_text_and_category() {
        let mut ui = Desktop::default();
        let _ = ui.update(Message::Navigate(Surface::Settings));
        let _ = ui.update(Message::SettingsPage(settings::Page::Keyboard));
        let _ = ui.update(Message::ShortcutQuery("ctrl+b".into()));
        assert_eq!(ui.focus, Some(settings::SHORTCUT_SEARCH));
        let texts = rendered(&ui, 1600.0, 1000.0);
        assert!(has(&texts, "Recolher ou expandir a navegação"));
        assert!(!has(&texts, "Mover o foco entre controles"));
        let _ = ui.update(Message::ShortcutQuery("zzz".into()));
        assert!(has(
            &rendered(&ui, 1600.0, 1000.0),
            "Nenhum atalho encontrado"
        ));
        let _ = ui.update(Message::ShortcutQuery(String::new()));
        let mut seen = Vec::new();
        for _ in 0..5 {
            let _ = ui.update(Message::ShortcutCategory);
            seen.push(ui.shortcut_category);
        }
        assert_eq!(
            seen,
            vec![
                Some("Geral"),
                Some("Janela"),
                Some("Navegação"),
                Some("Projeto"),
                None
            ]
        );
        let _ = ui.update(Message::ShortcutCategory);
        let texts = rendered(&ui, 1600.0, 1000.0);
        assert!(has(&texts, "Ir para… (paleta de destinos)"));
        assert!(!has(&texts, "Recolher ou expandir a navegação"));
        // Each key of a chord is its own cap.
        assert!(has(&texts, "Ctrl") && has(&texts, "K"));
    }
    #[test]
    fn settings_opened_from_the_palette_focus_the_open_page_entry() {
        let mut ui = Desktop::default();
        let _ = ui.update(Message::Command);
        let _ = ui.update(Message::CommandInput("S13".into()));
        let _ = ui.update(Message::CommandGo);
        assert_eq!(ui.surface, Surface::Settings);
        assert_eq!(ui.focus, Some(710));
    }
    #[test]
    fn hub_scope_keeps_only_the_command_palette_shortcut() {
        use iced::keyboard::{Key, Modifiers};
        let press = |key: &str, scope: KeyScope| {
            map_event(
                iced::Event::Keyboard(iced::keyboard::Event::KeyPressed {
                    key: Key::Character(key.into()),
                    modified_key: Key::Character(key.into()),
                    physical_key: iced::keyboard::key::Physical::Unidentified(
                        iced::keyboard::key::NativeCode::Unidentified,
                    ),
                    location: iced::keyboard::Location::Standard,
                    modifiers: Modifiers::CTRL,
                    text: None,
                    repeat: false,
                }),
                iced::event::Status::Ignored,
                scope,
            )
        };
        assert!(matches!(press("k", KeyScope::Hub), Some(Message::Command)));
        assert!(press("b", KeyScope::Hub).is_none());
        assert!(press("k", KeyScope::Form).is_none());
        assert!(matches!(
            press("b", KeyScope::Workbench),
            Some(Message::Navigation)
        ));
    }
    #[test]
    fn toolbar_history_goes_back_and_forward_without_losing_either_stack() {
        let mut ui = Desktop {
            surface: Surface::Tasks,
            ..Desktop::default()
        };
        let _ = ui.update(Message::Navigate(Surface::Context));
        let _ = ui.update(Message::Navigate(Surface::Architecture));
        assert_eq!(ui.back_stack, vec![Surface::Tasks, Surface::Context]);
        assert!(ui.controls().iter().any(|(id, _)| *id == chrome::TAB_CLOSE));
        let _ = ui.update(Message::GoBack);
        assert_eq!(ui.surface, Surface::Context);
        assert_eq!(ui.forward_stack, vec![Surface::Architecture]);
        let _ = ui.update(Message::GoForward);
        assert_eq!(ui.surface, Surface::Architecture);
        assert_eq!(ui.back_stack, vec![Surface::Tasks, Surface::Context]);
        assert_eq!(ui.forward_stack, Vec::new());
        let _ = ui.update(Message::Navigate(Surface::Tools));
        let _ = ui.update(Message::GoBack);
        let _ = ui.update(Message::Navigate(Surface::Decisions));
        assert!(
            ui.forward_stack.is_empty(),
            "a new navigation drops forward"
        );
        let _ = ui.update(Message::GoForward);
        assert_eq!(ui.surface, Surface::Decisions);
    }
    #[test]
    fn language_filter_cycles_measured_languages_and_narrows_rows() {
        let mut ui = Desktop {
            recent: recents(&["/l/rust", "/l/docs"]),
            ..Desktop::default()
        };
        ui.facts.insert("/l/rust".into(), Ok(measured_facts()));
        let mut docs = measured_facts();
        docs.languages.reverse();
        docs.languages[0].bytes = 900;
        ui.facts.insert("/l/docs".into(), Ok(docs));
        assert_eq!(ui.language_filter, None);
        let _ = ui.update(Message::LanguageFilter);
        let first = ui.language_filter.expect("a measured language");
        assert_eq!(ui.ordered_recent().len(), 1, "{first}");
        let _ = ui.update(Message::LanguageFilter);
        assert!(ui.language_filter.is_some_and(|second| second != first));
        let _ = ui.update(Message::LanguageFilter);
        assert_eq!(ui.language_filter, None, "the cycle returns to all");
        assert_eq!(ui.ordered_recent().len(), 2);
        assert_eq!(ui.focus, Some(start::LANGUAGE_FILTER));
    }
    #[test]
    fn dropped_folder_opens_only_from_an_available_start_window() {
        let mut ui = Desktop {
            surface: Surface::Tasks,
            ..Desktop::default()
        };
        let _ = ui.update(Message::Dropped("/dropped".into()));
        assert!(!ui.busy && ui.path.is_empty());
        ui.surface = Surface::Start;
        let _ = ui.update(Message::Dropped("/dropped".into()));
        assert_eq!(ui.path, "/dropped");
        assert!(ui.busy, "validation starts as with Abrir pasta");
        let drop = iced::Event::Window(iced::window::Event::FileDropped("/x".into()));
        assert!(matches!(
            map_event(drop, iced::event::Status::Ignored, KeyScope::Form),
            Some(Message::Dropped(_))
        ));
    }
    #[test]
    fn shortcuts_table_matches_event_mapping() {
        use iced::keyboard::{Key, Modifiers, key::Named};
        let press = |key: Key, modifiers: Modifiers| {
            map_event(
                iced::Event::Keyboard(iced::keyboard::Event::KeyPressed {
                    key: key.clone(),
                    modified_key: key,
                    physical_key: iced::keyboard::key::Physical::Unidentified(
                        iced::keyboard::key::NativeCode::Unidentified,
                    ),
                    location: iced::keyboard::Location::Standard,
                    modifiers,
                    text: None,
                    repeat: false,
                }),
                iced::event::Status::Ignored,
                KeyScope::Workbench,
            )
        };
        let ctrl = Modifiers::CTRL;
        let character = |c: &str| Key::Character(c.into());
        assert!(matches!(
            press(character("k"), ctrl),
            Some(Message::Command)
        ));
        assert!(matches!(
            press(character("b"), ctrl),
            Some(Message::Navigation)
        ));
        assert!(matches!(press(character("j"), ctrl), Some(Message::Dock)));
        assert!(matches!(
            press(Key::Named(Named::ArrowLeft), ctrl | Modifiers::ALT),
            Some(Message::SidebarAdjust(delta)) if delta < 0.0
        ));
        assert!(matches!(
            press(Key::Named(Named::Tab), Modifiers::SHIFT),
            Some(Message::Focus(true))
        ));
        assert!(matches!(
            press(Key::Named(Named::Enter), Modifiers::empty()),
            Some(Message::Activate)
        ));
        assert!(matches!(
            press(Key::Named(Named::Space), Modifiers::empty()),
            Some(Message::Activate)
        ));
        assert!(matches!(
            press(Key::Named(Named::Escape), Modifiers::empty()),
            Some(Message::Escape)
        ));
        assert!(matches!(
            press(Key::Named(Named::ArrowUp), Modifiers::empty()),
            Some(Message::CommandMove(true))
        ));
        assert!(matches!(
            press(Key::Named(Named::PageDown), Modifiers::empty()),
            Some(Message::Scroll(_))
        ));
        let keys: Vec<_> = SHORTCUTS.iter().map(Shortcut::keys).collect();
        for listed in [
            "Ctrl+K",
            "Ctrl+B",
            "Ctrl+J",
            "Ctrl+Alt+← / →",
            "Tab / Shift+Tab",
            "Enter / Espaço",
            "Esc",
            "↑ / ↓",
            "Page Up / Page Down",
            "Arrastar pasta",
        ] {
            assert!(keys.contains(&listed), "{listed}");
        }
        assert_eq!(keys.len(), 10);
    }
}
