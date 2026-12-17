//! S01 project hub as in the canvas v3 artboard "Main": 40-unit header,
//! welcome band, grouped recents grid with drop zone, 380-unit inspector
//! (languages, last session, sessions, start cards) and the status footer.
//! Every value comes from the recent store, the bounded project scan or the
//! session; the canvas example data appears only in a demonstration session
//! (`OX_DEMO=1`), never mixed with the user's history.
use super::kit::{self, Kind, Tone};
use super::project_facts::{Branch, Language};
use super::project_store::{self, RecentEntry};
use super::{Desktop, Element, HistoryAction, Message, Surface, demo};
use crate::design::{self, HEADING_FONT, UI_FONT};
use crate::tokens::Palette;
use iced::widget::{
    Space, button, column, container, mouse_area, row, scrollable, text, text_input,
};
use iced::{Alignment, Color, Length};
use std::path::{Path, PathBuf};

const DAY: u64 = 86_400;
/// Language filter of the recents grid.
pub(super) const LANGUAGE_FILTER: usize = 287;
/// Inspector "more actions" toggle and its pin and remove actions.
pub(super) const MORE: usize = 288;
pub(super) const PIN: usize = 289;
pub(super) const REMOVE: usize = 279;
/// Canvas grid columns: badge, project, branch, last task, opened.
const COLUMNS: [f32; 4] = [40.0, 150.0, 170.0, 90.0];
/// Canvas: the aside measures 381 to the right of the list border.
const ASIDE_WIDTH: f32 = 381.0;

/// Elapsed-time label for an opening time. The standard library has no local
/// time zone, so dates are relative instead of possibly wrong wall-clock text.
/// Why a reading covers only part of the folder, naming each cause.
const fn partial_reason(facts: &super::project_facts::ProjectFacts) -> Option<&'static str> {
    match (facts.limited, facts.unreadable) {
        (true, true) => Some(
            "Leitura parcial: limite de 20 000 entradas, 8 níveis ou 0,4 s atingido e entradas ilegíveis ignoradas.",
        ),
        (true, false) => {
            Some("Leitura parcial: limite de 20 000 entradas, 8 níveis ou 0,4 s atingido.")
        }
        (false, true) => Some("Leitura parcial: entradas ilegíveis foram ignoradas."),
        (false, false) => None,
    }
}

pub(super) fn relative(opened: Option<u64>, now: u64) -> String {
    let Some(opened) = opened else {
        return "Data desconhecida".into();
    };
    let age = now.saturating_sub(opened);
    let plural = |n: u64, one: &str, many: &str| {
        if n == 1 {
            format!("há 1 {one}")
        } else {
            format!("há {n} {many}")
        }
    };
    match age {
        0..60 => "agora".into(),
        60..3_600 => format!("há {} min", age / 60),
        3_600..DAY => format!("há {} h", age / 3_600),
        DAY..2_592_000 => plural(age / DAY, "dia", "dias"),
        2_592_000..31_536_000 => plural(age / 2_592_000, "mês", "meses"),
        _ => plural(age / 31_536_000, "ano", "anos"),
    }
}

/// Group index: 0 pinned, 1 last 24 hours, 2 last 7 days, 3 older or unknown.
pub(super) fn group_of(entry: &RecentEntry, now: u64) -> usize {
    if entry.pinned {
        return 0;
    }
    match entry.opened.map(|opened| now.saturating_sub(opened)) {
        Some(age) if age < DAY => 1,
        Some(age) if age < 7 * DAY => 2,
        _ => 3,
    }
}

/// Group labels and icons. Without a local time zone, days are elapsed
/// periods, not calendar days.
pub(super) const GROUPS: [(&str, &str); 4] = [
    ("i-pin", "Fixados"),
    ("i-clock", "Últimas 24 horas"),
    ("i-clock", "Últimos 7 dias"),
    ("i-clock", "Mais antigos"),
];

fn demo_language(mark: &str) -> &'static str {
    match mark {
        "i-f-rust" => "Rust",
        "i-f-java" => "Java",
        "i-f-ts" => "TypeScript",
        "i-f-python" => "Python",
        "i-f-kotlin" => "Kotlin",
        "i-f-md" => "Markdown",
        _ => "Outras",
    }
}

fn demo_badge(mark: &str, p: &Palette) -> Color {
    match mark {
        "i-f-rust" => p.badge_rust,
        "i-f-java" => p.badge_java,
        "i-f-ts" => p.badge_ts,
        "i-f-python" => p.badge_python,
        "i-f-kotlin" => p.badge_kotlin,
        "i-f-md" => p.badge_md,
        _ => p.explorer_bg,
    }
}

impl Desktop {
    /// Dominant language of a scanned recent project.
    fn dominant(&self, path: &Path) -> Option<Language> {
        self.facts
            .get(path)
            .and_then(|facts| facts.as_ref().ok())
            .and_then(super::project_facts::ProjectFacts::dominant)
    }

