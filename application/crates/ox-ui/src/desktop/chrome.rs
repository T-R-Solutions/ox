//! Workbench chrome of the canvas v3 (REDESIGN-CANVAS-20261212): 38-unit
//! title bar (signature, ten command menus, project selector, branch,
//! go-to field, agents indicator, settings and profile), 34-unit toolbar,
//! 46-unit activity rail and 24-unit status bar. Presentation only; every
//! control dispatches an existing `Message` or is unavailable with a reason,
//! so the chrome never introduces new domain effects.
use super::kit::{self, Kind};
use super::project_facts::Branch;
use super::{Desktop, Message, demo};
use crate::design::{CODE_FONT, HEADING_FONT, UI_FONT};
use crate::workbench::Surface;
use iced::advanced::{
    Layout, Widget, layout, mouse, renderer, text as advanced_text, widget::Tree,
};
use iced::widget::{Space, button, column, container, mouse_area, row, stack, text};
use iced::{Alignment, Element, Length, Rectangle, Size, Task, Theme};

pub(super) const TITLE_HEIGHT: f32 = 38.0;
const TOOLBAR_HEIGHT: f32 = 34.0;
pub(super) const RAIL_WIDTH: f32 = 46.0;
const STATUS_HEIGHT: f32 = 24.0;
const MENU_LABEL_SIZE: f32 = 13.0;
const MENU_PADDING_X: f32 = 8.0;
const MENU_ITEM_HEIGHT: f32 = 28.0;
const MENU_ITEM_GAP: f32 = 2.0;
/// Left padding 8 + signature 58 + margin 6 + gap 4.
const MENU_X: f32 = 76.0;
const DROPDOWN_WIDTH: f32 = 300.0;

/// Toolbar control ids (Back … New agent session).
pub(super) const TOOLBAR: [usize; 10] = [760, 761, 762, 763, 764, 765, 766, 767, 768, 769];
/// Rail control ids: Explorer toggle, destinations, then Settings.
pub(super) const RAIL_EXPLORER: usize = 770;
pub(super) const RAIL_SETTINGS: usize = 780;
/// Close control of the document tab (returns to the previous surface).
pub(super) const TAB_CLOSE: usize = 781;
/// The demonstration's other document tab: "T-128" beside every page,
/// "Plugins" beside the task page.
pub(super) const TAB_DEMO_TASK: usize = 782;
pub(super) const RAIL: [(Surface, &str, &str); 8] = [
    (Surface::Tasks, "i-list", "Tarefas"),
    (Surface::Review, "i-git-commit", "Revisão de alterações"),
    (Surface::Decisions, "i-shield", "Decisões e permissões"),
    (Surface::Architecture, "i-layers", "Arquitetura"),
    (Surface::Observability, "i-chart", "Observabilidade"),
    (Surface::Context, "i-book", "Contexto e conhecimento"),
    (Surface::Sdd, "i-check", "Desenvolvimento SDD"),
    (Surface::Tools, "i-puzzle", "Plugins"),
];

/// Short document-tab title (the canvas tab of S12 reads "Plugins").
pub(super) const fn tab_title(surface: Surface) -> &'static str {
    match surface {
        Surface::Tools => "Plugins",
        surface => surface.title(),
    }
}

/// Canvas icon of a surface (tabs, rail and dock).
pub(super) const fn surface_icon(surface: Surface) -> &'static str {
    match surface {
        Surface::Start | Surface::NewProject => "i-home",
        Surface::Project => "i-folder",
        Surface::Tasks | Surface::NewTask => "i-list",
        Surface::Activity | Surface::Trace => "i-activity",
        Surface::Decisions => "i-shield",
        Surface::Agents | Surface::AgentSettings | Surface::Orchestration => "i-spark",
        Surface::Providers => "i-globe",
        Surface::Context => "i-book",
        Surface::Tools => "i-puzzle",
        Surface::Settings | Surface::Appearance => "i-gear",
        Surface::Editor | Surface::Focus => "i-code",
        Surface::Architecture => "i-layers",
        Surface::Observability => "i-chart",
        Surface::Review => "i-git-commit",
        Surface::Recovery => "i-refresh",
        Surface::Problems => "i-warn",
        Surface::Tests | Surface::Sdd => "i-check",
        Surface::Terminal => "i-terminal",
        Surface::Skills => "i-wand",
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(super) enum Menu {
    File,
    Edit,
    View,
    Git,
    Project,
    Task,
    Agent,
    Tools,
    Window,
    Help,
}
impl Menu {
    pub(super) const ALL: [Self; 10] = [
        Self::File,
        Self::Edit,
        Self::View,
        Self::Git,
        Self::Project,
        Self::Task,
        Self::Agent,
        Self::Tools,
        Self::Window,
        Self::Help,
    ];
    pub(super) const fn id(self) -> usize {
        match self {
            Self::File => 600,
            Self::View => 601,
            Self::Tools => 602,
            Self::Edit => 590,
            Self::Git => 591,
            Self::Project => 592,
            Self::Task => 593,
            Self::Agent => 594,
            Self::Window => 595,
            Self::Help => 596,
        }
    }
    pub(super) fn from_id(id: usize) -> Option<Self> {
        Self::ALL.into_iter().find(|menu| menu.id() == id)
    }
    pub(super) const fn label(self) -> &'static str {
        match self {
            Self::File => "Arquivo",
            Self::Edit => "Editar",
            Self::View => "Exibir",
            Self::Git => "Git",
            Self::Project => "Projeto",
            Self::Task => "Tarefa",
            Self::Agent => "Agente",
            Self::Tools => "Ferramentas",
            Self::Window => "Janela",
            Self::Help => "Ajuda",
        }
    }
    fn index(self) -> usize {
        Self::ALL
            .iter()
            .position(|menu| *menu == self)
            .expect("listed")
    }
}

/// Menu trigger width: the unrounded label, as Chromium lays out the
/// canvas triggers (transparent, so fractional edges stay invisible).
fn label_width(label: &str) -> f32 {
    measure(label, MENU_LABEL_SIZE, UI_FONT).mul_add(1.0, 2.0 * MENU_PADDING_X)
}

/// Single-line text width rounded up to a whole unit, so the controls laid
/// out after it keep crisp one-unit edges.
pub(super) fn text_width(label: &str, size: f32, font: iced::Font) -> f32 {
    measure(label, size, font).ceil()
}

pub(super) fn measure(label: &str, size: f32, font: iced::Font) -> f32 {
    use advanced_text::Paragraph as _;
    type Paragraph = <iced::Renderer as advanced_text::Renderer>::Paragraph;
    Paragraph::with_text(advanced_text::Text {
        content: label,
        bounds: Size::INFINITE,
        size: size.into(),
        line_height: advanced_text::LineHeight::default(),
        font,
        align_x: advanced_text::Alignment::Left,
        align_y: iced::alignment::Vertical::Top,
        shaping: advanced_text::Shaping::Auto,
        wrapping: advanced_text::Wrapping::None,
    })
    .min_width()
}

/// Invisible layout space that positions a dropdown under its trigger,
/// using the same text measurement that sizes the triggers.
struct MenuOffset(Menu);

impl Widget<Message, Theme, iced::Renderer> for MenuOffset {
    fn size(&self) -> Size<Length> {
        Size::new(Length::Shrink, Length::Shrink)
    }
    fn layout(
        &mut self,
        _tree: &mut Tree,
        _renderer: &iced::Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        let before: f32 = Menu::ALL[..self.0.index()]
            .iter()
            .map(|menu| label_width(menu.label()))
            .sum();
        layout::atomic(limits, MENU_X + before, 0.0)
    }
    fn draw(
        &self,
        _tree: &Tree,
        _renderer: &mut iced::Renderer,
        _theme: &Theme,
        _style: &renderer::Style,
        _layout: Layout<'_>,
        _cursor: mouse::Cursor,
        _viewport: &Rectangle,
    ) {
    }
}

pub(super) struct MenuItem {
    pub(super) id: usize,
    pub(super) label: &'static str,
    /// Shortcut, state or unavailability reason, shown right-aligned.
    pub(super) detail: String,
    /// `None` renders a disabled item that is excluded from traversal.
    pub(super) action: Option<Message>,
    pub(super) separator: bool,
}
fn item(id: usize, label: &'static str, detail: &str, action: Option<Message>) -> MenuItem {
    MenuItem {
        id,
        label,
        detail: detail.into(),
        action,
        separator: false,
    }
}
const fn separated(mut entry: MenuItem) -> MenuItem {
    entry.separator = true;
    entry
}
fn go(id: usize, surface: Surface) -> MenuItem {
    item(id, surface.title(), "", Some(Message::Navigate(surface)))
}