    /// Languages offered by the grid filter: dominant languages of the
    /// scanned recents (demonstration: of the fixture), in first-seen order.
    pub(super) fn filter_languages(&self) -> Vec<&'static str> {
        let mut seen: Vec<&'static str> = Vec::new();
        let labels: Vec<&'static str> = if self.demo {
            demo::RECENTS
                .iter()
                .map(|recent| demo_language(recent.mark))
                .collect()
        } else {
            self.recent
                .iter()
                .filter_map(|entry| self.dominant(&entry.path).map(Language::label))
                .collect()
        };
        for label in labels {
            if !seen.contains(&label) {
                seen.push(label);
            }
        }
        seen
    }

    /// Next language filter: all, then each detected language in turn.
    pub(super) fn next_language_filter(&self) -> Option<&'static str> {
        let languages = self.filter_languages();
        self.language_filter.map_or_else(
            || languages.first().copied(),
            |current| {
                languages
                    .iter()
                    .position(|label| *label == current)
                    .and_then(|index| languages.get(index + 1).copied())
            },
        )
    }

    /// Visible recents in rendered order: pinned first, then by elapsed time;
    /// the store's most-recent-first order is kept inside each group.
    pub(super) fn ordered_recent(&self) -> Vec<(usize, usize, &RecentEntry)> {
        let now = project_store::now_seconds();
        let mut rows: Vec<_> = self
            .visible_recent()
            .into_iter()
            .filter(|(_, entry)| {
                self.language_filter.is_none_or(|label| {
                    self.dominant(&entry.path).map(Language::label) == Some(label)
                })
            })
            .map(|(index, entry)| (group_of(entry, now), index, entry))
            .collect();
        rows.sort_by_key(|(group, index, _)| (*group, *index));
        rows
    }

    /// Demonstration rows matching the session filters, with their index.
    pub(super) fn demo_rows(&self) -> Vec<(usize, &'static demo::Recent)> {
        let filter = self.recent_filter.trim().to_lowercase();
        demo::RECENTS
            .iter()
            .enumerate()
            .filter(|(_, recent)| {
                (filter.is_empty() || recent.path.to_lowercase().contains(&filter))
                    && self
                        .language_filter
                        .is_none_or(|label| demo_language(recent.mark) == label)
            })
            .collect()
    }

    /// The inspected project: the explicit selection when still visible,
    /// otherwise the most recently opened visible project (store order),
    /// even when a pinned project leads the list.
    pub(super) fn selected_recent(&self) -> Option<&RecentEntry> {
        let rows = self.ordered_recent();
        self.start_selection
            .as_ref()
            .and_then(|selected| {
                rows.iter()
                    .find(|(_, _, entry)| &entry.path == selected)
                    .map(|(_, _, entry)| *entry)
            })
            .or_else(|| {
                rows.iter()
                    .min_by_key(|(_, index, _)| *index)
                    .map(|(_, _, entry)| *entry)
            })
    }

    /// The inspected demonstration project.
    pub(super) fn selected_demo(&self) -> Option<&'static demo::Recent> {
        let rows = self.demo_rows();
        self.start_selection
            .as_ref()
            .and_then(|selected| {
                rows.iter()
                    .find(|(_, recent)| Path::new(recent.path) == selected)
                    .map(|(_, recent)| *recent)
            })
            .or_else(|| rows.first().map(|(_, recent)| *recent))
    }

    fn branch_text_of(&self, path: &Path) -> (bool, String) {
        match self.facts.get(path) {
            Some(Ok(facts)) => match &facts.branch {
                Branch::Named(name) => (true, name.clone()),
                Branch::Absent => (true, "Sem Git".into()),
                Branch::Unavailable(reason) => (false, format!("Indisponível: {reason}")),
            },
            Some(Err(_)) => (false, "Pasta indisponível".into()),
            None if self.facts_request.as_ref().is_some_and(|r| r.path == path) => {
                (true, "Lendo…".into())
            }
            None => (true, "—".into()),
        }
    }

    fn language_badge_of<'a>(
        &self,
        path: &Path,
        size: f32,
        art: f32,
        radius: f32,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        match self.facts.get(path) {
            Some(Err(_)) => kit::badge(
                p.warning_bg,
                size,
                radius,
                kit::icon("i-warn", art * 0.8, p.warning_fg).into(),
            ),
            facts => {
                let language = facts
                    .and_then(|facts| facts.as_ref().ok())
                    .and_then(super::project_facts::ProjectFacts::dominant);
                kit::badge(
                    language_badge(language, &p),
                    size,
                    radius,
                    kit::art(language_icon(language), art).into(),
                )
            }
        }
    }

    /// 40-unit header shared by the entry windows (S01, S02).
    pub(super) fn start_header<'a>(&'a self, title: &'a str) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let plugins_focused = self.focus == Some(275);
        let plugins = button(
            container(
                row![
                    kit::icon("i-puzzle", 15.0, p.chrome_text),
                    text("Plugins").size(13).color(p.chrome_text)
                ]
                .spacing(6)
                .align_y(Alignment::Center),
            )
            .center_y(Length::Fill),
        )
        .height(28)
        .padding([0, 8])
        .on_press_maybe((!self.busy && !self.closing).then_some(Message::Navigate(Surface::Tools)))
        .style(move |_, status| kit::style(p, Kind::Menu, plugins_focused, status));
        let mut bar = row![
            super::identity::signature_sized(
                self.appearance == crate::design::Appearance::HighContrast,
                64.0,
                20.0
            ),
            container(Space::new())
                .width(1)
                .height(18)
                .style(move |_| kit::boxed(Some(p.chrome_border), Color::TRANSPARENT, 0.0, 0.0)),
            // The search keeps the S01 position on every entry screen: the
            // title slot is sized by "Tela inicial" (base layer of the stack).
            // Two units on top lower the centered title by one (canvas).
            container(iced::widget::stack![
                text("Tela inicial")
                    .size(13)
                    .font(UI_FONT)
                    .color(Color::TRANSPARENT)
                    .wrapping(text::Wrapping::None),
                text(title)
                    .size(13)
                    .font(UI_FONT)
                    .color(p.text_shell)
                    .wrapping(text::Wrapping::None),
            ])
            .padding(iced::Padding {
                top: 2.0,
                ..iced::Padding::ZERO
            }),
            self.centered_search(213, "Pesquisar projetos e comandos", 420.0),
        ]
        .spacing(12)
        .align_y(Alignment::Center);
        bar = bar.push(container(plugins).id(iced::widget::Id::from("welcome-control-275")));
        bar = bar
            .push(self.gear_button())
            .push(kit::avatar(p, self.initials.clone()));
        container(bar)
            .padding([0, 12])
            .height(40)
            .center_y(40)
            .width(Length::Fill)
            .clip(true)
            .style(move |_| container::Style {
                background: Some(p.shell_deep.into()),
                text_color: Some(p.text_shell),
                ..Default::default()
            })
            .into()
    }

    /// Entry window: header, body and the status footer.
    pub(super) fn entry_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let (title, body) = if self.surface == Surface::NewProject {
            ("Novo projeto", self.new_project_view())
        } else {
            ("Tela inicial", self.start_view())
        };
        container(column![self.start_header(title), body, self.entry_footer()].height(Length::Fill))
            .height(Length::Fill)
            .width(Length::Fill)
            .style(move |_| container::Style {
                background: Some(p.surface_base.into()),
                text_color: Some(p.text_primary),
                ..Default::default()
            })
            .into()
    }

    fn entry_footer(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let check = |ok: bool, label: String| -> Element<'_, Message> {
            row![
                kit::icon(
                    if ok { "i-check" } else { "i-x" },
                    12.0,
                    if ok { p.chrome_check } else { p.chrome_chevron }
                ),
                text(label)
                    .size(12)
                    .color(p.chrome_text)
                    .wrapping(text::Wrapping::None)
            ]
            .spacing(5)
            .align_y(Alignment::Center)
            .into()
        };
        let session = if std::env::var_os("WAYLAND_DISPLAY").is_some() {
            "Wayland"
        } else if std::env::var_os("DISPLAY").is_some() {
            "X11"
        } else {
            "Sessão gráfica desconhecida"
        };
        let mut bar = row![
            text(concat!("OX ", env!("CARGO_PKG_VERSION")))
                .size(12)
                .font(HEADING_FONT)
                .color(p.text_shell),
        ]
        .spacing(16)
        .align_y(Alignment::Center);
        if self.demo {
            bar = bar
                .push(check(true, "Rust 1.99.1".into()))
                .push(check(true, "Wayland".into()))
                .push(check(true, "Plugin Host 1.0".into()))
                .push(check(true, "2 provedores de IA conectados".into()));
        } else {
            bar = bar
                .push(check(
                    true,
                    concat!("Rust ", env!("CARGO_PKG_RUST_VERSION")).into(),
                ))
                .push(check(
                    session != "Sessão gráfica desconhecida",
                    session.into(),
                ))
                .push(check(false, "Plugin Host não conectado".into()))
                .push(check(false, "Nenhum provedor de IA conectado".into()));
        }
        bar = bar.push(Space::new().width(Length::Fill));
        if self.demo {
            // Same marker as the workbench status bar.
            bar = bar.push(
                row![
                    kit::icon("i-info", 12.0, p.chrome_text),
                    text(demo::LABEL)
                        .size(12)
                        .color(p.chrome_text)
                        .wrapping(text::Wrapping::None)
                ]
                .spacing(5)
                .align_y(Alignment::Center),
            );
        } else if self.busy {
            bar = bar.push(text("Operação em andamento").size(12).color(p.chrome_text));
        }
        bar = bar.push(text("pt-BR").size(12).color(p.chrome_text));
        let bar = container(bar)
            .padding([0, 12])
            .height(24)
            .center_y(24)
            .width(Length::Fill)
            .clip(true)
            .style(move |_| container::Style {
                background: Some(p.shell_bg.into()),
                ..Default::default()
            });
        kit::status_edge(p, self.appearance, bar.into())
    }

    pub(super) fn start_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let aside = container(
            scrollable(self.inspector())
                .id("welcome-sidebar")
                .direction(design::thin_scrollbar())
                .style(design::scrollable_style(p))
                .height(Length::Fill),
        )
        .width(if self.width < 1100.0 {
            320.0
        } else {
            ASIDE_WIDTH
        })
        .height(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.aside_bg.into()),
            ..Default::default()
        });
        let mut page = column![self.welcome_band()];
        // High contrast: the dark band and the dark page are told apart by
        // a rule instead of a fill difference.
        if self.appearance == crate::design::Appearance::HighContrast {
            page = page.push(kit::line(p.pane_border, false));
        }
        page.push(
            row![self.recent_section(), kit::line(p.pane_border, true), aside].height(Length::Fill),
        )
        .height(Length::Fill)
        .into()
    }

    /// Message of the band's resume action: the open project, else the most
    /// recently opened recent project.
    /// Label of the band's primary action: a task session is resumed only
    /// when one exists (or in the demonstration); otherwise the action
    /// reopens the most recent project and says so.
    pub(super) const fn resume_label(&self) -> &'static str {
        if self.demo || self.selected {
            "Retomar sessão"
        } else {
            "Reabrir último projeto"
        }
    }

    pub(super) fn resume_action(&self) -> Option<Message> {
        if self.closing {
            return None;
        }
        if self.demo {
            return Some(Message::DemoNotice);
        }
        if self.selected {
            return Some(Message::Navigate(Surface::Tasks));
        }
        self.project_available()
            .then(|| {
                self.recent
                    .first()
                    .map(|entry| Message::OpenRecent(entry.path.clone()))
            })
            .flatten()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn welcome_band(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let strong = |value: String| text(value).size(13).font(HEADING_FONT).color(p.text_shell);
        let muted = |value: String| text(value).size(13).color(p.chrome_muted);
        let (title, line): (&str, Element<'_, Message>) = if self.demo {
            (
                "Bem-vindo de volta",
                row![
                    muted("Sua última sessão em ".into()),
                    strong("ox".into()),
                    muted(" parou no passo 3 de 5 · há 2 horas".into())
                ]
                .into(),
            )
        } else if let Some(name) = self.project_label().filter(|_| self.selected) {
            (
                "Bem-vindo de volta",
                row![
                    muted("Projeto aberto nesta sessão: ".into()),
                    strong(name.to_owned())
                ]
                .into(),
            )
        } else if let Some(entry) = self.recent.first() {
            let name = entry
                .path
                .file_name()
                .and_then(|n| n.to_str())
                .unwrap_or("projeto local")
                .to_owned();
            (
                "Bem-vindo de volta",
                row![
                    muted("Seu último projeto aberto foi ".into()),
                    strong(name),
                    muted(format!(
                        " · {}",
                        relative(entry.opened, project_store::now_seconds())
                    ))
                ]
                .into(),
            )
        } else {
            (
                "Bem-vindo ao Ox",
                muted("Abra uma pasta ou crie um projeto para começar.".into()).into(),
            )
        };
        let mut band = row![
            container(kit::art("i-f-ox", 36.0))
                .center_x(52)
                .center_y(52)
                .style(move |_| kit::boxed(Some(p.shell_deep), p.chrome_border, 1.0, 12.0)),
            column![
                text(title).size(22).font(HEADING_FONT).color(p.text_shell),
                line
            ]
            .spacing(3),
            Space::new().width(Length::Fill),
        ]
        .spacing(18)
        .align_y(Alignment::Center);
        let resume = self.resume_action();
        if self.demo || self.selected || !self.recent.is_empty() {
            let focused = self.focus == Some(270);
            let enabled = resume.is_some();
            // The band is dark in every theme, so its light button keeps the
            // canvas light-theme white and teal play glyph everywhere.
            let light = crate::design::Appearance::Light.palette();
            band = band.push(
                container(
                    button(
                        container(
                            row![
                                kit::icon(
                                    "i-play",
                                    14.0,
                                    if enabled {
                                        light.running_fg
                                    } else {
                                        p.chrome_chevron
                                    }
                                ),
                                text(self.resume_label()).size(13).font(HEADING_FONT).color(
                                    if enabled {
                                        p.shell_deep
                                    } else {
                                        p.chrome_chevron
                                    }
                                )
                            ]
                            .spacing(8)
                            .align_y(Alignment::Center),
                        )
                        .center_y(Length::Fill),
                    )
                    .height(34)
                    .padding([0, 16])
                    .on_press_maybe(resume)
                    .style(move |_, status| {
                        let hovered =
                            matches!(status, button::Status::Hovered | button::Status::Pressed);
                        // Light button on the always-dark band (canvas), in
                        // every theme; unavailable, it becomes an outline.
                        let background = match (enabled, hovered) {
                            (false, _) => None,
                            (true, true) => Some(p.chrome_text.into()),
                            (true, false) => Some(light.surface_base.into()),
                        };
                        let edge = if focused {
                            p.focus
                        } else if enabled {
                            Color::TRANSPARENT
                        } else {
                            p.chrome_border
                        };
                        button::Style {
                            background,
                            text_color: p.shell_deep,
                            border: iced::Border {
                                color: edge,
                                width: if focused {
                                    2.0
                                } else if enabled {
                                    0.0
                                } else {
                                    1.0
                                },
                                radius: 5.0.into(),
                            },
                            ..Default::default()
                        }
                    }),
                )
                .id(iced::widget::Id::from("welcome-control-270")),
            );
        }
        container(band)
            .padding(iced::Padding {
                top: 22.0,
                right: 28.0,
                bottom: 20.0,
                left: 28.0,
            })
            .width(Length::Fill)
            .style(move |_| container::Style {
                background: Some(p.shell_bg.into()),
                ..Default::default()
            })
            .into()
    }

    fn count_label(&self) -> String {
        let count = if self.demo {
            self.demo_rows().len()
        } else {
            self.ordered_recent().len()
        };
        match count {
            0 => "nenhum projeto".into(),
            1 => "1 projeto · mais recente primeiro".into(),
            n => format!("{n} projetos · mais recente primeiro"),
        }
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn recent_section(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let filter_focused = self.focus == Some(284);
        let filter = text_input("Filtrar recentes", &self.recent_filter)
            .id("recent-filter")
            .size(12.5)
            .line_height(text::LineHeight::Absolute(16.0.into()))
            .padding(iced::Padding {
                top: 6.0,
                right: 8.0,
                bottom: 6.0,
                left: 30.0,
            })
            // Canvas label: 240 content + 8 padding each side + border.
            .width(if self.width < 1280.0 { 188 } else { 258 })
            // Editable exactly when it is in the focus order.
            .on_input_maybe(
                self.recent_filter_enabled()
                    .then_some(Message::RecentFilter),
            )
            .style(move |_, status| {
                let mut style = design::input_style(p, status);
                if !filter_focused {
                    style.border.color = p.border_neutral;
                    style.border.width = 1.0;
                }
                style.border.radius = 4.0.into();
                style
            });
        let filter = iced::widget::stack![
            container(self.tracked_input(filter, 284))
                .id(iced::widget::Id::from("welcome-control-284")),
            container(kit::icon("i-search", 13.0, p.text_muted)).padding([8, 9])
        ];
        let language_focused = self.focus == Some(LANGUAGE_FILTER);
        let language_enabled = self.language_filter_enabled();
        // Without projects to filter the combo is recessed like the text
        // filter beside it.
        let (filter_icon, filter_text) = if language_enabled {
            (p.text_secondary, p.text_primary)
        } else {
            (p.text_muted, p.text_muted)
        };
        let language = button(
            container(
                row![
                    kit::icon("i-filter", 13.0, filter_icon),
                    text(self.language_filter.unwrap_or("Todas as linguagens"))
                        .size(12)
                        .color(filter_text)
                        .width(Length::Fill)
                        .wrapping(text::Wrapping::None),
                    kit::icon("i-chev-d", 12.0, p.text_muted)
                ]
                .spacing(6)
                .align_y(Alignment::Center),
            )
            .center_y(Length::Fill),
        )
        .height(24)
        // Canvas: min-width 160, "Todas as linguagens" renders 161.
        .width(161)
        .padding(iced::Padding {
            top: 0.0,
            right: 6.0,
            bottom: 0.0,
            left: 8.0,
        })
        .on_press_maybe(language_enabled.then_some(Message::LanguageFilter))
        .style(move |_, status| {
            let mut style = kit::style(p, Kind::Combo, language_focused, status);
            if status == button::Status::Disabled {
                style.background = Some(p.surface_recessed.into());
            }
            style
        });
        let header = row![
            text("Abrir recente")
                .size(15)
                .font(HEADING_FONT)
                .color(p.text_primary),
            text(self.count_label()).size(12).color(p.text_faint),
            Space::new().width(Length::Fill),
            filter,
            container(language).id(iced::widget::Id::from("welcome-control-287")),
        ]
        .spacing(8)
        .align_y(Alignment::Center);
        let column_label = |label: &'static str| {
            text(label)
                .size(11.5)
                .font(HEADING_FONT)
                .color(p.text_secondary)
        };
        let grid_header = container(
            row![
                Space::new().width(COLUMNS[0]),
                column_label("Projeto").width(Length::Fill),
                column_label("Branch").width(COLUMNS[1]),
                column_label("Última tarefa").width(COLUMNS[2]),
                column_label("Aberto")
                    .width(COLUMNS[3])
                    .align_x(Alignment::End),
            ]
            .spacing(12)
            .align_y(Alignment::Center),
        )
        .padding([0, 14])
        .height(26)
        .center_y(26)
        .width(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.header_bg.into()),
            ..Default::default()
        });
        let mut rows = column![];
        if self.demo {
            let demo_rows = self.demo_rows();
            let mut current = None;
            for (index, recent) in &demo_rows {
                if current != Some(recent.group) {
                    current = Some(recent.group);
                    let (icon, label) = demo::GROUPS[recent.group];
                    let count = demo_rows
                        .iter()
                        .filter(|(_, r)| r.group == recent.group)
                        .count();
                    rows = rows.push(kit::group_row(
                        p,
                        29.0,
                        Some(icon),
                        label,
                        Some(count.to_string()),
                        14.0,
                    ));
                }
                rows = rows.push(self.demo_row(*index, recent));
            }
        } else {
            rows = rows.push(self.history_notices());
            let ordered = self.ordered_recent();
            if self.history_busy {
                rows = rows.push(self.pane_empty("i-clock", "Carregando histórico…", ""));
            } else if self.recent.is_empty() && self.history_error.is_none() {
                rows = rows.push(self.pane_empty(
                    "i-folder-open",
                    "Nenhum projeto recente",
                    "As pastas que você abrir aparecerão aqui, com branch, data e linguagens.",
                ));
            } else if !self.recent.is_empty() && ordered.is_empty() {
                rows = rows.push(self.pane_empty(
                    "i-filter",
                    "Nenhum projeto corresponde ao filtro",
                    "Limpe o texto ou escolha outra linguagem.",
                ));
            }
            let mut current = None;
            for (group, index, entry) in &ordered {
                if current != Some(*group) {
                    current = Some(*group);
                    let (icon, label) = GROUPS[*group];
                    let count = ordered.iter().filter(|(g, _, _)| g == group).count();
                    rows = rows.push(kit::group_row(
                        p,
                        29.0,
                        Some(icon),
                        label,
                        Some(count.to_string()),
                        14.0,
                    ));
                }
                rows = rows.push(self.recent_row(*index, entry));
            }
        }
        // Canvas: max-height 150 plus the 1.5-unit dashed border, margin 14.
        rows = rows.push(container(self.drop_zone()).padding(14).height(181));
        container(column![
            // The section's one-unit right border sits inside the canvas
            // padding box, so the header ends one unit earlier.
            container(header)
                .padding(iced::Padding {
                    top: 12.0,
                    right: 15.0,
                    bottom: 12.0,
                    left: 14.0,
                })
                .width(Length::Fill),
            kit::line(p.pane_border, false),
            grid_header,
            kit::line(p.pane_border, false),
            scrollable(rows)
                .id("main")
                .direction(design::thin_scrollbar())
                .style(design::scrollable_style(p))
                .height(Length::Fill),
        ])
        .width(Length::Fill)
        .height(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.surface_base.into()),
            ..Default::default()
        })
        .into()
    }

    fn history_notices(&self) -> Element<'_, Message> {
        let available = self.project_available();
        let Some(error) = &self.history_error else {
            return column![].into();
        };
        let mut body = column![
            self.notice("Histórico indisponível", error.as_str()),
            row![
                self.welcome_control(
                    280,
                    "Tentar novamente",
                    available.then_some(Message::History(HistoryAction::Load)),
                    super::ButtonRole::Secondary
                ),
                self.welcome_control(
                    281,
                    "Redefinir histórico…",
                    available.then_some(Message::ResetConfirmation(true)),
                    super::ButtonRole::Navigation(false)
                )
            ]
            .spacing(8)
            .wrap()
        ]
        .spacing(8);
        if self.reset_confirmation {
            body = body
                .push(self.notice("Redefinir a lista de projetos?", "A lista será esvaziada. Se o arquivo estiver corrompido, uma cópia será preservada. Seus projetos não serão alterados. Arquivos grandes demais ou de versões futuras serão preservados e a redefinição será recusada."))
                .push(
                    row![
                        self.welcome_control(
                            282,
                            "Redefinir recentes",
                            available.then_some(Message::History(HistoryAction::Reset)),
                            super::ButtonRole::Danger
                        ),
                        self.welcome_control(
                            283,
                            "Cancelar",
                            // Operable exactly when it is in the focus order.
                            available.then_some(Message::ResetConfirmation(false)),
                            super::ButtonRole::Secondary
                        )
                    ]
                    .spacing(8)
                    .wrap(),
                );
        }
        container(body).padding([12, 14]).into()
    }

    /// Grid row of the canvas: badge, name and path, branch, last task and
    /// opening time. The whole row opens the project.
    #[allow(clippy::too_many_arguments)]
    fn grid_row<'a>(
        &self,
        id: usize,
        selected: bool,
        badge: Element<'a, Message>,
        name: Element<'a, Message>,
        path: String,
        branch: (bool, String),
        task: Element<'a, Message>,
        opened: String,
        message: Option<Message>,
        hover: Message,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(id);
        let branch_color = if branch.0 {
            p.text_secondary
        } else {
            p.warning_fg
        };
        let content = row![
            container(badge).width(COLUMNS[0]),
            column![name, kit::mono(path, 11.5, p.text_muted)]
                .spacing(1)
                .width(Length::Fill)
                .clip(true),
            row![
                kit::icon(
                    if branch.0 { "i-branch" } else { "i-warn" },
                    12.0,
                    branch_color
                ),
                kit::mono(branch.1, 11.5, branch_color)
            ]
            .spacing(5)
            .align_y(Alignment::Center)
            .width(COLUMNS[1])
            .clip(true),
            container(task).width(COLUMNS[2]),
            text(opened)
                .size(12)
                .color(p.text_muted)
                .width(COLUMNS[3])
                .align_x(Alignment::End)
                .wrapping(text::Wrapping::None),
        ]
        .spacing(12)
        .align_y(Alignment::Center);
        let marker = container(Space::new())
            .width(3)
            .height(Length::Fill)
            .style(move |_| container::Style {
                background: selected.then_some(p.action_bg.into()),
                ..Default::default()
            });
        let open = button(
            row![
                marker,
                container(content)
                    .padding(iced::Padding {
                        top: 10.0,
                        right: 14.0,
                        bottom: 10.0,
                        left: 11.0,
                    })
                    .width(Length::Fill)
            ]
            .height(Length::Shrink),
        )
        .padding(0)
        .width(Length::Fill)
        .on_press_maybe(message)
        .style(move |_, status| {
            let mut style = kit::style(p, Kind::Flat, focused, status);
            if selected {
                style.background = Some(p.row_selected.into());
            }
            if status == button::Status::Disabled {
                style.text_color = p.text_primary;
            }
            style
        });
        let area = mouse_area(column![
            container(open).id(iced::widget::Id::from(format!("welcome-control-{id}"))),
            kit::line(p.canvas_bg, false)
        ]);
        // Hover inspects a row only while the rows are in the focus order.
        if self.demo || self.project_available() {
            area.on_enter(hover).into()
        } else {
            area.into()
        }
    }

    fn row_name<'a>(&self, name: String, pinned: bool) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let mut line = row![
            text(name)
                .size(13.5)
                .font(HEADING_FONT)
                .color(p.text_primary)
                .wrapping(text::Wrapping::None)
        ]
        .spacing(6)
        .align_y(Alignment::Center);
        if pinned {
            line = line.push(kit::icon("i-pin", 12.0, p.action_bg));
        }
        line.into()
    }

    fn recent_row<'a>(&'a self, index: usize, entry: &'a RecentEntry) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let path = &entry.path;
        let name = path
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("Projeto local")
            .to_owned();
        let selected = self.selected_recent().is_some_and(|s| &s.path == path);
        let display = home_relative(path.to_str().expect("history is UTF-8"));
        // The project column grows with the window by about one monospace
        // character per 13 units (20 characters at 1024, 64 at 1600).
        let budget = ((self.width - 762.0) / 13.0).clamp(16.0, 80.0);
        #[expect(
            clippy::cast_possible_truncation,
            clippy::cast_sign_loss,
            reason = "clamped to a small positive range"
        )]
        let display = elide_middle(&display, budget as usize);
        self.grid_row(
            400 + index * 2,
            selected,
            self.language_badge_of(path, 36.0, 22.0, 8.0),
            self.row_name(name, entry.pinned),
            display,
            self.branch_text_of(path),
            text("Sem tarefa registrada")
                .size(12)
                .color(p.text_muted)
                .wrapping(text::Wrapping::None)
                .into(),
            relative(entry.opened, project_store::now_seconds()),
            self.project_available()
                .then(|| Message::OpenRecent(path.clone())),
            Message::SelectRecent(path.clone()),
        )
    }

    fn demo_row(&self, index: usize, recent: &'static demo::Recent) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let selected = self
            .selected_demo()
            .is_some_and(|demo| std::ptr::eq(demo, recent));
        let (tone, label, icon) = recent.state;
        self.grid_row(
            400 + index * 2,
            selected,
            kit::badge(
                demo_badge(recent.mark, &p),
                36.0,
                8.0,
                kit::art(recent.mark, 22.0).into(),
            ),
            self.row_name(recent.name.into(), recent.pinned),
            recent.path.into(),
            (true, recent.branch.into()),
            row![kit::tone_chip(p, tone, label, Some(icon))].into(),
            recent.opened.into(),
            Some(Message::DemoNotice),
            Message::SelectRecent(PathBuf::from(recent.path)),
        )
    }

    fn drop_zone(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        kit::dashed(
            p.header_bg,
            p.dash_border,
            container(
                row![
                    kit::art("i-t-folder", 30.0),
                    column![
                        text("Arraste uma pasta para abrir")
                            .size(13)
                            .font(HEADING_FONT)
                            .color(p.text_primary),
                        text(if self.demo {
                            "O Ox detecta linguagens, specs SDD e histórico de tarefas"
                        } else {
                            "O Ox detecta linguagens e branch da pasta"
                        })
                        .size(12.5)
                        .color(p.text_muted),
                    ]
                ]
                .spacing(12)
                .align_y(Alignment::Center),
            )
            .center_x(Length::Fill)
            .center_y(Length::Fill)
            .into(),
        )
    }

    /// Inspector (aside) of the selected project and the start cards.
    #[expect(
        clippy::option_if_let_else,
        reason = "both arms extend the same details column"
    )]
    fn inspector(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut details = column![].spacing(14);
        let top: Element<'_, Message> = if self.demo {
            match self.selected_demo() {
                // The canvas details only ox; other demonstration rows say so
                // instead of borrowing ox's languages and session.
                Some(recent) if recent.name == "ox" => {
                    details = details
                        .push(self.demo_languages())
                        .push(self.last_session_card(true, None))
                        .push(self.sessions_chart());
                    self.inspector_top(
                        kit::badge(
                            demo_badge(recent.mark, &p),
                            48.0,
                            10.0,
                            kit::art(recent.mark, 30.0).into(),
                        ),
                        recent.name.into(),
                        recent.path,
                        Some(Message::DemoNotice),
                        Some(Message::DemoNotice),
                        Some(Message::DemoNotice),
                        false,
                    )
                }
                Some(recent) => {
                    details = details
                        .push(
                            column![
                                kit::caps(p, "Linguagens"),
                                text("A demonstração do canvas detalha somente o projeto ox.")
                                    .size(12)
                                    .color(p.text_muted)
                            ]
                            .spacing(3),
                        )
                        .push(self.last_session_card(false, None));
                    self.inspector_top(
                        kit::badge(
                            demo_badge(recent.mark, &p),
                            48.0,
                            10.0,
                            kit::art(recent.mark, 30.0).into(),
                        ),
                        recent.name.into(),
                        recent.path,
                        Some(Message::DemoNotice),
                        Some(Message::DemoNotice),
                        Some(Message::DemoNotice),
                        false,
                    )
                }
                None => self.inspector_empty(),
            }
        } else {
            match self.selected_recent() {
                Some(entry) => {
                    let path = &entry.path;
                    details = details
                        .push(self.languages(path))
                        .push(self.last_session_card(false, Some(entry)))
                        .push(self.sessions_chart());
                    let available = self.project_available();
                    self.inspector_top(
                        self.language_badge_of(path, 48.0, 30.0, 10.0),
                        path.file_name()
                            .and_then(|n| n.to_str())
                            .unwrap_or("Projeto local")
                            .to_owned(),
                        path.to_str().expect("history is UTF-8"),
                        (available && !matches!(self.facts.get(path), Some(Err(_))))
                            .then(|| Message::OpenRecent(path.clone())),
                        available.then(|| {
                            Message::History(HistoryAction::Pin(path.clone(), !entry.pinned))
                        }),
                        available.then(|| Message::History(HistoryAction::Remove(path.clone()))),
                        entry.pinned,
                    )
                }
                None => self.inspector_empty(),
            }
        };
        details = details
            .push(kit::line(p.pane_border, false))
            .push(kit::caps(p, "Começar"))
            .push(self.start_cards());
        column![
            top,
            container(details).padding([12, 16]).width(Length::Fill)
        ]
        .into()
    }

    fn inspector_empty(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        container(
            row![
                kit::badge(p.explorer_bg, 48.0, 10.0, kit::art("i-f-folder", 30.0).into()),
                column![
                    text("Nenhum projeto selecionado")
                        .size(15)
                        .font(HEADING_FONT)
                        .color(p.text_primary),
                    text(if self.recent.is_empty() {
                        "Abra uma pasta ou crie um projeto; ele aparecerá nos recentes com branch e linguagens."
                    } else {
                        "Passe o ponteiro ou o foco por um projeto recente para ver branch e linguagens."
                    })
                    .size(12)
                    .color(p.text_muted)
                ]
                .spacing(2)
                .width(Length::Fill)
            ]
            .spacing(12)
            .align_y(Alignment::Center),
        )
        .padding(16)
        .width(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.surface_base.into()),
            ..Default::default()
        })
        .into()
    }

    #[expect(
        clippy::too_many_arguments,
        clippy::too_many_lines,
        reason = "the inspector header takes one value per canvas slot"
    )]
    fn inspector_top<'a>(
        &'a self,
        badge: Element<'a, Message>,
        name: String,
        path: &str,
        open: Option<Message>,
        pin: Option<Message>,
        remove: Option<Message>,
        pinned: bool,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let more_focused = self.focus == Some(MORE);
        let more = super::hint::show(
            button(
                container(kit::icon("i-more", 15.0, p.text_secondary))
                    .center_x(30)
                    .center_y(30),
            )
            .padding(0)
            // Clickable exactly when it is in the focus order.
            .on_press_maybe((self.demo || self.project_available()).then_some(Message::StartMore))
            .style(move |_, status| kit::style(p, Kind::ToolbarOutlined, more_focused, status)),
            "Mais ações",
            p,
            super::hint::Position::Below,
            super::hint::Activation::HoverOrFocus(more_focused),
        );
        // The demonstration draws Nova janela as the canvas does; it still
        // has no action (one window per process in this version).
        let new_window = super::hint::show(
            if self.demo {
                kit::shown_action(p, Kind::Secondary, Some("i-external"), "Nova janela", 32.0)
            } else {
                kit::action(
                    p,
                    Kind::Secondary,
                    false,
                    Some("i-external"),
                    "Nova janela",
                    None,
                    32.0,
                )
            },
            "Várias janelas ainda não são suportadas nesta versão",
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        );
        let mut block = column![
            row![
                badge,
                column![
                    text(name)
                        .size(17)
                        .font(HEADING_FONT)
                        .color(p.text_primary)
                        .wrapping(text::Wrapping::WordOrGlyph),
                    kit::mono(
                        elide_middle(
                            &home_relative(path),
                            if self.width < 1280.0 { 30 } else { 40 }
                        ),
                        11.5,
                        p.text_muted
                    ),
                ]
                .spacing(2)
                .width(Length::Fill)
            ]
            .spacing(12)
            .align_y(Alignment::Center),
            row![
                container(kit::action(
                    p,
                    Kind::Primary,
                    self.focus == Some(285),
                    Some("i-folder-open"),
                    "Abrir",
                    open,
                    32.0
                ))
                .id(iced::widget::Id::from("welcome-control-285")),
                new_window,
                container(more).id(iced::widget::Id::from("welcome-control-288")),
            ]
            .spacing(6)
            .align_y(Alignment::Center)
        ]
        .spacing(12);
        if self.start_more {
            let rescan = self
                .selected_recent()
                .filter(|entry| {
                    // Same condition as the focus order.
                    !self.demo && self.project_available() && self.facts.contains_key(&entry.path)
                })
                .map(|entry| Message::Rescan(entry.path.clone()))
                .or_else(|| self.demo.then_some(Message::DemoNotice));
            block = block.push(
                row![
                    container(kit::action(
                        p,
                        Kind::Secondary,
                        self.focus == Some(PIN),
                        Some("i-pin"),
                        if pinned { "Desafixar" } else { "Fixar no topo" },
                        pin,
                        28.0
                    ))
                    .id(iced::widget::Id::from(format!("welcome-control-{PIN}"))),
                    container(kit::action(
                        p,
                        Kind::Secondary,
                        self.focus == Some(286),
                        Some("i-refresh"),
                        "Ler novamente",
                        rescan,
                        28.0
                    ))
                    .id(iced::widget::Id::from("welcome-control-286")),
                    container(kit::action(
                        p,
                        Kind::DangerOutline,
                        self.focus == Some(REMOVE),
                        Some("i-trash"),
                        "Remover",
                        remove,
                        28.0
                    ))
                    .id(iced::widget::Id::from(format!("welcome-control-{REMOVE}"))),
                ]
                .spacing(6)
                .wrap(),
            );
        }
        column![
            container(block)
                .padding(16)
                .width(Length::Fill)
                .style(move |_| container::Style {
                    background: Some(p.surface_base.into()),
                    ..Default::default()
                }),
            kit::line(p.pane_border, false)
        ]
        .into()
    }

    fn legend<'a>(&self, items: Vec<(Color, String, String)>) -> Element<'a, Message> {
        let p = self.appearance.palette();
        row(items.into_iter().map(|(color, label, share)| {
            row![
                container(Space::new())
                    .width(8)
                    .height(8)
                    .style(move |_| kit::boxed(Some(color), Color::TRANSPARENT, 0.0, 4.0)),
                text(label)
                    .size(11.5)
                    .line_height(text::LineHeight::Absolute(15.0.into()))
                    .color(p.text_secondary),
                text(share)
                    .size(11.5)
                    .line_height(text::LineHeight::Absolute(15.0.into()))
                    .font(HEADING_FONT)
                    .color(p.text_secondary),
            ]
            .spacing(5)
            .align_y(Alignment::Center)
            .into()
        }))
        .spacing(12)
        .wrap()
        .vertical_spacing(4)
        .into()
    }

    fn demo_languages(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let color = |label: &str| match label {
            "Python" => p.lang_python,
            "Rust" => p.lang_rust,
            "Markdown" => p.lang_markdown,
            "Shell" => p.lang_shell,
            _ => p.lang_toml,
        };
        let segments: Vec<(u16, Color)> = demo::LANGUAGES
            .iter()
            .map(|(label, share)| (share * 10, color(label)))
            .collect();
        column![
            kit::caps(p, "Linguagens"),
            // Canvas margins: 6 below the caption, 7 above the legend.
            Space::new().height(6),
            kit::stacked(p, &segments),
            Space::new().height(7),
            self.legend(
                demo::LANGUAGES
                    .iter()
                    .map(|(label, share)| (color(label), (*label).to_owned(), format!("{share}%")))
                    .collect()
            ),
        ]
        .into()
    }

    fn languages(&self, path: &Path) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let content: Element<'_, Message> = match self.facts.get(path) {
            None => text("Lendo arquivos do projeto…")
                .size(12)
                .color(p.text_muted)
                .into(),
            Some(Err(error)) => self.notice("Leitura indisponível", error.as_str()),
            Some(Ok(facts)) if facts.languages.is_empty() => {
                let mut note = column![
                    text("Nenhum arquivo de linguagem reconhecida foi encontrado nesta leitura.")
                        .size(12)
                        .color(p.text_muted)
                ]
                .spacing(3);
                if let Some(reason) = partial_reason(facts) {
                    note = note.push(text(reason).size(11.5).color(p.text_muted));
                }
                note.into()
            }
            Some(Ok(facts)) => {
                let slices = super::charts::slices(facts, &p);
                let portions = super::charts::portions(&slices);
                let total = facts.total_bytes();
                let colors: Vec<Color> = slices
                    .iter()
                    .map(|slice| {
                        slice
                            .language
                            .map_or(p.lang_other, |l| language_color(l, &p))
                    })
                    .collect();
                let segments: Vec<(u16, Color)> = portions
                    .iter()
                    .copied()
                    .zip(colors.iter().copied())
                    .collect();
                let mut chart = column![
                    kit::stacked(p, &segments),
                    Space::new().height(1),
                    self.legend(
                        slices
                            .iter()
                            .zip(colors)
                            .map(|(slice, color)| {
                                (
                                    color,
                                    slice.label.to_owned(),
                                    super::charts::percent(slice.value, total),
                                )
                            })
                            .collect()
                    )
                ]
                .spacing(3);
                if let Some(reason) = partial_reason(facts) {
                    chart = chart.push(text(reason).size(11.5).color(p.text_muted));
                }
                chart.into()
            }
        };
        column![kit::caps(p, "Linguagens"), Space::new().height(6), content].into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn last_session_card<'a>(
        &'a self,
        demo_mode: bool,
        entry: Option<&'a RecentEntry>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let chip: Element<'_, Message> = if demo_mode {
            kit::tone_chip(p, Tone::Running, "Em execução", Some("i-play"))
        } else {
            kit::tone_chip(p, Tone::Neutral, "Sem registro", None)
        };
        let header = row![
            kit::icon("i-spark", 14.0, p.domain_architecture_fg),
            text("Última sessão")
                .size(12)
                .font(HEADING_FONT)
                .color(p.text_primary),
            Space::new().width(Length::Fill),
            chip
        ]
        .spacing(6)
        .align_y(Alignment::Center);
        let rows: Vec<(&str, Element<'_, Message>)> = if demo_mode {
            vec![
                ("Tarefa", kit::value(p, "Agrupar comandos da barra")),
                (
                    "Agente",
                    row![
                        kit::art("i-p-ai", 14.0),
                        text("Implementador")
                            .size(12.5)
                            .line_height(text::LineHeight::Absolute(16.0.into()))
                            .color(p.text_primary)
                    ]
                    .spacing(5)
                    .align_y(Alignment::Center)
                    .into(),
                ),
                (
                    "Progresso",
                    row![
                        text("3 de 5 passos")
                            .size(12.5)
                            .line_height(text::LineHeight::Absolute(16.0.into()))
                            .color(p.text_primary),
                        container(row![
                            container(Space::new())
                                .width(Length::FillPortion(3))
                                .height(5)
                                .style(move |_| kit::boxed(
                                    Some(p.running_fg),
                                    Color::TRANSPARENT,
                                    0.0,
                                    3.0
                                )),
                            Space::new().width(Length::FillPortion(2))
                        ])
                        .width(Length::Fill)
                        .height(5)
                        .style(move |_| kit::boxed(
                            Some(p.group_divider),
                            Color::TRANSPARENT,
                            0.0,
                            3.0
                        ))
                    ]
                    .spacing(8)
                    .align_y(Alignment::Center)
                    .into(),
                ),
                (
                    "Pendências",
                    row![
                        kit::icon("i-shield", 12.0, p.warning_fg),
                        text("1 autorização aguardando")
                            .size(12.5)
                            .line_height(text::LineHeight::Absolute(16.0.into()))
                            .color(p.warning_fg)
                    ]
                    .spacing(5)
                    .align_y(Alignment::Center)
                    .into(),
                ),
            ]
        } else if let Some(entry) = entry {
            let (_, branch) = self.branch_text_of(&entry.path);
            let files = match self.facts.get(&entry.path) {
                Some(Ok(facts)) => format!(
                    "{}{}",
                    facts.files,
                    if facts.partial() {
                        " (leitura parcial)"
                    } else {
                        ""
                    }
                ),
                Some(Err(_)) => "Indisponível".into(),
                None => "Lendo…".into(),
            };
            vec![
                ("Tarefa", kit::value(p, "Nenhuma tarefa registrada")),
                ("Branch", kit::value(p, branch)),
                (
                    "Acesso",
                    kit::value(p, relative(entry.opened, project_store::now_seconds())),
                ),
                ("Arquivos", kit::value(p, files)),
            ]
        } else {
            // A demonstration row the canvas does not detail.
            vec![("Tarefa", kit::value(p, "Sem dados na demonstração"))]
        };
        container(column![
            // Canvas header: its rule lands one unit lower than 8 + 8.
            container(header).padding(iced::Padding {
                top: 8.0,
                right: 10.0,
                bottom: 9.0,
                left: 10.0,
            }),
            kit::line(p.canvas_bg, false),
            column(
                rows.into_iter()
                    .map(|(label, value)| kit::definition(p, label, 96.0, value))
            )
        ])
        .padding(1)
        .width(Length::Fill)
        .style(move |_| kit::boxed(Some(p.surface_base), p.pane_border, 1.0, 6.0))
        .into()
    }

    fn sessions_chart(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let chart: Element<'_, Message> = if self.demo {
            kit::columns(
                p,
                &demo::SESSIONS
                    .iter()
                    .map(|(_, count)| (count.to_string(), f32::from(*count)))
                    .collect::<Vec<_>>(),
                12.0,
                70.0,
                p.action_bg,
            )
        } else if self.width < 1280.0 {
            // Narrow windows keep the entry actions above the fold: the
            // unavailable history is stated without an empty plot.
            text("Histórico de sessões indisponível nesta versão")
                .size(12)
                .color(p.text_muted)
                .into()
        } else {
            iced::widget::stack![
                kit::columns(p, &[], 12.0, 70.0, p.action_bg),
                container(
                    text("Histórico de sessões indisponível nesta versão")
                        .size(12)
                        .color(p.text_muted)
                )
                .center_x(Length::Fill)
                .center_y(Length::Fill)
            ]
            .height(88)
            .into()
        };
        // The chart's own 17-unit band reaches the caption's 6-unit margin.
        column![kit::caps(p, "Sessões · 14 dias"), chart].into()
    }

    fn start_card<'a>(
        &self,
        id: usize,
        art: &str,
        title: &'a str,
        detail: &'a str,
        message: Option<Message>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(id);
        container(
            button(
                row![
                    kit::art(art, 34.0),
                    column![
                        text(title)
                            .size(13.5)
                            .line_height(text::LineHeight::Absolute(17.0.into()))
                            .font(HEADING_FONT)
                            .color(p.text_primary),
                        text(detail)
                            .size(12)
                            .line_height(text::LineHeight::Absolute(16.0.into()))
                            .color(p.text_muted)
                    ]
                    .spacing(1)
                    .width(Length::Fill),
                    kit::icon("i-chev-r", 14.0, p.icon_faint)
                ]
                .spacing(12)
                .align_y(Alignment::Center),
            )
            // Canvas card: 12 x 14 inside a one-unit border, 34-unit art:
            // 60 tall on whole units.
            .padding([13, 15])
            .width(Length::Fill)
            .on_press_maybe(message)
            .style(move |_, status| kit::style(p, Kind::Card, focused, status)),
        )
        .id(iced::widget::Id::from(format!("welcome-control-{id}")))
        .into()
    }

    fn start_cards(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let available = self.project_available();
        let clone = super::hint::show(
            container(kit::dashed(
                p.aside_bg,
                p.dash_border,
                container(
                    row![
                        kit::art("i-t-clone", 34.0),
                        column![
                            text("Clonar repositório")
                                .size(13.5)
                                .font(HEADING_FONT)
                                .color(kit::unavailable_text(p)),
                            text("Não disponível nesta versão")
                                .size(12)
                                .color(kit::unavailable_text(p))
                        ]
                        .spacing(1)
                        .width(Length::Fill),
                        kit::chip("Em breve", None, p.surface_recessed, p.text_secondary)
                    ]
                    .spacing(12)
                    .align_y(Alignment::Center),
                )
                // The dashed border is drawn over the box, so the canvas
                // 1-unit border plus 12 x 14 padding is 13 x 15 here.
                .padding([13, 15])
                .into(),
            ))
            .height(60),
            "Clonagem de repositórios ainda indisponível",
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        );
        let mut cards = column![
            self.start_card(
                274,
                "i-t-plus",
                "Novo projeto",
                "Pasta vazia no destino escolhido",
                available.then_some(Message::Navigate(Surface::NewProject)),
            ),
            self.start_card(
                273,
                "i-t-folder",
                "Abrir pasta…",
                "Projeto local existente",
                available.then_some(Message::ChooseFolder),
            ),
            clone,
        ]
        .spacing(14);
        if self.manual_path {
            let input = text_input("/caminho/do/projeto", &self.path)
                .id("workspace")
                .size(13)
                .padding(7);
            let input = if available {
                input.on_input(Message::Path).on_submit(Message::Select)
            } else {
                input
            };
            cards = cards.push(
                column![
                    text("Caminho da pasta").font(HEADING_FONT).size(12.5),
                    container(self.tracked_input(input, 2))
                        .id(iced::widget::Id::from("welcome-control-2")),
                    container(kit::action(
                        p,
                        Kind::Secondary,
                        self.focus == Some(3),
                        Some("i-folder-open"),
                        "Abrir caminho",
                        available.then_some(Message::Select),
                        30.0
                    ))
                    .id(iced::widget::Id::from("welcome-control-3"))
                ]
                .spacing(8),
            );
        }
        if self.picker.is_some() {
            cards = cards.push(self.paragraph(
                "Escolha uma pasta na janela aberta. Cancelar preserva o projeto atual.",
            ));
        }
        if self.busy {
            cards = cards.push(self.paragraph("Abrindo projeto…"));
        }
        cards.push(self.welcome_error()).into()
    }
}