impl Desktop {
    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    pub(super) fn menu_items(&self, menu: Menu) -> Vec<MenuItem> {
        match menu {
            Menu::File => vec![
                item(
                    610,
                    "Central de projetos",
                    "",
                    Some(Message::Navigate(Surface::Start)),
                ),
                item(
                    611,
                    "Novo projeto",
                    "",
                    Some(Message::Navigate(Surface::NewProject)),
                ),
                item(
                    612,
                    "Abrir pasta…",
                    "",
                    self.project_available().then_some(Message::OpenFolder),
                ),
                separated(item(613, "Sair", "", Some(Message::Close))),
            ],
            Menu::Edit => vec![
                item(560, "Desfazer", "Sem editor ativo", None),
                item(561, "Refazer", "Sem editor ativo", None),
                separated(item(562, "Copiar", "Sem editor ativo", None)),
                item(563, "Colar", "Sem editor ativo", None),
            ],
            Menu::View => vec![
                item(620, "Explorador", "Ctrl+B", Some(Message::Navigation)),
                item(621, "Painel de ferramentas", "Ctrl+J", Some(Message::Dock)),
                item(
                    622,
                    "Reduzir explorador",
                    "Ctrl+Alt+←",
                    Some(Message::SidebarAdjust(-24.0)),
                ),
                item(
                    623,
                    "Ampliar explorador",
                    "Ctrl+Alt+→",
                    Some(Message::SidebarAdjust(24.0)),
                ),
                separated(item(
                    624,
                    "Alternar tema",
                    self.appearance.label(),
                    Some(Message::CycleAppearance),
                )),
                item(
                    625,
                    "Alternar densidade",
                    self.density.label(),
                    Some(Message::CycleDensity),
                ),
                item(
                    628,
                    "Movimento reduzido",
                    if self.reduced_motion {
                        "Ativo"
                    } else {
                        "Inativo"
                    },
                    Some(Message::ToggleReducedMotion),
                ),
                item(
                    626,
                    "Limites da execução",
                    if self.details { "Exibidos" } else { "Ocultos" },
                    Some(Message::Toggle),
                ),
                separated(item(627, "Ir para…", "Ctrl+K", Some(Message::Command))),
            ],
            Menu::Git => vec![
                item(564, "Ramo atual", &self.branch_text(), None),
                item(565, "Confirmar alterações…", "Sem integração Git", None),
                item(566, "Histórico", "Sem integração Git", None),
            ],
            Menu::Project => vec![
                go(567, Surface::Project),
                go(568, Surface::Architecture),
                go(569, Surface::Observability),
                go(570, Surface::Context),
                go(571, Surface::Sdd),
                go(572, Surface::Skills),
            ],
            Menu::Task => vec![
                go(573, Surface::Tasks),
                go(574, Surface::NewTask),
                go(575, Surface::Activity),
                go(576, Surface::Decisions),
                go(577, Surface::Review),
                go(578, Surface::Recovery),
            ],
            Menu::Agent => vec![
                go(579, Surface::Agents),
                go(580, Surface::AgentSettings),
                go(581, Surface::Providers),
                go(582, Surface::Orchestration),
                separated(item(
                    583,
                    "Nova sessão do agente",
                    "Sem provedor conectado",
                    None,
                )),
            ],
            Menu::Tools => vec![
                item(
                    630,
                    "Ferramentas e plugins",
                    "",
                    Some(Message::Navigate(Surface::Tools)),
                ),
                separated(item(
                    631,
                    "Problemas",
                    "",
                    Some(Message::Navigate(Surface::Problems)),
                )),
                item(632, "Testes", "", Some(Message::Navigate(Surface::Tests))),
                item(
                    633,
                    "Rastro de execução",
                    "",
                    Some(Message::Navigate(Surface::Trace)),
                ),
                item(
                    634,
                    "Terminal",
                    "",
                    Some(Message::Navigate(Surface::Terminal)),
                ),
                separated(item(
                    635,
                    "Preferências",
                    "",
                    Some(Message::Navigate(Surface::Settings)),
                )),
            ],
            Menu::Window => vec![
                go(584, Surface::Editor),
                go(585, Surface::Focus),
                separated(item(586, "Explorador", "Ctrl+B", Some(Message::Navigation))),
                item(587, "Painel de ferramentas", "Ctrl+J", Some(Message::Dock)),
            ],
            Menu::Help => vec![
                item(
                    588,
                    "Atalhos de teclado",
                    "",
                    Some(Message::Navigate(Surface::Settings)),
                ),
                separated(item(
                    589,
                    "Sobre o Ox",
                    concat!("Versão ", env!("CARGO_PKG_VERSION")),
                    None,
                )),
            ],
        }
    }
    /// Opens a menu (focusing its first available item), toggles the same
    /// menu closed, or closes with `None`, returning focus to its trigger.
    pub(super) fn toggle_menu(&mut self, menu: Option<Menu>) -> Task<Message> {
        match menu {
            Some(menu) if self.menu != Some(menu) => {
                if self.command_open || self.entry() {
                    return Task::none();
                }
                self.navigation_drag = false;
                self.cancel_picker();
                self.menu = Some(menu);
                self.focus = self
                    .menu_items(menu)
                    .into_iter()
                    .find(|item| item.action.is_some())
                    .map_or_else(|| Some(menu.id()), |item| Some(item.id));
            }
            _ => {
                if let Some(open) = self.menu.take() {
                    self.focus = Some(open.id());
                }
            }
        }
        Task::none()
    }
    pub(super) fn run_menu_item(&mut self, id: usize) -> Task<Message> {
        let Some(menu) = self.menu else {
            return Task::none();
        };
        let Some(action) = self
            .menu_items(menu)
            .into_iter()
            .find(|item| item.id == id)
            .and_then(|item| item.action)
        else {
            return Task::none();
        };
        self.menu = None;
        self.focus = Some(menu.id());
        self.update(action)
    }
    pub(super) fn project_label(&self) -> Option<&str> {
        if !self.selected {
            return None;
        }
        std::path::Path::new(&self.path)
            .file_name()
            .and_then(|name| name.to_str())
    }
    /// Branch of the open project, from its bounded scan.
    pub(super) fn branch_text(&self) -> String {
        if self.demo {
            return "development".into();
        }
        if !self.selected {
            return "Nenhum projeto aberto".into();
        }
        match self.facts.get(std::path::Path::new(&self.path)) {
            Some(Ok(facts)) => match &facts.branch {
                Branch::Named(name) => name.clone(),
                Branch::Absent => "Sem Git".into(),
                Branch::Unavailable(_) => "Branch indisponível".into(),
            },
            _ => "Branch não lido".into(),
        }
    }
    /// Window title names the place and project; presentation preferences
    /// (theme, density, details) are not identity and stay out of it.
    pub(super) fn window_title(&self) -> String {
        let place = match self.surface {
            Surface::Start => "Central de projetos",
            Surface::NewProject => "Novo projeto",
            Surface::Settings | Surface::Appearance => "Preferências",
            surface => surface.title(),
        };
        let mut title = match self.project_label() {
            Some(project) if !self.entry() => format!("{place} — {project} — Ox"),
            _ => format!("{place} — Ox"),
        };
        if self.demo {
            title = format!("{title} — {}", demo::LABEL);
        }
        if let Some(label) = &self.validation_label {
            title = format!("{title} [{label}]");
        }
        title
    }
    fn menu_trigger(&self, menu: Menu) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(menu.id());
        let kind = if self.menu == Some(menu) {
            Kind::MenuOpen
        } else {
            Kind::Menu
        };
        button(
            text(menu.label())
                .font(UI_FONT)
                .size(MENU_LABEL_SIZE)
                .wrapping(text::Wrapping::None)
                .width((-2.0f32).mul_add(MENU_PADDING_X, label_width(menu.label()))),
        )
        // Canvas text sits one unit lower than a centered Iced line.
        .padding(iced::Padding {
            top: 6.0,
            right: MENU_PADDING_X,
            bottom: 4.0,
            left: MENU_PADDING_X,
        })
        .on_press(Message::Menu(Some(menu)))
        .style(move |_, status| kit::style(p, kind, focused, status))
        .into()
    }
    /// Go-to field of the title bar (canvas search box), opening the palette.
    pub(super) fn search_field<'a>(
        &self,
        id: usize,
        placeholder: &'a str,
        width: f32,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(id);
        button(
            container(
                row![
                    kit::icon("i-search", 13.0, p.chrome_muted),
                    text(placeholder)
                        .size(12)
                        .color(p.chrome_muted)
                        .width(Length::Fill)
                        .wrapping(text::Wrapping::None),
                    text("Ctrl+K")
                        .size(11)
                        .font(CODE_FONT)
                        .color(p.chrome_muted),
                ]
                .spacing(8)
                .align_y(Alignment::Center),
            )
            .center_y(Length::Fill),
        )
        // Canvas: 26 of content inside a one-unit border.
        .height(28)
        .width(Length::Fill)
        .padding([0, 10])
        .on_press(Message::Command)
        .style(move |_, status| {
            let hovered = matches!(status, button::Status::Hovered);
            iced::widget::button::Style {
                background: Some(p.shell_bg.into()),
                text_color: p.chrome_muted,
                border: iced::Border {
                    color: if focused {
                        p.text_shell
                    } else if hovered {
                        p.chrome_muted
                    } else {
                        p.chrome_border
                    },
                    width: if focused { 2.0 } else { 1.0 },
                    radius: 5.0.into(),
                },
                ..Default::default()
            }
        })
        .pipe_max(width + 22.0)
    }
    /// The go-to field centered in the free space of a bar, at its canvas
    /// width (content box plus padding and border) or narrower when needed.
    pub(super) fn centered_search<'a>(
        &'a self,
        id: usize,
        placeholder: &'a str,
        width: f32,
    ) -> Element<'a, Message> {
        iced::widget::responsive(move |size| {
            container(
                container(self.search_field(id, placeholder, width))
                    .width((width + 22.0).min(size.width)),
            )
            .center_x(Length::Fill)
            .center_y(Length::Fill)
            .into()
        })
        .width(Length::Fill)
        .height(28)
        .into()
    }
    /// Language mark of the open project (canvas multicolor art).
    pub(super) fn open_project_mark<'a>(&self, size: f32) -> Element<'a, Message> {
        if self.demo {
            return kit::art("i-f-rust", size).into();
        }
        let language = self
            .facts
            .get(std::path::Path::new(&self.path))
            .and_then(|facts| facts.as_ref().ok())
            .and_then(super::project_facts::ProjectFacts::dominant);
        super::start::language_art(language, size)
    }
    fn project_selector(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(603);
        let name = if self.demo {
            "ox"
        } else {
            self.project_label().unwrap_or("Nenhum projeto")
        };
        let mut content = row![].spacing(6).align_y(Alignment::Center);
        if self.demo || self.selected {
            content = content.push(self.open_project_mark(15.0));
        } else {
            content = content.push(kit::icon("i-folder", 15.0, p.chrome_text));
        }
        content = content
            .push(
                text(name)
                    .size(12.5)
                    .font(HEADING_FONT)
                    .color(p.text_shell)
                    .wrapping(text::Wrapping::None),
            )
            .push(kit::icon("i-chev-d", 11.0, p.chrome_chevron));
        let control = button(content)
            .padding([3, 9])
            .on_press(Message::Navigate(Surface::Start))
            .style(move |_, status| {
                let mut style = kit::style(p, Kind::Menu, focused, status);
                if style.background.is_none() {
                    style.background = Some(p.shell_bg.into());
                }
                style.border.radius = 5.0.into();
                style
            });
        let hint = if self.selected {
            self.path.as_str()
        } else {
            "Nenhum projeto aberto · abrir a Central de projetos"
        };
        super::hint::show(
            control,
            hint,
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        )
    }
    fn agents_indicator(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let (dot, label) = if self.demo {
            (p.live_dot, "2 agentes ativos")
        } else {
            (p.chrome_chevron, "Nenhum agente")
        };
        container(
            row![
                container(Space::new())
                    .width(7)
                    .height(7)
                    .style(move |_| kit::boxed(Some(dot), iced::Color::TRANSPARENT, 0.0, 4.0)),
                text(label)
                    .size(12)
                    .color(p.chrome_text)
                    .wrapping(text::Wrapping::None)
            ]
            .spacing(6)
            .align_y(Alignment::Center),
        )
        .padding([3, 10])
        .style(move |_| kit::boxed(Some(p.shell_bg), iced::Color::TRANSPARENT, 0.0, 999.0))
        .into()
    }
    pub(super) fn gear_button(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(272);
        super::hint::show(
            button(
                container(kit::icon("i-gear", 16.0, p.chrome_text))
                    .center_x(30)
                    .center_y(30),
            )
            .padding(0)
            .on_press(Message::Navigate(Surface::Settings))
            .style(move |_, status| kit::style(p, Kind::Menu, focused, status)),
            "Configurações",
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        )
    }
    /// 38-unit title bar of the workbench.
    pub(super) fn chrome_bar(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let menus = Menu::ALL
            .iter()
            .fold(row![].align_y(Alignment::Center), |menus, menu| {
                menus.push(self.menu_trigger(*menu))
            });
        let branch = row![
            kit::icon("i-branch", 13.0, p.chrome_text),
            text(self.branch_text())
                .size(12)
                .font(CODE_FONT)
                .color(p.chrome_text)
                .wrapping(text::Wrapping::None)
        ]
        .spacing(5)
        .align_y(Alignment::Center);
        let mut bar = row![
            container(super::identity::signature_sized(
                self.appearance == crate::design::Appearance::HighContrast,
                58.0,
                18.0
            ))
            .padding(iced::Padding {
                right: 6.0,
                ..iced::Padding::ZERO
            }),
            menus,
            Space::new().width(4),
            self.project_selector(),
        ]
        .spacing(4)
        .align_y(Alignment::Center);
        if self.width >= 1180.0 && (self.demo || self.selected) {
            bar = bar.push(container(branch).padding([3, 6]));
        }
        bar = bar.push(self.centered_search(213, "Pesquisar", 320.0));
        if self.width >= 1100.0 {
            bar = bar.push(self.agents_indicator());
        }
        bar = bar
            .push(self.gear_button())
            .push(kit::avatar(p, self.initials.clone()));
        container(bar)
            .padding([0, 8])
            .height(TITLE_HEIGHT)
            .center_y(TITLE_HEIGHT)
            .width(Length::Fill)
            .clip(true)
            .style(move |_| container::Style {
                background: Some(p.shell_deep.into()),
                text_color: Some(p.text_shell),
                ..Default::default()
            })
            .into()
    }
    fn combo(
        &self,
        id: usize,
        icon: &str,
        label: String,
        min: f32,
        reason: &'static str,
    ) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(id);
        let demo = self.demo;
        let color = if demo {
            p.text_primary
        } else {
            self.unavailable_tool_tint()
        };
        // Whole-unit width (padding, icons, gaps and the measured label, at
        // least `min`), so the rules after the combos stay crisp.
        let width = (9.0 + 14.0 + 6.0 + measure(&label, 12.0, UI_FONT) + 6.0 + 12.0 + 7.0)
            .max(min)
            .round();
        let combo = button(
            container(
                row![
                    kit::icon(icon, 14.0, color),
                    text(label)
                        .size(12)
                        .color(color)
                        .width(Length::Fill)
                        .wrapping(text::Wrapping::None),
                    kit::icon("i-chev-d", 12.0, p.text_muted),
                ]
                .spacing(6)
                .align_y(Alignment::Center),
            )
            .center_y(Length::Fill),
        )
        .height(24)
        .width(width)
        .padding(iced::Padding {
            top: 0.0,
            right: 7.0,
            bottom: 0.0,
            left: 9.0,
        })
        .style(move |_, status| {
            let mut style = kit::style(p, Kind::Combo, focused, status);
            style.text_color = color;
            // Without an action: recessed and borderless, like every other
            // unavailable button, with the reason in the hint.
            if !demo {
                // High contrast mixes the ink halfway into the toolbar
                // (adaptation 32); a recessed fill there would eat that margin.
                style.background = Some(
                    if kit::is_high_contrast(p) {
                        p.toolbar_bg
                    } else {
                        p.surface_recessed
                    }
                    .into(),
                );
                style.border.width = 0.0;
            }
            style
        })
        .pipe_min(min);
        if demo {
            combo
        } else {
            super::hint::show(
                combo,
                reason,
                p,
                super::hint::Position::Below,
                super::hint::Activation::Hover,
            )
        }
    }
    fn labelled_tool<'a>(
        &self,
        id: usize,
        icon: &str,
        (label, reason): (&'a str, &'a str),
        color: iced::Color,
        strong: bool,
        message: Option<Message>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(id);
        let enabled = message.is_some() || self.demo;
        // Unavailable: faint and regular weight, the reason in the hint.
        let tint = if enabled {
            color
        } else {
            self.unavailable_tool_tint()
        };
        let mut caption = text(label).size(12).wrapping(text::Wrapping::None);
        if !enabled {
            caption = caption.color(tint);
        } else if strong {
            caption = caption.font(HEADING_FONT).color(tint);
        } else {
            caption = caption.color(p.text_secondary);
        }
        let item = button(
            container(
                row![kit::icon(icon, 14.0, tint), caption]
                    .spacing(5)
                    .align_y(Alignment::Center),
            )
            .center_y(Length::Fill),
        )
        .height(26)
        // Whole-unit width (padding, icon, gap and the measured label), so the
        // separators after it stay crisp one-unit rules as in the canvas.
        .width(
            (7.0 + 14.0
                + 5.0
                + 7.0
                + measure(
                    label,
                    12.0,
                    if enabled && strong {
                        HEADING_FONT
                    } else {
                        UI_FONT
                    },
                ))
            .round(),
        )
        .padding([0, 7])
        .on_press_maybe(message)
        .style(move |_, status| {
            let mut style = kit::style(p, Kind::Toolbar, focused, status);
            if status == button::Status::Disabled {
                style.text_color = tint;
            }
            style
        });
        super::hint::show(
            item,
            if enabled { label } else { reason },
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        )
    }
    fn plain_tool<'a>(
        &self,
        id: usize,
        icon: &str,
        label: &'a str,
        color: iced::Color,
        message: Option<Message>,
        reason: &'a str,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(id);
        let enabled = message.is_some() || self.demo;
        let tint = if enabled {
            color
        } else {
            self.unavailable_tool_tint()
        };
        super::hint::show(
            button(
                container(kit::icon(icon, 15.0, tint))
                    .center_x(29)
                    .center_y(26),
            )
            .padding(0)
            .on_press_maybe(message)
            .style(move |_, status| kit::style(p, Kind::Toolbar, focused, status)),
            if enabled { label } else { reason },
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        )
    }
    /// Ink of a toolbar command without an action: the faint icon role, mixed
    /// half way into the toolbar in high contrast (token `unavailable_tool`).
    const fn unavailable_tool_tint(&self) -> iced::Color {
        self.appearance.palette().unavailable_tool
    }
    /// Toolbar actions: id, message (or `None` when unavailable).
    pub(super) fn toolbar_actions(&self) -> [(usize, Option<Message>); 10] {
        let available = !self.busy && !self.closing;
        [
            (
                TOOLBAR[0],
                (!self.back_stack.is_empty()).then_some(Message::GoBack),
            ),
            (
                TOOLBAR[1],
                (!self.forward_stack.is_empty()).then_some(Message::GoForward),
            ),
            (TOOLBAR[2], None),
            (TOOLBAR[3], None),
            (TOOLBAR[4], None),
            (TOOLBAR[5], None),
            (
                TOOLBAR[6],
                (available && self.selected).then_some(Message::Start("good")),
            ),
            (
                TOOLBAR[7],
                (available && self.result).then_some(Message::Verify),
            ),
            (TOOLBAR[8], self.busy.then_some(Message::Cancel)),
            (TOOLBAR[9], None),
        ]
    }
    /// 34-unit toolbar under the title bar.
    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of the canvas toolbar, one entry per command"
    )]
    pub(super) fn toolbar(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let actions = self.toolbar_actions();
        let message = |i: usize| actions[i].1.clone();
        let target = if self.demo {
            "x86_64-linux".to_owned()
        } else {
            format!("{}-{}", std::env::consts::ARCH, std::env::consts::OS)
        };
        let profile = if self.demo { "dev" } else { "Perfil" };
        let mut bar = row![
            self.plain_tool(
                TOOLBAR[0],
                "i-arrow-l",
                "Voltar",
                p.text_secondary,
                message(0),
                "Voltar · sem tela anterior"
            ),
            self.plain_tool(
                TOOLBAR[1],
                "i-arrow-r",
                "Avançar",
                p.text_secondary,
                message(1),
                "Avançar · sem tela seguinte"
            ),
            kit::separator(p),
            self.plain_tool(
                TOOLBAR[2],
                "i-save",
                "Salvar",
                p.text_secondary,
                message(2),
                "Salvar · sem editor ativo"
            ),
            self.plain_tool(
                TOOLBAR[3],
                "i-undo",
                "Desfazer",
                p.text_secondary,
                message(3),
                "Desfazer · sem editor ativo"
            ),
            kit::separator(p),
            self.combo(
                TOOLBAR[4],
                "i-sliders",
                profile.into(),
                70.0,
                "Indisponível: perfis de verificação ainda não existem"
            ),
            Space::new().width(4),
            self.combo(
                TOOLBAR[5],
                "i-cpu",
                target,
                120.0,
                "Plataforma desta máquina; outros alvos ainda não existem"
            ),
            Space::new().width(6),
            self.labelled_tool(
                TOOLBAR[6],
                "i-play",
                (
                    "Executar tarefa",
                    if self.busy || self.closing {
                        "Indisponível: operação em andamento"
                    } else {
                        "Indisponível: nenhum projeto aberto"
                    }
                ),
                p.running_fg,
                true,
                message(6)
            ),
            self.labelled_tool(
                TOOLBAR[7],
                "i-check",
                (
                    "Verificar",
                    if self.busy || self.closing {
                        "Indisponível: operação em andamento"
                    } else {
                        "Indisponível: nenhum resultado a verificar"
                    }
                ),
                p.success_fg,
                false,
                message(7)
            ),
            self.plain_tool(
                TOOLBAR[8],
                "i-stop",
                "Parar",
                p.error_fg,
                message(8),
                "Parar · nada em execução"
            ),
            kit::separator(p),
            self.labelled_tool(
                TOOLBAR[9],
                "i-spark",
                (
                    "Nova sessão do agente",
                    "Indisponível: nenhum agente configurado"
                ),
                p.domain_architecture_fg,
                true,
                message(9)
            ),
        ]
        .spacing(2)
        .align_y(Alignment::Center);
        if self.demo {
            bar = bar.push(Space::new().width(Length::Fill));
        }
        column![
            container(bar)
                .padding([0, 8])
                .height(TOOLBAR_HEIGHT)
                .center_y(TOOLBAR_HEIGHT)
                .width(Length::Fill)
                .clip(true)
                .style(move |_| container::Style {
                    background: Some(p.toolbar_bg.into()),
                    ..Default::default()
                }),
            kit::line(p.pane_border, false)
        ]
        .into()
    }
    fn rail_button<'a>(
        &self,
        id: usize,
        icon: &str,
        label: &'a str,
        active: bool,
        message: Message,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(id);
        let tint = if active {
            p.action_bg
        } else {
            p.text_secondary
        };
        // Canvas: the active ring is a one-unit box-shadow outside the
        // 36-unit item, so every item takes a one-unit margin for it.
        let item = button(
            container(kit::icon(icon, 18.0, tint))
                .center_x(36)
                .center_y(36),
        )
        .padding(0)
        .on_press(message)
        .style(move |_, status| kit::style(p, Kind::Rail(active), focused, status));
        super::hint::show(
            container(item).padding(1).style(move |_| {
                if active {
                    kit::boxed(None, p.rail_ring, 1.0, 7.0)
                } else {
                    container::Style::default()
                }
            }),
            label,
            p,
            super::hint::Position::Right,
            super::hint::Activation::HoverOrFocus(focused),
        )
    }
    /// Rail controls in rendered order.
    pub(super) fn rail_controls() -> Vec<(usize, Message)> {
        let mut controls = vec![(RAIL_EXPLORER, Message::Navigation)];
        controls.extend(
            RAIL.iter()
                .enumerate()
                .map(|(i, (surface, _, _))| (RAIL_EXPLORER + 1 + i, Message::Navigate(*surface))),
        );
        controls.push((RAIL_SETTINGS, Message::Navigate(Surface::Settings)));
        controls
    }
    /// 46-unit activity rail: explorer toggle, canvas destinations, settings.
    pub(super) fn rail(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut items = column![self.rail_button(
            RAIL_EXPLORER,
            "i-folder",
            "Explorador · Ctrl+B",
            self.navigation_open,
            Message::Navigation
        )]
        // 3 between the 36-unit items, less their one-unit ring margins.
        .spacing(1)
        .width(Length::Fill)
        .align_x(Alignment::Center);
        for (i, (surface, icon, label)) in RAIL.iter().enumerate() {
            items = items.push(self.rail_button(
                RAIL_EXPLORER + 1 + i,
                icon,
                label,
                self.surface == *surface,
                Message::Navigate(*surface),
            ));
        }
        items = items
            .push(Space::new().height(Length::Fill))
            .push(self.rail_button(
                RAIL_SETTINGS,
                "i-gear",
                "Configurações",
                false,
                Message::Navigate(Surface::Settings),
            ));
        row![
            container(items)
                .width(RAIL_WIDTH)
                .height(Length::Fill)
                .padding([5, 0])
                .style(move |_| container::Style {
                    background: Some(p.surface_recessed.into()),
                    ..Default::default()
                }),
            kit::line(p.pane_border, true)
        ]
        .into()
    }
    /// Dropdown anchored under its trigger. A transparent backdrop consumes
    /// the dismissing click so it never activates an underlying control.
    pub(super) fn menu_overlay(&self, menu: Menu) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut list = column![].spacing(MENU_ITEM_GAP);
        for entry in self.menu_items(menu) {
            if entry.separator {
                list = list.push(container(kit::line(p.pane_border, false)).padding([3, 6]));
            }
            let focused = self.focus == Some(entry.id);
            let enabled = entry.action.is_some();
            list = list.push(
                button(
                    container(
                        row![
                            text(entry.label)
                                .size(13)
                                .width(Length::Fill)
                                .color(if enabled {
                                    p.text_primary
                                } else {
                                    p.text_muted
                                }),
                            text(entry.detail).size(12).color(p.text_muted),
                        ]
                        .spacing(16)
                        .align_y(Alignment::Center),
                    )
                    .center_y(Length::Fill),
                )
                .padding([0, 10])
                .height(MENU_ITEM_HEIGHT)
                .width(Length::Fill)
                .on_press_maybe(enabled.then_some(Message::MenuItem(entry.id)))
                .style(move |_, status| {
                    let mut style = kit::style(p, Kind::Flat, focused, status);
                    if !enabled {
                        style.background = None;
                    }
                    style
                }),
            );
        }
        let panel = container(list)
            .padding(4)
            .width(DROPDOWN_WIDTH)
            .style(move |_| kit::boxed(Some(p.surface_base), p.pane_border, 1.0, 4.0));
        let backdrop = mouse_area(
            container(Space::new())
                .width(Length::Fill)
                .height(Length::Fill),
        )
        .on_press(Message::Menu(None))
        .interaction(iced::mouse::Interaction::Idle);
        stack![
            backdrop,
            column![
                Space::new().height(TITLE_HEIGHT),
                row![Element::new(MenuOffset(menu)), panel]
            ]
        ]
        .width(Length::Fill)
        .height(Length::Fill)
        .into()
    }
    /// 24-unit status bar: project branch and Plugin Host on the left,
    /// operation state (and the demonstration label) on the right.
    pub(super) fn status_bar(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let item = |icon: Option<&str>, label: String| -> Element<'_, Message> {
            let mut content = row![].spacing(5).align_y(Alignment::Center);
            if let Some(name) = icon {
                content = content.push(kit::icon(name, 12.0, p.chrome_text));
            }
            content
                .push(
                    text(label)
                        .size(12)
                        .color(p.chrome_text)
                        .wrapping(text::Wrapping::None),
                )
                .into()
        };
        let mut bar = row![].spacing(16).align_y(Alignment::Center);
        if self.demo {
            // The canvas status bar follows the document: the task page
            // shows the attempt and the queue, the others the Plugin Host.
            let (left, right) = if self.surface == Surface::Tasks {
                (
                    item(Some("i-spark"), "Tentativa #3 em execução".into()),
                    "8 tarefas · 1 aguardando você",
                )
            } else {
                (
                    item(Some("i-chip"), "Plugin Host 1.0 · 6 processos".into()),
                    "1 atualização disponível",
                )
            };
            bar = bar
                .push(item(Some("i-branch"), "development".into()))
                .push(left)
                .push(Space::new().width(Length::Fill))
                .push(item(None, right.into()))
                .push(
                    row![
                        kit::art("i-f-rust", 12.0),
                        text("rust 1.99.1").size(12).color(p.chrome_text)
                    ]
                    .spacing(5)
                    .align_y(Alignment::Center),
                )
                .push(item(Some("i-info"), demo::LABEL.into()));
        } else {
            if self.selected {
                bar = bar.push(item(Some("i-branch"), self.branch_text()));
            }
            let state = if self.closing {
                "Encerrando · aguarde".to_owned()
            } else if self.busy {
                "Operação em andamento".to_owned()
            } else {
                self.focused_label().unwrap_or("Pronto").to_owned()
            };
            bar = bar
                .push(item(Some("i-chip"), "Plugin Host não conectado".into()))
                .push(Space::new().width(Length::Fill))
                .push(item(None, state))
                .push(item(
                    None,
                    self.project_label().map_or_else(
                        || "Nenhum projeto aberto".to_owned(),
                        |name| format!("Projeto · {name}"),
                    ),
                ));
        }
        let bar = container(bar)
            .padding([0, 10])
            .height(STATUS_HEIGHT)
            .center_y(STATUS_HEIGHT)
            .width(Length::Fill)
            .clip(true)
            .style(move |_| container::Style {
                background: Some(p.shell_bg.into()),
                text_color: Some(p.chrome_text),
                ..Default::default()
            });
        kit::status_edge(p, self.appearance, bar.into())
    }
}

/// Width bounds for widgets without their own limits.
trait Bounded<'a> {
    fn pipe_max(self, width: f32) -> Element<'a, Message>;
    fn pipe_min(self, width: f32) -> Element<'a, Message>;
}
impl<'a, T: Into<Element<'a, Message>>> Bounded<'a> for T {
    fn pipe_max(self, width: f32) -> Element<'a, Message> {
        container(self.into())
            .max_width(width)
            .width(Length::Fill)
            .into()
    }
    fn pipe_min(self, width: f32) -> Element<'a, Message> {
        column![self.into(), Space::new().width(width).height(0)].into()
    }
}