/// Shortens `value` to `max` characters by replacing its middle with an
/// ellipsis, keeping the start (root) and the longer end (project folder).
/// A path under the user's home written with `~`, as in the canvas.
fn home_relative(path: &str) -> String {
    std::env::var("HOME")
        .ok()
        .filter(|home| !home.is_empty() && path.starts_with(home.as_str()))
        .map_or_else(
            || path.to_owned(),
            |home| format!("~{}", &path[home.len()..]),
        )
}

fn elide_middle(value: &str, max: usize) -> String {
    let count = value.chars().count();
    if count <= max {
        return value.to_owned();
    }
    let head = max.saturating_sub(1) / 3;
    let tail = max.saturating_sub(1) - head;
    let start: String = value.chars().take(head).collect();
    let end: String = value.chars().skip(count - tail).collect();
    format!("{start}…{end}")
}

/// Canvas language art (`i-f-*`) for a detected language; languages the
/// canvas does not draw get the neutral text-file mark.
pub(super) const fn language_icon(language: Option<Language>) -> &'static str {
    match language {
        Some(Language::Rust) => "i-f-rust",
        Some(Language::Python) => "i-f-python",
        Some(Language::TypeScript | Language::JavaScript) => "i-f-ts",
        Some(Language::Java) => "i-f-java",
        Some(Language::Kotlin) => "i-f-kotlin",
        Some(Language::Shell) => "i-f-shell",
        Some(Language::Markdown) => "i-f-md",
        Some(_) | None => "i-f-text",
    }
}

/// Badge fill behind a language mark (canvas recents and inspector).
pub(super) const fn language_badge(language: Option<Language>, p: &Palette) -> Color {
    match language {
        Some(Language::Rust) => p.badge_rust,
        Some(Language::Python) => p.badge_python,
        Some(Language::TypeScript | Language::JavaScript) => p.badge_ts,
        Some(Language::Java) => p.badge_java,
        Some(Language::Kotlin) => p.badge_kotlin,
        Some(Language::Markdown) => p.badge_md,
        Some(_) | None => p.explorer_bg,
    }
}

/// Series color of a language in the stacked bar.
pub(super) const fn language_color(language: Language, p: &Palette) -> Color {
    match language {
        Language::Rust => p.lang_rust,
        Language::Python => p.lang_python,
        Language::Markdown => p.lang_markdown,
        Language::Shell => p.lang_shell,
        Language::Toml => p.lang_toml,
        Language::Java => p.lang_java,
        Language::Kotlin => p.lang_kotlin,
        Language::TypeScript | Language::JavaScript => p.lang_ts,
        _ => p.lang_other,
    }
}

pub(super) fn language_art<'a>(language: Option<Language>, size: f32) -> Element<'a, Message> {
    super::kit::art(language_icon(language), size).into()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn long_paths_keep_their_root_and_project_folder() {
        assert_eq!(elide_middle("/home/a/b", 20), "/home/a/b");
        let long = "/tmp/very/long/directory/structure/for/project-name";
        let short = elide_middle(long, 24);
        assert_eq!(short.chars().count(), 24);
        assert!(short.starts_with("/tmp/v"));
        assert!(short.ends_with("project-name"));
        assert!(short.contains('…'));
    }

    #[test]
    fn relative_labels_and_groups_follow_elapsed_time() {
        let now = 10 * 365 * DAY;
        assert_eq!(relative(None, now), "Data desconhecida");
        assert_eq!(relative(Some(now + 50), now), "agora");
        assert_eq!(relative(Some(now - 59), now), "agora");
        assert_eq!(relative(Some(now - 120), now), "há 2 min");
        assert_eq!(relative(Some(now - 3 * 3_600), now), "há 3 h");
        assert_eq!(relative(Some(now - DAY), now), "há 1 dia");
        assert_eq!(relative(Some(now - 9 * DAY), now), "há 9 dias");
        assert_eq!(relative(Some(now - 31 * DAY), now), "há 1 mês");
        assert_eq!(relative(Some(now - 70 * DAY), now), "há 2 meses");
        assert_eq!(relative(Some(now - 800 * DAY), now), "há 2 anos");
        let entry = |opened, pinned| RecentEntry::new("/p", opened, pinned);
        assert_eq!(group_of(&entry(Some(now - 10), true), now), 0);
        assert_eq!(group_of(&entry(None, true), now), 0);
        assert_eq!(group_of(&entry(Some(now - 10), false), now), 1);
        assert_eq!(group_of(&entry(Some(now - 2 * DAY), false), now), 2);
        assert_eq!(group_of(&entry(Some(now - 8 * DAY), false), now), 3);
        assert_eq!(group_of(&entry(None, false), now), 3);
    }
}
