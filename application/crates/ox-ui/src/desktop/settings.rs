//! S13/S14 settings window as in the canvas v3 "Cfg*" artboards: 36-unit
//! header with the scope switch, 260-unit category tree with colored tiles,
//! breadcrumb bar, ruled sections of label|control rows and the
//! Cancelar/Aplicar/OK footer. Only session preferences exist: General holds
//! the real controls; integration pages keep the canvas structure with
//! honest empty states, and the canvas example data appears only in a
//! demonstration session (`OX_DEMO=1`).
use super::kit::{self, Kind, Tone};
use super::{Appearance, Density, Desktop, Element, Message};
use crate::design::{self, CODE_FONT, HEADING_FONT};
use iced::widget::{
    Space, button, column, container, responsive, row, scrollable, text, text_input,
};
use iced::{Alignment, Color, Length};

#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
pub(super) enum Page {
    #[default]
    General,
    Keyboard,
    Models,
    Agents,
    Permissions,
    Execution,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(super) enum Target {
    Page(Page),
    /// Opens S12; the session preview is kept, as with OK.
    Plugins,
    /// Listed category without a page in this version.
    Soon,
}

pub(super) struct Category {
    pub(super) id: usize,
    pub(super) label: &'static str,
    /// Canvas category tile (`i-t-*`).
    pub(super) tile: &'static str,
    pub(super) target: Target,
}

pub(super) const SEARCH: usize = 700;
pub(super) const CLOSE: usize = 701;
pub(super) const RESTORE: usize = 702;
pub(super) const APPLY: usize = 703;
pub(super) const MOTION: usize = 704;
/// Keyboard page: shortcut search field and category filter.
pub(super) const SHORTCUT_SEARCH: usize = 705;
pub(super) const SHORTCUT_CATEGORY: usize = 706;
/// Categories of the shortcut table, in filter cycle order.
const SHORTCUT_CATEGORIES: [&str; 4] = ["Geral", "Janela", "Navegação", "Projeto"];

/// Next category of the shortcut filter: all, then each category, then all.
pub(super) fn next_shortcut_category(current: Option<&'static str>) -> Option<&'static str> {
    current.map_or(Some(SHORTCUT_CATEGORIES[0]), |category| {
        SHORTCUT_CATEGORIES
            .iter()
            .position(|c| *c == category)
            .and_then(|i| SHORTCUT_CATEGORIES.get(i + 1))
            .copied()
    })
}

/// Whole-pixel line height, so stacked rows and rules land on pixel rows.
const fn lh(px: f32) -> text::LineHeight {
    text::LineHeight::Absolute(iced::Pixels(px))
}
/// Label column of a setting row: the canvas `minmax(220px, 340px)`.
const ROW_LABEL: f32 = 340.0;
const ROW_LABEL_NARROW: f32 = 240.0;

const fn category(id: usize, label: &'static str, tile: &'static str, target: Target) -> Category {
    Category {
        id,
        label,
        tile,
        target,
    }
}

pub(super) const TREE: [(&str, &[Category]); 5] = [
    (
        "Ambiente",
        &[
            category(
                710,
                "Geral e aparência",
                "i-t-palette",
                Target::Page(Page::General),
            ),
            category(
                711,
                "Teclado e atalhos",
                "i-t-keyboard",
                Target::Page(Page::Keyboard),
            ),
            category(712, "Idioma e região", "i-t-globe", Target::Soon),
            category(713, "Notificações", "i-t-bell", Target::Soon),
        ],
    ),
    (
        "IA e agentes",
        &[
            category(
                714,
                "Modelos e provedores",
                "i-t-chip",
                Target::Page(Page::Models),
            ),
            category(715, "Agentes", "i-t-spark", Target::Page(Page::Agents)),
            category(719, "Contexto e compactação", "i-t-book", Target::Soon),
        ],
    ),
    (
        "Segurança",
        &[
            category(
                716,
                "Permissões",
                "i-t-shield",
                Target::Page(Page::Permissions),
            ),
            category(720, "Dados e privacidade", "i-t-lock", Target::Soon),
        ],
    ),
    (
        "Projeto",
        &[
            category(
                717,
                "Execução e verificação",
                "i-t-play",
                Target::Page(Page::Execution),
            ),
            category(721, "Controle de versão", "i-t-branch", Target::Soon),
            category(722, "Especificações SDD", "i-t-check", Target::Soon),
        ],
    ),
    (
        "Extensões",
        &[category(718, "Plugins", "i-t-puzzle", Target::Plugins)],
    ),
];

impl Page {
    pub(super) fn category(self) -> (&'static str, &'static Category) {
        TREE.iter()
            .find_map(|(group, items)| {
                items
                    .iter()
                    .find(|item| item.target == Target::Page(self))
                    .map(|item| (*group, item))
            })
            .expect("every page is in the tree")
    }
}

/// Categories matching the tree search, in rendered order.
pub(super) fn visible_tree(query: &str) -> Vec<(&'static str, Vec<&'static Category>)> {
    let query = query.trim().to_lowercase();
    TREE.iter()
        .filter_map(|(group, items)| {
            let matches: Vec<_> = items
                .iter()
                .filter(|item| {
                    query.is_empty()
                        || item.label.to_lowercase().contains(&query)
                        || group.to_lowercase().contains(&query)
                })
                .collect();
            (!matches.is_empty()).then_some((*group, matches))
        })
        .collect()
}

impl Desktop {
    pub(super) fn settings_dirty(&self) -> bool {
        self.settings_changes() > 0
    }

    /// Preferences changed since the window opened.
    fn settings_changes(&self) -> usize {
        self.settings_origin.as_ref().map_or(0, |origin| {
            usize::from(origin.appearance != self.appearance)
                + usize::from(origin.density != self.density)
                + usize::from(origin.reduced_motion != self.reduced_motion)
        })
    }

    pub(super) fn settings_restorable(&self) -> bool {
        self.settings_page == Page::General
            && (self.appearance != Appearance::default()
                || self.density != Density::default()
                || self.reduced_motion)
    }

    /// Focus order of the settings window, matching the rendered order.
    pub(super) fn settings_controls(&self) -> Vec<(usize, Message)> {
        let mut controls = vec![(CLOSE, Message::BackSettings), (SEARCH, Message::Activate)];
        for (_, items) in visible_tree(&self.settings_query) {
            for item in items {
                match item.target {
                    Target::Page(page) => controls.push((item.id, Message::SettingsPage(page))),
                    Target::Plugins => controls.push((item.id, Message::SettingsPlugins)),
                    Target::Soon => {}
                }
            }
        }
        if self.settings_restorable() {
            controls.push((RESTORE, Message::RestoreSettings));
        }
        if self.settings_page == Page::Keyboard {
            controls.push((SHORTCUT_SEARCH, Message::Activate));
            controls.push((SHORTCUT_CATEGORY, Message::ShortcutCategory));
        }
        if self.settings_page == Page::General {
            controls.extend(
                Appearance::ALL
                    .iter()
                    .enumerate()
                    .map(|(i, a)| (220 + i, Message::Appearance(*a))),
            );
            controls.extend([
                (224, Message::Density(Density::Compact)),
                (223, Message::Density(Density::Comfortable)),
                (MOTION, Message::ToggleReducedMotion),
            ]);
        }
        controls.push((225, Message::BackSettings));
        if self.settings_dirty() {
            controls.push((APPLY, Message::ApplySettings));
        }
        controls.push((226, Message::SaveSettings));
        controls
    }

    fn scope_switch(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let segment = |content: Element<'static, Message>, active: bool| {
            container(content)
                .padding([0, 10])
                .center_y(24)
                .style(move |_| container::Style {
                    background: active.then_some(p.action_bg.into()),
                    ..Default::default()
                })
        };
        let (first, second): (&str, String) = if self.demo {
            ("Usuário", "Projeto ox".into())
        } else {
            ("Esta sessão", "Projeto".into())
        };
        let project_color = if self.demo {
            p.chrome_text
        } else {
            p.chrome_chevron
        };
        let project: Element<'static, Message> = if self.demo {
            kit::art("i-f-rust", 12.0).into()
        } else {
            kit::icon("i-folder", 12.0, project_color).into()
        };
        let switch = container(row![
            segment(
                row![
                    kit::icon("i-user", 12.0, p.action_text),
                    text(first).size(12).font(HEADING_FONT).color(p.action_text)
                ]
                .spacing(5)
                .align_y(Alignment::Center)
                .into(),
                true
            ),
            segment(
                row![project, text(second).size(12).color(project_color)]
                    .spacing(5)
                    .align_y(Alignment::Center)
                    .into(),
                false
            ),
        ])
        .padding(1)
        .clip(true)
        .style(move |_| kit::boxed(None, p.chrome_border, 1.0, 4.0));
        if self.demo {
            switch.into()
        } else {
            super::hint::show(
                switch,
                "As preferências valem nesta sessão; configurações por projeto ainda não existem",
                p,
                super::hint::Position::Below,
                super::hint::Activation::Hover,
            )
        }
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    pub(super) fn settings_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let close_focused = self.focus == Some(CLOSE);
        // RQ-02: canvas example data on these pages is always labelled.
        let demo_label: Element<'_, Message> = if self.demo {
            kit::tone_chip(p, Tone::Warning, super::demo::LABEL, Some("i-info"))
        } else {
            Space::new().into()
        };
        let header = container(
            row![
                super::identity::signature_sized(
                    self.appearance == Appearance::HighContrast,
                    52.0,
                    16.0
                ),
                container(Space::new())
                    .width(1)
                    .height(16)
                    .style(move |_| kit::boxed(
                        Some(p.chrome_border),
                        Color::TRANSPARENT,
                        0.0,
                        0.0
                    )),
                row![
                    kit::icon("i-gear", 14.0, p.text_shell),
                    text("Configurações").size(13).color(p.text_shell)
                ]
                .spacing(6)
                .align_y(Alignment::Center),
                Space::new().width(Length::Fill),
                demo_label,
                text("Aplicando em").size(12).color(p.chrome_chevron),
                self.scope_switch(),
                container(super::hint::show(
                    button(
                        container(kit::icon("i-x", 16.0, p.chrome_text))
                            .center_x(30)
                            .center_y(30)
                    )
                    .padding(0)
                    .on_press(Message::BackSettings)
                    .style(move |_, status| kit::style(
                        p,
                        Kind::Menu,
                        close_focused,
                        status
                    )),
                    "Fechar sem salvar · Esc",
                    p,
                    super::hint::Position::Below,
                    super::hint::Activation::HoverOrFocus(close_focused),
                ))
                .padding(iced::Padding {
                    left: 6.0,
                    ..iced::Padding::ZERO
                })
                .id(iced::widget::Id::from(format!("welcome-control-{CLOSE}"))),
            ]
            .spacing(10)
            .align_y(Alignment::Center),
        )
        .padding(iced::Padding {
            top: 0.0,
            right: 6.0,
            bottom: 0.0,
            left: 12.0,
        })
        .height(36)
        .center_y(36)
        .width(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.shell_deep.into()),
            ..Default::default()
        });
        container(
            column![
                header,
                row![
                    container(self.settings_tree())
                        .width(if self.width < 900.0 { 220 } else { 260 })
                        .height(Length::Fill),
                    kit::line(p.pane_border, true),
                    column![
                        self.settings_page_view(),
                        kit::line(p.pane_border, false),
                        self.settings_footer()
                    ]
                    .width(Length::Fill)
                    .height(Length::Fill)
                ]
                .height(Length::Fill),
            ]
            .height(Length::Fill),
        )
        .width(Length::Fill)
        .height(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.surface_base.into()),
            text_color: Some(p.text_primary),
            ..Default::default()
        })
        .into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn settings_tree(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let focused = self.focus == Some(SEARCH);
        // Canvas field: 28 inside a one-unit border (30 in all).
        let search = text_input("Pesquisar configurações", &self.settings_query)
            .id("settings-search")
            .size(12.5)
            .line_height(lh(18.0))
            .padding(iced::Padding {
                top: 6.0,
                right: 8.0,
                bottom: 6.0,
                left: 30.0,
            })
            .on_input(Message::SettingsQuery)
            .style(move |_, status| {
                let mut style = design::input_style(p, status);
                if !focused {
                    style.border.color = p.border_neutral;
                    style.border.width = 1.0;
                }
                style.border.radius = 4.0.into();
                style
            });
        let search = iced::widget::stack![
            container(self.tracked_input(search, SEARCH))
                .id(iced::widget::Id::from(format!("welcome-control-{SEARCH}"))),
            container(kit::icon("i-search", 13.0, p.text_muted)).padding([8, 9])
        ];
        let mut tree = column![];
        let groups = visible_tree(&self.settings_query);
        if groups.is_empty() {
            tree = tree.push(
                container(
                    text("Nenhuma categoria corresponde à pesquisa.")
                        .size(12.5)
                        .color(p.text_secondary),
                )
                .padding([8, 10]),
            );
        }
        for (group, items) in groups {
            tree = tree.push(
                container(
                    text(group.to_uppercase())
                        .size(11)
                        .line_height(lh(14.0))
                        .font(HEADING_FONT)
                        .color(p.text_faint),
                )
                .padding(iced::Padding {
                    top: 10.0,
                    right: 10.0,
                    bottom: 2.0,
                    left: 10.0,
                }),
            );
            for item in items {
                tree = tree.push(self.tree_item(item));
            }
        }
        // Canvas links (the action hover role) in the demonstration; muted in real mode,
        // where importing and exporting do not exist.
        let transfer_color = if self.demo {
            p.action_hover
        } else {
            p.unavailable_tool_text
        };
        let transfer = |icon: &str, label: &'static str| {
            row![
                kit::icon(icon, 12.0, transfer_color),
                // 16-unit lines: the footer is 10 + 16 + 6 + 16 + 10, so its
                // rule sits on a whole unit as in the canvas.
                text(label)
                    .size(12)
                    .line_height(lh(16.0))
                    .color(transfer_color)
            ]
            .spacing(6)
            .align_y(Alignment::Center)
        };
        let transfers = super::hint::show(
            column![
                transfer("i-download", "Importar configurações…"),
                transfer("i-save", "Exportar configurações…")
            ]
            .spacing(6),
            "Indisponível: as preferências desta versão não são gravadas em arquivo",
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        );
        container(column![
            container(search).padding(10),
            scrollable(tree.padding(iced::Padding {
                bottom: 10.0,
                ..iced::Padding::ZERO
            }))
            .id("settings-tree")
            .direction(design::thin_scrollbar())
            .style(design::scrollable_style(p))
            .height(Length::Fill),
            kit::line(p.pane_border, false),
            container(transfers).padding(10).width(Length::Fill),
        ])
        .height(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.toolbar_bg.into()),
            ..Default::default()
        })
        .into()
    }

    fn tree_item(&self, item: &'static Category) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let selected = item.target == Target::Page(self.settings_page);
        let focused = self.focus == Some(item.id);
        let message = match item.target {
            Target::Page(page) => Some(Message::SettingsPage(page)),
            Target::Plugins => Some(Message::SettingsPlugins),
            Target::Soon => None,
        };
        let enabled = message.is_some();
        let mut label = text(item.label).size(12.5).color(if selected {
            p.text_strong
        } else if enabled {
            p.text_primary
        } else {
            kit::unavailable_text(p)
        });
        if selected {
            label = label.font(HEADING_FONT);
        }
        let mut content = row![
            kit::art(item.tile, 18.0).opacity(if enabled { 1.0_f32 } else { 0.55 }),
            label.width(Length::Fill)
        ]
        .spacing(8)
        .align_y(Alignment::Center);
        match item.target {
            Target::Soon => {
                content = content.push(text("Em breve").size(11).color(kit::unavailable_text(p)));
            }
            Target::Plugins => {
                content = content.push(kit::icon("i-external", 12.0, p.icon_faint));
            }
            Target::Page(_) => {
                if selected && self.settings_dirty() && self.settings_page == Page::General {
                    content =
                        content.push(container(Space::new()).width(7).height(7).style(move |_| {
                            kit::boxed(Some(p.action_bg), Color::TRANSPARENT, 0.0, 4.0)
                        }));
                }
            }
        }
        let marker = container(Space::new())
            .width(2)
            .height(28)
            .style(move |_| container::Style {
                background: selected.then_some(p.action_bg.into()),
                ..Default::default()
            });
        container(
            button(row![
                marker,
                container(content)
                    .padding([0, 8])
                    .center_y(28)
                    .width(Length::Fill)
            ])
            .padding(0)
            .width(Length::Fill)
            .on_press_maybe(message)
            .style(move |_, status| {
                let mut style = kit::style(p, Kind::Flat, focused, status);
                if selected {
                    style.background = Some(p.row_selected.into());
                }
                style
            }),
        )
        .id(iced::widget::Id::from(format!(
            "welcome-control-{}",
            item.id
        )))
        .into()
    }

    fn settings_page_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let page = self.settings_page;
        let (group, category) = page.category();
        let group = if page == Page::Execution {
            if self.demo { "Projeto ox" } else { "Projeto" }
        } else {
            group
        };
        let restore_focused = self.focus == Some(RESTORE);
        let restore_enabled = self.settings_restorable();
        let restore_color = if restore_enabled {
            p.link
        } else {
            p.text_muted
        };
        // Canvas inline flow: "Grupo › Página" separated by spaces.
        let crumb_spans: Vec<iced::widget::text::Span<'_, (), iced::Font>> = vec![
            iced::widget::span(group).color(p.text_secondary),
            iced::widget::span(" "),
            iced::widget::span("›").color(p.icon_faint),
            iced::widget::span(" "),
            iced::widget::span(category.label)
                .font(HEADING_FONT)
                .color(p.text_strong),
        ];
        let crumbs = row![
            iced::widget::rich_text(crumb_spans)
                .size(12.5)
                .line_height(lh(16.0))
                .wrapping(text::Wrapping::None),
            Space::new().width(Length::Fill),
            container(
                button(
                    row![
                        kit::icon("i-undo", 12.0, restore_color),
                        text("Restaurar esta página")
                            .size(12)
                            .line_height(lh(16.0))
                            .color(restore_color)
                    ]
                    .spacing(5)
                    .align_y(Alignment::Center),
                )
                .padding(iced::Padding {
                    left: 4.0,
                    ..iced::Padding::ZERO
                })
                .on_press_maybe(restore_enabled.then_some(Message::RestoreSettings))
                .style(move |_, status| kit::style(
                    p,
                    Kind::Flat,
                    restore_focused,
                    status
                )),
            )
            .id(iced::widget::Id::from(format!("welcome-control-{RESTORE}"))),
        ]
        .spacing(10)
        .align_y(Alignment::Center);
        let body: Element<'_, Message> = match page {
            Page::General => self.general_page(),
            Page::Keyboard => self.keyboard_page(),
            Page::Models => self.models_page(),
            Page::Agents => self.agents_page(),
            Page::Permissions => self.permissions_page(),
            Page::Execution => self.execution_page(),
        };
        column![
            container(crumbs).padding([10, 24]).width(Length::Fill),
            kit::line(p.panel_divider, false),
            scrollable(container(body).padding(iced::Padding {
                top: 16.0,
                right: 24.0,
                bottom: 8.0,
                left: 36.0,
            }))
            .id("main")
            .direction(design::thin_scrollbar())
            .style(design::scrollable_style(p))
            .width(Length::Fill)
            .height(Length::Fill)
        ]
        .height(Length::Fill)
        .into()
    }

    /// Canvas section: 13-unit heading followed by a rule, then its rows.
    fn cfg_section<'a>(
        &self,
        title: &'a str,
        note: Option<&'a str>,
        rows: Vec<Element<'a, Message>>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let mut heading = row![
            text(title)
                .size(13)
                .line_height(lh(17.0))
                .font(HEADING_FONT)
                .color(p.text_strong)
                .wrapping(text::Wrapping::None),
            container(kit::line(p.pane_border, false)).width(Length::Fill)
        ]
        .spacing(10)
        .align_y(Alignment::Center);
        if let Some(note) = note {
            heading = heading.push(text(note).size(12).color(p.text_muted));
        }
        let mut content = column![container(heading).padding(iced::Padding {
            bottom: 4.0,
            ..iced::Padding::ZERO
        })];
        for row in rows {
            content = content.push(row);
        }
        container(content)
            .padding(iced::Padding {
                bottom: 18.0,
                ..iced::Padding::ZERO
            })
            .into()
    }

    /// Canvas setting row: label (and description) in a 340-unit column,
    /// control after a 16-unit gap; a changed value carries a left marker.
    fn setting<'a>(
        &self,
        label: &'a str,
        description: Option<&'a str>,
        changed: bool,
        control: Element<'a, Message>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let mut text_block = column![
            text(label)
                .size(13)
                .line_height(lh(17.0))
                .color(p.text_primary)
        ]
        .spacing(1);
        if let Some(description) = description {
            text_block = text_block.push(
                text(description)
                    .size(12)
                    .line_height(lh(16.0))
                    .color(p.text_muted),
            );
        }
        let marker = container(Space::new())
            .width(4)
            .height(16)
            .style(move |_| container::Style {
                background: changed.then_some(p.action_bg.into()),
                border: iced::Border {
                    radius: 2.0.into(),
                    ..Default::default()
                },
                ..Default::default()
            });
        // Canvas rows pad 8 around the taller of the label block and the
        // control: 34 with checks or text, 43 with a 26-unit stepper.
        column![
            container(
                row![
                    marker,
                    Space::new().width(4),
                    text_block.width(if self.width < 1280.0 {
                        ROW_LABEL_NARROW
                    } else {
                        ROW_LABEL
                    }),
                    Space::new().width(16),
                    container(control).width(Length::Fill),
                ]
                .align_y(Alignment::Center)
            )
            .padding([8, 0]),
            kit::line(p.canvas_bg, false)
        ]
        .into()
    }

    fn origin_differs(&self, check: impl Fn(&super::SettingsOrigin) -> bool) -> bool {
        self.settings_origin.as_ref().is_some_and(check)
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn theme_card(&self, index: usize, appearance: Appearance) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let preview = appearance.palette();
        let id = 220 + index;
        let selected = self.appearance == appearance;
        let focused = self.focus == Some(id);
        // Canvas miniatures: light and dark use the canvas preview colors;
        // high contrast shows the product's real theme (adaptation 8).
        let (shell, side, main, accent, neutral) = match appearance {
            Appearance::Light => (
                preview.shell_bg,
                preview.surface_recessed,
                preview.surface_base,
                preview.preview_accent,
                preview.border_decorative,
            ),
            Appearance::Dark => (
                preview.preview_dark_shell,
                preview.preview_dark_side,
                preview.preview_dark_main,
                preview.preview_accent,
                preview.preview_dark_line,
            ),
            Appearance::HighContrast => (
                preview.shell_bg,
                preview.surface_recessed,
                preview.surface_base,
                preview.action_hover,
                preview.border_decorative,
            ),
        };
        let fill = |color: Color, radius: iced::border::Radius| {
            move |_: &iced::Theme| container::Style {
                background: Some(color.into()),
                border: iced::Border {
                    radius,
                    ..Default::default()
                },
                ..Default::default()
            }
        };
        let bar = |color: Color, width: u16| {
            row![
                container(Space::new())
                    .width(Length::FillPortion(width))
                    .height(3)
                    .style(move |_| kit::boxed(Some(color), Color::TRANSPARENT, 0.0, 2.0)),
                Space::new().width(Length::FillPortion(100 - width))
            ]
        };
        let inner = 4.0;
        let miniature = container(column![
            container(Space::new())
                .width(Length::Fill)
                .height(10)
                .style(fill(shell, iced::border::Radius::default().top(inner))),
            row![
                // 24% of the 148-unit inner width, whole units so no seam
                // shows between the two fills.
                container(Space::new())
                    .width(36)
                    .height(Length::Fill)
                    .style(fill(
                        side,
                        iced::border::Radius::default().bottom_left(inner)
                    )),
                container(
                    column![
                        bar(accent, 70),
                        bar(neutral, 55),
                        bar(neutral, 85),
                        bar(neutral, 40),
                        bar(accent, 62),
                    ]
                    .spacing(4)
                )
                .padding([7, 8])
                .width(Length::Fill)
                .height(Length::Fill)
                .style(fill(
                    main,
                    iced::border::Radius::default().bottom_right(inner)
                ))
            ]
            .height(Length::Fill)
        ])
        // 82 inside a one-unit border (content box): 150 x 84.
        .width(150)
        .height(84)
        .padding(1)
        .style(move |_| {
            kit::boxed(
                None,
                if appearance == Appearance::HighContrast {
                    preview.text_strong
                } else {
                    p.pane_border
                },
                1.0,
                5.0,
            )
        });
        // The selection ring sits outside the card (canvas box-shadow), so
        // every card reserves its two units.
        let miniature = container(miniature).padding(2).style(move |_| {
            kit::boxed(
                None,
                if selected {
                    p.action_bg
                } else {
                    Color::TRANSPARENT
                },
                2.0,
                7.0,
            )
        });
        let radio = container(if selected {
            container(Space::new())
                .width(6)
                .height(6)
                .style(move |_| kit::boxed(Some(p.action_bg), Color::TRANSPARENT, 0.0, 3.0))
        } else {
            container(Space::new())
        })
        .center_x(13)
        .center_y(13)
        .style(move |_| {
            kit::boxed(
                Some(p.surface_base),
                if selected { p.action_bg } else { p.text_muted },
                1.0,
                7.0,
            )
        });
        let caption = text(appearance.label())
            .size(12.5)
            .line_height(lh(17.0))
            .color(p.text_primary);
        let caption = if selected {
            caption.font(HEADING_FONT)
        } else {
            caption
        };
        container(
            button(
                column![
                    miniature,
                    container(row![radio, caption].spacing(6).align_y(Alignment::Center))
                        .padding([0, 2])
                ]
                // Canvas: the caption line starts 3 below the ring.
                .spacing(3),
            )
            .padding(0)
            .on_press(Message::Appearance(appearance))
            .style(move |_, status| {
                let mut style = kit::style(p, Kind::Flat, focused, status);
                style.background = None;
                style
            }),
        )
        .id(iced::widget::Id::from(format!("welcome-control-{id}")))
        .into()
    }

    /// Canvas segmented control; `None` segments are listed but unavailable.
    fn segmented<'a>(
        &self,
        segments: Vec<(Option<usize>, &'a str, bool, Option<Message>)>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let count = segments.len();
        let mut bar = row![];
        // Fractional position of the next segment, so each 1-unit divider
        // snaps where the canvas inline layout puts it.
        let mut position = 0.0_f32;
        for (index, (id, label, active, message)) in segments.into_iter().enumerate() {
            let focused = id.is_some() && self.focus == id;
            let enabled = message.is_some();
            let shown = enabled || self.demo;
            let mut caption = text(label).size(12).color(if active {
                p.text_strong
            } else if shown {
                p.text_secondary
            } else {
                p.text_muted
            });
            if active {
                caption = caption.font(HEADING_FONT);
            }
            // Canvas segments are the label's exact advance plus 10 each
            // side; edges snap to the nearest unit (no per-segment ceiling).
            let font = if active {
                HEADING_FONT
            } else {
                design::UI_FONT
            };
            let end = position + super::chrome::measure(label, 12.0, font) + 20.0;
            let width = end.round() - position.round();
            position = end + 1.0;
            let segment = button(container(caption).center_x(width).center_y(24))
                .padding(0)
                .on_press_maybe(message)
                .style(move |_, status| {
                    let hovered = matches!(status, button::Status::Hovered) && enabled;
                    button::Style {
                        background: Some(
                            if active {
                                p.row_selected
                            } else if hovered {
                                p.hover_bg
                            } else {
                                p.surface_base
                            }
                            .into(),
                        ),
                        text_color: p.text_primary,
                        border: iced::Border {
                            color: if focused { p.focus } else { Color::TRANSPARENT },
                            width: if focused { 2.0 } else { 0.0 },
                            radius: 0.0.into(),
                        },
                        ..Default::default()
                    }
                });
            let segment: Element<'_, Message> = match id {
                Some(id) => container(segment)
                    .id(iced::widget::Id::from(format!("welcome-control-{id}")))
                    .into(),
                None => segment.into(),
            };
            bar = bar.push(segment);
            if index + 1 < count {
                bar = bar.push(kit::line(p.input_border, true));
            }
        }
        container(bar.height(24))
            .padding(1)
            .clip(true)
            .style(move |_| kit::boxed(Some(p.surface_base), p.input_border, 1.0, 4.0))
            .into()
    }

    /// Switch (36×20) with an optional caption; `None` is unavailable.
    fn toggle<'a>(
        &self,
        id: Option<usize>,
        on: bool,
        message: Option<Message>,
        caption: &'a str,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let focused = id.is_some() && self.focus == id;
        let enabled = message.is_some() || self.demo;
        // Unavailable: the knob takes the unavailable ink, so the switch never
        // reads as an available "off" (white knob on the off track).
        let knob_fill = if enabled {
            p.surface_base
        } else {
            kit::unavailable_text(p)
        };
        let knob = container(Space::new())
            .width(16)
            .height(16)
            .style(move |_| kit::boxed(Some(knob_fill), Color::TRANSPARENT, 0.0, 8.0));
        let track = container(if on {
            row![Space::new().width(Length::Fill), knob]
        } else {
            row![knob, Space::new().width(Length::Fill)]
        })
        .width(36)
        .height(20)
        .padding(2)
        .style(move |_| {
            kit::boxed(
                Some(if !enabled {
                    p.surface_recessed
                } else if on {
                    p.action_bg
                } else {
                    p.track_off
                }),
                if focused { p.focus } else { Color::TRANSPARENT },
                if focused { 2.0 } else { 0.0 },
                10.0,
            )
        });
        let control = button(track)
            .padding(0)
            .on_press_maybe(message)
            .style(|_, _| button::Style::default());
        let control: Element<'_, Message> = match id {
            Some(id) => container(control)
                .id(iced::widget::Id::from(format!("welcome-control-{id}")))
                .into(),
            None => control.into(),
        };
        row![control, text(caption).size(12).color(p.text_muted)]
            .spacing(8)
            .align_y(Alignment::Center)
            .into()
    }

    /// Read-only value box in the canvas combobox shape.
    fn fixed_box<'a>(
        &self,
        icon: &str,
        value: &'a str,
        width: f32,
        mono: bool,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let demo = self.demo;
        let caption = text(value).size(12).color(p.text_primary);
        let caption = if mono {
            caption.font(CODE_FONT)
        } else {
            caption
        };
        let mut line = row![
            kit::icon(icon, 14.0, p.text_secondary),
            caption.width(Length::Fill)
        ]
        .spacing(6)
        .align_y(Alignment::Center);
        if self.demo {
            line = line.push(kit::icon("i-chev-d", 12.0, p.text_muted));
        }
        // Canvas: 9 before the 14-unit mark, 6 to the value.
        container(line)
            .padding(iced::Padding {
                top: 0.0,
                right: 7.0,
                bottom: 0.0,
                left: 9.0,
            })
            .center_y(24)
            .width(width)
            .style(move |_| {
                if demo {
                    kit::boxed(Some(p.surface_base), p.input_border, 1.0, 3.0)
                } else {
                    // Not configurable: recessed and borderless, like every
                    // unavailable control, so it never reads as editable.
                    kit::boxed(Some(p.surface_recessed), Color::TRANSPARENT, 0.0, 3.0)
                }
            })
            .into()
    }

    /// A value fixed in this version: the recessed, borderless box of the
    /// other fixed values, then its reason.
    fn fixed_value<'a>(&self, value: &'a str, reason: &'a str) -> Element<'a, Message> {
        let p = self.appearance.palette();
        row![
            container(text(value).size(12).color(p.text_primary))
                .padding(iced::Padding {
                    top: 0.0,
                    right: 9.0,
                    bottom: 0.0,
                    left: 9.0,
                })
                .center_y(24)
                .style(move |_| kit::boxed(Some(p.surface_recessed), Color::TRANSPARENT, 0.0, 3.0)),
            self.note(reason)
        ]
        .spacing(8)
        .align_y(Alignment::Center)
        .into()
    }

    fn note<'a>(&self, value: &'a str) -> Element<'a, Message> {
        text(value)
            .size(12)
            .color(self.appearance.palette().text_muted)
            .into()
    }

    /// Canvas zoom slider (220-unit track, 40% filled) with its value; it
    /// is drawn only in the demonstration, where it has no action.
    fn slider<'a>(&self, value: &'a str) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let bar = move |width: f32, color: Color| {
            container(Space::new())
                .width(width)
                .height(4)
                .style(move |_| kit::boxed(Some(color), Color::TRANSPARENT, 0.0, 2.0))
        };
        let knob = container(Space::new())
            .width(16)
            .height(16)
            .style(move |_| kit::boxed(Some(p.surface_base), p.action_bg, 2.0, 8.0));
        row![
            row![bar(80.0, p.action_bg), knob, bar(124.0, p.pane_border)]
                .align_y(Alignment::Center),
            kit::mono(value, 12.0, p.text_primary)
        ]
        .spacing(8)
        .align_y(Alignment::Center)
        .into()
    }

    /// Canvas numeric field (value, ▲▼ spinner and unit), read-only here:
    /// the demonstration shows the canvas values; nothing is stored.
    fn stepper<'a>(&self, value: &'a str, unit: &'a str) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let field = container(
            row![
                container(
                    text(value)
                        .size(12.5)
                        .line_height(lh(16.0))
                        .font(CODE_FONT)
                        .color(p.text_primary)
                        .wrapping(text::Wrapping::None),
                )
                .padding([0, 6])
                .width(68)
                .center_y(24),
                kit::line(p.pane_border, true),
                // Canvas spinner: small 8-unit-font triangles in a 13-unit
                // column, so the whole field is 85 x 26 (measured).
                container(
                    column![
                        text("▲").size(6).line_height(lh(8.0)).color(p.text_muted),
                        text("▼").size(6).line_height(lh(8.0)).color(p.text_muted)
                    ]
                    .align_x(Alignment::Center),
                )
                .center_x(14)
                .center_y(24),
            ]
            .height(24),
        )
        .padding(1)
        .style(move |_| kit::boxed(Some(p.surface_base), p.border_interactive, 1.0, 3.0));
        let mut line = row![field].spacing(8).align_y(Alignment::Center);
        if !unit.is_empty() {
            line = line.push(text(unit).size(12).color(p.text_muted));
        }
        line.into()
    }

    /// Canvas combobox showing a value with its mark (read-only).
    fn select_box<'a>(&self, mark: &str, value: &'a str, width: f32) -> Element<'a, Message> {
        let p = self.appearance.palette();
        container(
            row![
                kit::art(mark, 14.0),
                text(value)
                    .size(12)
                    .color(p.text_primary)
                    .width(Length::Fill)
                    .wrapping(text::Wrapping::None),
                kit::icon("i-chev-d", 12.0, p.text_muted),
            ]
            .spacing(6)
            .align_y(Alignment::Center),
        )
        .padding(iced::Padding {
            top: 0.0,
            right: 7.0,
            bottom: 0.0,
            left: 9.0,
        })
        .center_y(24)
        .width(width)
        .style(move |_| kit::boxed(Some(p.surface_base), p.input_border, 1.0, 3.0))
        .into()
    }

    /// Canvas checkbox with its label (read-only).
    fn check_label<'a>(&self, checked: bool, label: &'a str) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let mark: Element<'a, Message> = if checked {
            kit::icon("i-check", 12.0, p.action_text).into()
        } else {
            Space::new().into()
        };
        row![
            // Chromium draws the 13-unit native box one unit larger.
            container(mark).center_x(14).center_y(14).style(move |_| {
                kit::boxed(
                    checked.then_some(p.action_bg).or(Some(p.surface_base)),
                    if checked {
                        p.action_bg
                    } else {
                        p.border_interactive
                    },
                    1.0,
                    3.0,
                )
            }),
            text(label).size(12.5).color(p.text_primary)
        ]
        .spacing(6)
        .align_y(Alignment::Center)
        .into()
    }

    /// Inline code value on a recessed chip.
    fn code<'a>(&self, value: &'a str, chip: bool) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let value = kit::mono(value, 12.0, p.text_primary);
        if chip {
            container(value)
                .padding([2, 6])
                .style(move |_| kit::boxed(Some(p.explorer_bg), Color::TRANSPARENT, 0.0, 3.0))
                .into()
        } else {
            value.into()
        }
    }

    /// Unavailable page action; the demonstration draws it as the canvas
    /// does (enabled look) while it still has no action.
    fn page_action<'a>(
        &self,
        kind: Kind,
        icon: Option<&str>,
        label: &'a str,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        if self.demo {
            kit::shown_action(p, kind, icon, label, 26.0).into()
        } else {
            kit::action(p, kind, false, icon, label, None, 26.0).into()
        }
    }

    /// Text link of a demonstration row (it shows the canvas; it has no action).
    fn row_link<'a>(&self, label: &'a str, danger: bool) -> Element<'a, Message> {
        let p = self.appearance.palette();
        text(label)
            .size(12.5)
            .color(if danger { p.error_fg } else { p.link })
            .into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn general_page(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let themes = row(Appearance::ALL
            .iter()
            .enumerate()
            .map(|(index, appearance)| self.theme_card(index, *appearance)))
        .spacing(12)
        .wrap();
        let density = self.segmented(vec![
            (
                Some(224),
                "Compacta",
                self.density == Density::Compact,
                Some(Message::Density(Density::Compact)),
            ),
            (
                Some(223),
                "Confortável",
                self.density == Density::Comfortable,
                Some(Message::Density(Density::Comfortable)),
            ),
        ]);
        let accent: iced::widget::Container<'_, Message> = container(Space::new())
            .width(20)
            .height(20)
            .style(move |_: &iced::Theme| kit::boxed(Some(p.action_bg), p.surface_base, 0.0, 4.0));
        // Selected swatch: a 2-unit page-colored gap inside a 2-unit ring
        // (canvas box-shadow 0 0 0 2px page, 0 0 0 4px accent).
        let accent = container(accent)
            .padding(4)
            .style(move |_| kit::boxed(Some(p.surface_base), p.action_bg, 2.0, 8.0));
        // Real sessions show only the behavior that exists (adaptation 4).
        let start = if self.demo {
            self.segmented(vec![
                (None, "Tela inicial", true, None),
                (None, "Último projeto", false, None),
                (None, "Janela vazia", false, None),
            ])
        } else {
            self.segmented(vec![(None, "Tela inicial", true, None)])
        };
        column![
            self.cfg_section(
                "Aparência",
                None,
                vec![
                    // Canvas padding 10 8 14 8, less the ring's reserve.
                    container(themes)
                        .padding(iced::Padding {
                            top: 8.0,
                            right: 6.0,
                            bottom: 14.0,
                            left: 6.0,
                        })
                        .into(),
                    self.setting(
                        "Densidade",
                        Some("Altura das linhas em listas, árvores e grades"),
                        self.origin_differs(|o| o.density != self.density),
                        density,
                    ),
                    self.setting(
                        "Cor de destaque",
                        Some("Usada em seleção e foco"),
                        false,
                        row![accent, self.note("Azul Ox · única nesta versão")]
                            .spacing(10)
                            .align_y(Alignment::Center)
                            .into(),
                    ),
                    self.setting(
                        "Animações",
                        Some("Transição do painel lateral"),
                        self.origin_differs(|o| o.reduced_motion != self.reduced_motion),
                        self.toggle(
                            Some(MOTION),
                            !self.reduced_motion,
                            Some(Message::ToggleReducedMotion),
                            if self.reduced_motion {
                                "Movimento reduzido: o painel muda sem animação"
                            } else {
                                "Desligue para reduzir o movimento"
                            },
                        ),
                    ),
                ],
            ),
            self.cfg_section(
                "Fontes",
                None,
                vec![
                    self.setting(
                        "Interface",
                        None,
                        false,
                        if self.demo {
                            row![
                                self.fixed_box("i-type", "IBM Plex Sans", 200.0, false),
                                self.stepper("13", "px")
                            ]
                        } else {
                            row![
                                self.fixed_box("i-type", "IBM Plex Sans", 200.0, false),
                                self.note("13 px · embutida, não configurável")
                            ]
                        }
                        .spacing(8)
                        .align_y(Alignment::Center)
                        .into(),
                    ),
                    self.setting(
                        "Editor e terminal",
                        None,
                        false,
                        if self.demo {
                            row![
                                self.fixed_box("i-code", "IBM Plex Mono", 200.0, false),
                                self.stepper("13", "px"),
                                self.check_label(false, "Ligaduras")
                            ]
                        } else {
                            row![
                                self.fixed_box("i-code", "IBM Plex Mono", 200.0, true),
                                self.note("13 px · embutida, não configurável")
                            ]
                        }
                        .spacing(8)
                        .align_y(Alignment::Center)
                        .into(),
                    ),
                    self.setting(
                        "Zoom da interface",
                        self.demo.then_some("Ctrl + / Ctrl −"),
                        false,
                        if self.demo {
                            self.slider("100%")
                        } else {
                            self.fixed_value("100%", "não configurável nesta versão")
                        },
                    ),
                ],
            ),
            self.cfg_section(
                "Inicialização",
                None,
                vec![
                    self.setting(
                        "Ao abrir o Ox",
                        (!self.demo).then_some("Nesta versão o Ox sempre abre a tela inicial"),
                        false,
                        start,
                    ),
                    if self.demo {
                        self.setting(
                            "Projetos recentes",
                            Some("Quantidade exibida na tela inicial"),
                            false,
                            self.stepper("12", ""),
                        )
                    } else {
                        self.setting(
                            "Projetos recentes",
                            Some("Quantidade guardada na tela inicial"),
                            false,
                            self.fixed_value("20", "limite fixo do histórico"),
                        )
                    },
                    self.setting(
                        "Retomar sessão de agente",
                        Some("Oferece continuar a última tarefa interrompida"),
                        false,
                        if self.demo {
                            self.toggle(None, true, None, "")
                        } else {
                            self.toggle(None, false, None, "Sem agentes nesta versão")
                        },
                    ),
                ],
            ),
            self.cfg_section(
                "Privacidade da interface",
                None,
                vec![
                    self.setting(
                        "Telemetria",
                        Some("O Ox é local-first: nada é enviado sem pedido"),
                        false,
                        row![kit::tone_chip(
                            p,
                            Tone::Success,
                            "Desligada · não configurável",
                            Some("i-lock")
                        )]
                        .into(),
                    ),
                    self.setting(
                        "Mostrar custos estimados",
                        Some("Na barra de status e em observabilidade"),
                        false,
                        if self.demo {
                            self.toggle(None, true, None, "")
                        } else {
                            self.toggle(None, false, None, "Sem provedores, não há custos")
                        },
                    ),
                ],
            ),
        ]
        .into()
    }

    /// Canvas table: bordered, header strip and 12.5-unit rows.
    fn table<'a>(
        &self,
        headers: &[(&'a str, Length)],
        rows: Vec<Vec<Element<'a, Message>>>,
        empty: Option<(&'a str, &'a str)>,
    ) -> Element<'a, Message> {
        self.table_rows(headers, rows, empty, 30.0)
    }

    /// [`Self::table`] with the canvas row height of the page (28–34).
    fn table_rows<'a>(
        &self,
        headers: &[(&'a str, Length)],
        rows: Vec<Vec<Element<'a, Message>>>,
        empty: Option<(&'a str, &'a str)>,
        row_height: f32,
    ) -> Element<'a, Message> {
        self.table_selected(headers, rows, empty, row_height, None)
    }

    /// Canvas grid table: 26-unit header strip whose cells are split by
    /// rules, the first carrying the sort chevron; every cell pads 8 inside
    /// its column; the selected row is filled and marked on the left.
    fn table_selected<'a>(
        &self,
        headers: &[(&'a str, Length)],
        rows: Vec<Vec<Element<'a, Message>>>,
        empty: Option<(&'a str, &'a str)>,
        row_height: f32,
        selected: Option<usize>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let widths: Vec<Length> = headers.iter().map(|(_, width)| *width).collect();
        let last = headers.len().saturating_sub(1);
        let heading = row(headers.iter().enumerate().map(|(index, (label, width))| {
            let mut caption = row![
                text(*label)
                    .size(11.5)
                    .line_height(lh(15.0))
                    .font(HEADING_FONT)
                    .color(p.text_secondary)
                    .wrapping(text::Wrapping::None)
            ]
            .spacing(4)
            .align_y(Alignment::Center);
            if index == 0 {
                caption = caption.push(kit::icon("i-chev-d", 10.0, p.text_muted));
            }
            let caption = container(caption)
                .padding([0, 8])
                .width(Length::Fill)
                .center_y(26)
                .clip(true);
            // Numeric columns (Paralelo) are right-aligned like their cells.
            let caption = if *label == "Paralelo" {
                caption.align_right(Length::Fill)
            } else {
                caption
            };
            // Canvas head cells: a 15-unit centered divider between
            // columns, none after the last one (the table border closes it).
            let mut cell = row![caption].width(*width).height(26);
            if index < last {
                cell = cell.push(
                    container(container(kit::line(p.panel_divider, true)).height(15)).center_y(26),
                );
            }
            cell.into()
        }));
        let mut body = column![
            container(heading)
                .width(Length::Fill)
                .style(move |_| container::Style {
                    // Canvas S13 table heads: the toolbar fill.
                    background: Some(p.toolbar_bg.into()),
                    ..Default::default()
                }),
            kit::line(p.pane_border, false),
        ];
        if let (true, Some((title, detail))) = (rows.is_empty(), empty) {
            body = body.push(self.pane_empty("i-info", title, detail));
        }
        for (index, cells) in rows.into_iter().enumerate() {
            let chosen = selected == Some(index);
            let line = row(cells.into_iter().zip(widths.iter()).map(|(cell, width)| {
                container(cell)
                    .padding([0, 8])
                    .width(*width)
                    .center_y(row_height)
                    .clip(true)
                    .into()
            }))
            .align_y(Alignment::Center);
            let line: Element<'a, Message> = if chosen {
                iced::widget::stack![
                    container(line).width(Length::Fill),
                    container(Space::new())
                        .width(2)
                        .height(row_height)
                        .style(move |_| kit::boxed(
                            Some(p.selection_indicator),
                            Color::TRANSPARENT,
                            0.0,
                            0.0
                        )),
                ]
                .into()
            } else {
                line.into()
            };
            body = body.push(column![
                container(line)
                    .width(Length::Fill)
                    .style(move |_| container::Style {
                        background: chosen.then_some(p.row_selected.into()),
                        ..Default::default()
                    }),
                kit::line(p.canvas_bg, false)
            ]);
        }
        container(body)
            .padding(1)
            .width(Length::Fill)
            .style(move |_| kit::boxed(Some(p.surface_base), p.pane_border, 1.0, 0.0))
            .into()
    }

    fn cell<'a>(&self, value: impl text::IntoFragment<'a>) -> Element<'a, Message> {
        text(value)
            .size(12.5)
            .line_height(lh(16.0))
            .color(self.appearance.palette().text_primary)
            .wrapping(text::Wrapping::None)
            .into()
    }

    fn info_strip<'a>(
        &self,
        warning: bool,
        strong: &'a str,
        detail: &'a str,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        // Canvas: the warning strip pads 10×12 at 12.5 units; the note strip
        // pads 8×10 at 12 units on the aside fill with an action-blue lock.
        let (bg, fg, icon, size) = if warning {
            (p.warning_bg, p.warning_fg, "i-warn", 12.5)
        } else {
            (p.aside_bg, p.action_bg, "i-lock", 12.0)
        };
        // Inline flow as in the canvas: the bold lead and the detail share
        // lines and wrap together.
        let mut spans: Vec<iced::widget::text::Span<'a, (), iced::Font>> = Vec::new();
        if !strong.is_empty() {
            spans.push(iced::widget::span(strong).font(HEADING_FONT).color(fg));
            spans.push(iced::widget::span(" "));
        }
        spans.push(iced::widget::span(detail).color(p.text_secondary));
        let line = row![
            // Canvas: a 16-unit warning glyph, 14 for the lock note.
            kit::icon(icon, if warning { 16.0 } else { 14.0 }, fg),
            // Note strip: 8 + 16 + 8 inside the one-unit border (34).
            iced::widget::rich_text(spans)
                .size(size)
                .line_height(lh(if warning { 16.0 } else { 18.0 }))
                .width(Length::Fill)
        ]
        .spacing(if warning { 10 } else { 8 })
        .align_y(Alignment::Center);
        container(line)
            // Warning: 10 x 12 inside the one-unit border, 38 in all.
            .padding(if warning { [11, 13] } else { [8, 10] })
            .width(Length::Fill)
            .style(move |_| {
                kit::boxed(
                    Some(bg),
                    if warning {
                        p.warning_strip_border
                    } else {
                        p.panel_divider
                    },
                    1.0,
                    4.0,
                )
            })
            .into()
    }

    /// Canvas keycaps: one cap per key (20 high, heavier bottom edge);
    /// alternatives such as "Tab / Shift+Tab" are separated by a slash.
    fn keycaps<'a>(&self, keys: &'a str) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let cap = move |key: &'a str| -> Element<'a, Message> {
            let key = key.trim();
            let mut label = text(key)
                .size(11)
                .line_height(lh(14.0))
                .font(CODE_FONT)
                .color(p.text_primary);
            // Canvas kbd: min-width 14 with centered text.
            if key.chars().count() <= 2 {
                label = label.width(14).align_x(Alignment::Center);
            }
            let cap = container(label)
                // Canvas kbd: 1 x 6 of padding inside a one-unit border
                // (the text two units below the cap's top edge).
                .padding([2, 7])
                .height(18)
                .style(move |_| kit::boxed(Some(p.surface_base), p.border_decorative, 1.0, 3.0));
            // The canvas cap has a two-unit bottom edge: an outer fill of the
            // border color one unit taller than the cap.
            container(cap)
                .padding(iced::Padding {
                    bottom: 1.0,
                    ..iced::Padding::ZERO
                })
                .style(move |_| kit::boxed(Some(p.border_decorative), Color::TRANSPARENT, 0.0, 3.0))
                .into()
        };
        if !keys.contains('+') && !keys.contains(" / ") && keys.contains(' ') {
            // A gesture, not a key chord.
            return text(keys).size(12.5).color(p.text_secondary).into();
        }
        let mut line = row![].spacing(3).align_y(Alignment::Center);
        for (index, alternative) in keys.split(" / ").enumerate() {
            if index > 0 {
                line = line.push(text("/").size(12).color(p.text_muted));
            }
            for key in alternative.split('+') {
                line = line.push(cap(key));
            }
        }
        // The 19-unit cap one unit below the band's top, on whole units.
        container(line)
            .height(20)
            .padding(iced::Padding {
                top: 1.0,
                ..iced::Padding::ZERO
            })
            .align_y(Alignment::Start)
            .into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn keyboard_page(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let query = self.shortcut_query.to_lowercase();
        let rows: Vec<Vec<Element<'_, Message>>> = super::SHORTCUTS
            .iter()
            .filter(|shortcut| {
                self.shortcut_category
                    .is_none_or(|c| shortcut.category == c)
            })
            .filter(|shortcut| {
                query.is_empty()
                    || shortcut.action.to_lowercase().contains(&query)
                    || shortcut.keys().to_lowercase().contains(&query)
                    || shortcut.category.to_lowercase().contains(&query)
            })
            .map(|shortcut| {
                let mut cells = vec![
                    text(shortcut.category)
                        .size(12.5)
                        .color(p.text_muted)
                        .into(),
                    self.cell(shortcut.action),
                    self.keycaps(shortcut.keys()),
                    text(shortcut.scope).size(12.5).color(p.text_muted).into(),
                ];
                if self.width >= 1280.0 {
                    // The canvas conflict column: empty, no conflicts exist.
                    cells.push(Space::new().into());
                }
                cells
            })
            .collect();
        let narrow = self.width < 1280.0;
        let search_focused = self.focus == Some(SHORTCUT_SEARCH);
        // Canvas field: 360 of content, padded 8 inside a one-unit border
        // (378 x 28).
        let search = text_input("Pesquisar comando ou atalho", &self.shortcut_query)
            .id("shortcut-search")
            .size(12.5)
            .line_height(lh(18.0))
            .padding(iced::Padding {
                top: 5.0,
                right: 8.0,
                bottom: 5.0,
                left: 30.0,
            })
            .on_input(Message::ShortcutQuery);
        let search = iced::widget::stack![
            container(self.tracked_input(search, SHORTCUT_SEARCH)).id(iced::widget::Id::from(
                format!("welcome-control-{SHORTCUT_SEARCH}")
            )),
            container(kit::icon(
                "i-search",
                13.0,
                if search_focused {
                    p.text_primary
                } else {
                    p.text_muted
                }
            ))
            .padding([7, 9])
        ];
        let record = super::hint::show(
            self.page_action(Kind::Secondary, Some("i-keyboard"), "Gravar atalho"),
            "Remapear atalhos ainda não existe nesta versão",
            p,
            super::hint::Position::Below,
            super::hint::Activation::Hover,
        );
        let category_focused = self.focus == Some(SHORTCUT_CATEGORY);
        let category = container(
            button(
                container(
                    row![
                        kit::icon("i-filter", 14.0, p.text_secondary),
                        text(self.shortcut_category.unwrap_or("Todas as categorias"))
                            .size(12)
                            .color(p.text_primary)
                            .width(Length::Fill)
                            .wrapping(text::Wrapping::None),
                        kit::icon("i-chev-d", 12.0, p.text_muted),
                    ]
                    .spacing(6)
                    .align_y(Alignment::Center),
                )
                .center_y(Length::Fill),
            )
            // Canvas: the category filter is a 24-unit combo, as in S01.
            .height(24)
            .width(160)
            .padding(iced::Padding {
                top: 0.0,
                right: 7.0,
                bottom: 0.0,
                left: 9.0,
            })
            .on_press(Message::ShortcutCategory)
            .style(move |_, status| kit::style(p, Kind::Combo, category_focused, status)),
        )
        .id(iced::widget::Id::from(format!(
            "welcome-control-{SHORTCUT_CATEGORY}"
        )));
        let tools = row![
            container(search).width(if self.width < 1280.0 { 240 } else { 378 }),
            record,
            category
        ]
        .spacing(6)
        // Canvas: the three controls share their top edge.
        .align_y(Alignment::Start);
        column![
            self.cfg_section(
                "Mapa de teclas",
                None,
                vec![
                    self.setting(
                        "Esquema",
                        Some(if self.demo {
                            "Base de atalhos; suas alterações ficam por cima"
                        } else {
                            "Base de atalhos reconhecida nesta versão"
                        }),
                        false,
                        row![
                            self.fixed_box("i-keyboard", "Ox (padrão)", 200.0, false),
                            self.note(if self.demo {
                                "Também: Visual Studio, JetBrains, Emacs"
                            } else {
                                "Outros esquemas ainda não estão disponíveis"
                            })
                        ]
                        .spacing(8)
                        .align_y(Alignment::Center)
                        .into(),
                    ),
                    self.setting(
                        "Acordes",
                        Some("Sequências como Ctrl+K, Ctrl+S"),
                        false,
                        if self.demo {
                            self.toggle(None, true, None, "")
                        } else {
                            self.toggle(None, false, None, "Não suportados nesta versão")
                        },
                    ),
                ],
            ),
            self.cfg_section(
                "Comandos",
                None,
                vec![
                    // Canvas margins collapse with the heading's 4: 8 above.
                    container(tools)
                        .padding(iced::Padding {
                            top: 4.0,
                            bottom: 8.0,
                            ..iced::Padding::ZERO
                        })
                        .into(),
                    self.table(
                        if narrow {
                            &[
                                ("Categoria", Length::Fixed(92.0)),
                                ("Comando", Length::Fill),
                                ("Atalho", Length::Fixed(184.0)),
                                ("Quando", Length::Fixed(128.0)),
                            ]
                        } else {
                            // Canvas grid 100 | fill | 190 | 100 | 190; Quando
                            // takes 30 of the empty conflict column to fit.
                            &[
                                ("Categoria", Length::Fixed(100.0)),
                                ("Comando", Length::Fill),
                                ("Atalho", Length::Fixed(190.0)),
                                ("Quando", Length::Fixed(130.0)),
                                ("", Length::Fixed(160.0)),
                            ]
                        },
                        rows,
                        Some((
                            "Nenhum atalho encontrado",
                            "Nenhum atalho corresponde à pesquisa ou à categoria.",
                        )),
                    ),
                    container(self.note(
                        "A tabela lista os atalhos reconhecidos nesta versão; não há conflitos entre eles.",
                    ))
                    .padding([8, 0])
                    .into(),
                ],
            ),
        ]
        .into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn models_page(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let providers: Vec<Vec<Element<'_, Message>>> = if self.demo {
            [
                (
                    "Anthropic · Claude",
                    "Chave de API",
                    Tone::Success,
                    "Conectado",
                    "4 modelos",
                ),
                (
                    "Servidor local compatível",
                    "http://127.0.0.1:11434",
                    Tone::Success,
                    "Conectado",
                    "2 modelos",
                ),
                (
                    "Provedor via gateway da empresa",
                    "Não configurado",
                    Tone::Neutral,
                    "Desligado",
                    "—",
                ),
            ]
            .into_iter()
            .map(|(name, address, tone, state, models)| {
                vec![
                    row![
                        kit::art(
                            if name.starts_with("Servidor") {
                                "i-p-local"
                            } else {
                                "i-p-ai"
                            },
                            20.0
                        ),
                        text(name)
                            .size(12.5)
                            .font(HEADING_FONT)
                            .color(p.text_primary)
                    ]
                    .spacing(6)
                    .align_y(Alignment::Center)
                    .into(),
                    kit::mono(address, 12.0, p.text_secondary).into(),
                    kit::tone_chip(
                        p,
                        tone,
                        state,
                        Some(if tone == Tone::Success {
                            "i-check"
                        } else {
                            "i-clock"
                        }),
                    ),
                    self.cell(models),
                    self.row_link("Editar", false),
                ]
            })
            .collect()
        } else {
            Vec::new()
        };
        let mut sections = vec![self.cfg_section(
            "Provedores",
            None,
            vec![
                container(self.table_selected(
                    &[
                        ("Provedor", Length::Fill),
                        ("Endereço / autenticação", Length::Fixed(220.0)),
                        ("Estado", Length::Fixed(130.0)),
                        ("Modelos", Length::Fixed(90.0)),
                        ("", Length::Fixed(60.0)),
                    ],
                    providers,
                    Some((
                        "Nenhum provedor configurado",
                        "Nenhum provedor de modelos está integrado; nada é enviado a serviços externos.",
                    )),
                    34.0,
                    self.demo.then_some(0),
                ))
                .padding(iced::Padding {
                    top: 4.0,
                    bottom: 10.0,
                    ..iced::Padding::ZERO
                })
                .into(),
                row![
                    self.page_action(Kind::Secondary, Some("i-plus"), "Adicionar provedor"),
                    self.page_action(Kind::Secondary, Some("i-refresh"), "Testar conexões"),
                ]
                .spacing(6)
                .into(),
                container(self.info_strip(
                    false,
                    "",
                    if self.demo {
                        "Chaves ficam no chaveiro do sistema. O arquivo de configuração guarda apenas a referência."
                    } else {
                        "Chaves ficariam no chaveiro do sistema; esta versão não guarda credenciais."
                    },
                ))
                .padding(iced::Padding {
                    top: 10.0,
                    ..iced::Padding::ZERO
                })
                .into(),
            ],
        )];
        let role = |label: &'static str, description: Option<&'static str>, model: &'static str| {
            self.setting(
                label,
                description,
                false,
                if self.demo {
                    self.select_box(
                        if model.starts_with("local") {
                            "i-p-local"
                        } else {
                            "i-p-ai"
                        },
                        model,
                        230.0,
                    )
                } else {
                    self.note("Indisponível · sem provedor")
                },
            )
        };
        sections.push(self.cfg_section(
            "Modelo padrão por papel",
            None,
            vec![
                role("Planejamento", None, "claude-opus-5-5"),
                role("Implementação", None, "claude-opus-5-5"),
                role(
                    "Verificação",
                    Some("Modelo diferente do implementador reduz viés"),
                    "claude-sonnet-5-5",
                ),
                role(
                    "Compactação de saídas",
                    Some("Tarefas curtas e baratas"),
                    "claude-haiku-5-5",
                ),
                role(
                    "Sem rede",
                    Some("Usado quando o provedor remoto está indisponível"),
                    "local · qwen-coder-14b",
                ),
            ],
        ));
        let limits = if self.demo {
            vec![
                self.setting(
                    "Limite por tentativa",
                    None,
                    false,
                    self.stepper("200 000", "tokens"),
                ),
                self.setting(
                    "Limite mensal",
                    Some("Ao atingir, pede autorização"),
                    false,
                    self.stepper("5", "M tokens"),
                ),
                self.setting(
                    "Ao atingir o limite",
                    None,
                    false,
                    self.segmented(vec![
                        (None, "Pausar", false, None),
                        (None, "Perguntar", true, None),
                        (None, "Trocar para local", false, None),
                    ]),
                ),
            ]
        } else {
            vec![
                self.setting(
                    "Limite por tentativa",
                    None,
                    false,
                    self.note("Indisponível · sem provedor e sem período medido"),
                ),
                self.setting(
                    "Limite mensal",
                    Some("Ao atingir, pede autorização"),
                    false,
                    self.note("Indisponível · sem provedor e sem período medido"),
                ),
                self.setting(
                    "Ao atingir o limite",
                    None,
                    false,
                    self.note("Indisponível · não há limites a aplicar"),
                ),
            ]
        };
        // Canvas: limits (flex 360) beside the December consumption chart
        // (flex 320), 24 apart and top-aligned. Without a demonstration the
        // region stays, saying why there is no consumption to show.
        let chart: Element<'_, Message> = if self.demo {
            column![
                text("Consumo em dezembro (mil tokens)")
                    .size(12)
                    .line_height(lh(16.0))
                    .font(HEADING_FONT)
                    .color(p.text_secondary),
                Space::new().height(4),
                container(row(super::demo::CONSUMPTION_LABELS.iter().map(|label| {
                    text(*label)
                        .size(11)
                        .font(HEADING_FONT)
                        .color(p.text_faint)
                        .width(Length::Fill)
                        .align_x(Alignment::Center)
                        .into()
                })))
                // Canvas flex row: labels sit at the top of the 26-unit band.
                .height(26),
                kit::line(p.canvas_bg, false),
                kit::columns(
                    p,
                    &super::demo::CONSUMPTION
                        .iter()
                        .map(|(label, value)| ((*label).to_owned(), *value))
                        .collect::<Vec<_>>(),
                    1400.0,
                    140.0,
                    p.lang_markdown,
                ),
            ]
            .padding([4, 0])
            .width(Length::Fill)
            .into()
        } else {
            column![
                text("Consumo do mês (mil tokens)")
                    .size(12)
                    .line_height(lh(16.0))
                    .font(HEADING_FONT)
                    .color(p.text_secondary),
                Space::new().height(4),
                // Same frame as the demonstration: label band, rule and the
                // empty grid, with the reason inside it (as S01 Sessões).
                Space::new().height(26),
                kit::line(p.canvas_bg, false),
                iced::widget::stack![
                    kit::columns(p, &[], 1400.0, 140.0, p.lang_markdown),
                    // Centred between two grid rules, as in S01 Sessões,
                    // instead of on the middle rule.
                    container(
                        text("Indisponível · nenhum provedor conectado e nenhum período medido")
                            .size(12)
                            .line_height(lh(16.0))
                            .color(p.text_muted)
                    )
                    .center_x(Length::Fill)
                    .padding(iced::Padding {
                        top: 63.0,
                        right: 0.0,
                        bottom: 0.0,
                        left: 0.0,
                    })
                ],
            ]
            .padding([4, 0])
            .width(Length::Fill)
            .into()
        };
        {
            sections.push(self.cfg_section(
                "Limites e consumo",
                None,
                vec![
                    // Canvas flex: bases 360 and 320 that grow by equal
                    // shares (page content is the window less 322 units);
                    // below 704 units the chart wraps under the limits.
                    {
                        let content = self.width - 322.0;
                        if content >= 704.0 {
                            row![
                                column(limits).width(360.0 + (content - 704.0) / 2.0),
                                Space::new().width(24),
                                chart
                            ]
                            .align_y(Alignment::Start)
                            .into()
                        } else {
                            column(limits).push(chart).into()
                        }
                    },
                ],
            ));
        }
        column(sections).into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn agents_page(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let agents: Vec<Vec<Element<'_, Message>>> = if self.demo {
            [
                (
                    "Planejador",
                    "opus 5.5",
                    "Supervisionado",
                    "2",
                    p.domain_architecture_fg,
                ),
                (
                    "Implementador",
                    "opus 5.5",
                    "Supervisionado",
                    "1",
                    p.action_bg,
                ),
                (
                    "Verificador",
                    "sonnet 5.5",
                    "Automático",
                    "2",
                    p.series_teal,
                ),
                (
                    "Revisor",
                    "opus 5.5",
                    "Somente leitura",
                    "1",
                    p.series_orange,
                ),
                (
                    "Documentador",
                    "haiku 5.5",
                    "Supervisionado",
                    "1",
                    p.error_mid,
                ),
            ]
            .into_iter()
            .map(|(name, model, mode, parallel, tile)| {
                vec![
                    row![
                        container(kit::icon("i-spark", 13.0, p.surface_base))
                            .center_x(22)
                            .center_y(22)
                            .style(move |_| kit::boxed(Some(tile), Color::TRANSPARENT, 0.0, 5.0)),
                        text(name)
                            .size(12.5)
                            .font(HEADING_FONT)
                            .color(p.text_primary)
                    ]
                    .spacing(6)
                    .align_y(Alignment::Center)
                    .into(),
                    kit::mono(model, 12.0, p.text_primary).into(),
                    self.cell(mode),
                    container(kit::mono(parallel, 12.5, p.text_primary))
                        .align_right(Length::Fill)
                        .into(),
                    kit::switch(p, true),
                ]
            })
            .collect()
        } else {
            Vec::new()
        };
        let mut sections = vec![self.cfg_section(
            "Definições de agente",
            Some("Definição ≠ atividade: alterar aqui não afeta tentativas em andamento"),
            vec![
                container(self.table_selected(
                    &[
                        ("Agente", Length::Fill),
                        ("Modelo", Length::Fixed(110.0)),
                        ("Modo", Length::Fixed(140.0)),
                        ("Paralelo", Length::Fixed(70.0)),
                        ("Ativo", Length::Fixed(60.0)),
                    ],
                    agents,
                    Some((
                        "Nenhum agente configurado",
                        "Agentes dependem de um provedor de modelos integrado.",
                    )),
                    34.0,
                    self.demo.then_some(1),
                ))
                .padding(iced::Padding {
                    top: 4.0,
                    bottom: 10.0,
                    ..iced::Padding::ZERO
                })
                .into(),
                row![
                    self.page_action(Kind::Secondary, Some("i-plus"), "Novo agente"),
                    self.page_action(Kind::Secondary, None, "Duplicar"),
                    self.page_action(Kind::DangerOutline, Some("i-trash"), "Excluir"),
                ]
                .spacing(6)
                .into(),
            ],
        )];
        sections.push(if self.demo {
            self.agent_form()
        } else {
            self.agent_rows_unavailable()
        });
        column(sections).into()
    }

    /// Without a demonstration the agent form keeps the canvas rows, each
    /// unavailable with its reason (no agent is defined in this version).
    fn agent_rows_unavailable(&self) -> Element<'_, Message> {
        let none = "Indisponível · nenhum agente definido nesta versão";
        self.cfg_section(
            "Agente selecionado",
            None,
            vec![
                self.setting("Nome", None, false, self.note(none)),
                self.setting(
                    "Instruções do papel",
                    Some("Anexadas ao contexto de toda tentativa"),
                    false,
                    self.note(none),
                ),
                self.setting("Modo de operação", None, false, self.note(none)),
                self.setting(
                    "Skills disponíveis",
                    None,
                    false,
                    self.note("Indisponível · skills de agente ainda não existem"),
                ),
                self.setting(
                    "Prazo por tentativa",
                    Some("Ao expirar, o processo é cancelado e o estado preservado"),
                    false,
                    self.note(none),
                ),
                self.setting(
                    "Tentativas automáticas",
                    Some("Cada nova tentativa começa sem autorizações anteriores"),
                    false,
                    self.note(none),
                ),
                self.setting(
                    "Ferramentas de plugins",
                    None,
                    false,
                    self.note("Indisponível · Plugin Host não conectado"),
                ),
            ],
        )
    }

    /// Demonstration form of the selected agent, as the canvas draws it.
    fn agent_form(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let field = container(
            text("Implementador")
                .size(12.5)
                .color(p.text_primary)
                .wrapping(text::Wrapping::None),
        )
        // Canvas: 6 of padding inside a 1-unit border, so the text starts 7 in.
        .padding(iced::Padding::from([0, 6]).left(7))
        .center_y(26)
        .width(274)
        .style(move |_| kit::boxed(Some(p.surface_base), p.border_interactive, 1.0, 3.0));
        let instructions = container(
            text(
                "Implemente somente o escopo da tarefa. Não marque critérios como verificados. \
                 Registre suposições como inferidas e peça autorização antes de executar processos.",
            )
            .size(12)
            .line_height(lh(18.0))
            .font(CODE_FONT)
            .color(p.text_primary),
        )
        // Canvas textarea: 560 content + 8 padding each side + border,
        // four 18-unit rows plus 6 padding each side + border (the text
        // starts 9 in, past the border).
        .padding(iced::Padding::from([6, 8]).left(9))
        .height(86)
        .max_width(578)
        .width(Length::Fill)
        .style(move |_| kit::boxed(Some(p.surface_base), p.border_interactive, 1.0, 3.0));
        let checks = |items: &[(bool, &'static str)]| -> Element<'_, Message> {
            row(items
                .iter()
                .map(|(checked, label)| self.check_label(*checked, label)))
            .spacing(16)
            .wrap()
            .into()
        };
        self.cfg_section(
            "Implementador",
            None,
            vec![
                self.setting("Nome", None, false, field.into()),
                self.setting(
                    "Instruções do papel",
                    Some("Anexadas ao contexto de toda tentativa"),
                    false,
                    instructions.into(),
                ),
                self.setting(
                    "Modo de operação",
                    None,
                    false,
                    self.segmented(vec![
                        (None, "Somente leitura", false, None),
                        (None, "Supervisionado", true, None),
                        (None, "Automático", false, None),
                    ]),
                ),
                self.setting(
                    "Skills disponíveis",
                    None,
                    false,
                    checks(&[
                        (false, "commit-governance"),
                        (true, "verification-recipe"),
                        (false, "visual-review"),
                        (false, "spec-writing"),
                        (true, "rust-idioms"),
                    ]),
                ),
                self.setting(
                    "Prazo por tentativa",
                    Some("Ao expirar, o processo é cancelado e o estado preservado"),
                    false,
                    self.stepper("15", "min"),
                ),
                self.setting(
                    "Tentativas automáticas",
                    Some("Cada nova tentativa começa sem autorizações anteriores"),
                    false,
                    self.stepper("2", ""),
                ),
                self.setting(
                    "Ferramentas de plugins",
                    None,
                    false,
                    // Canvas: plain 8-unit gap here, 16 between skills.
                    row![
                        self.check_label(true, "Rust Analyzer Bridge"),
                        self.check_label(true, "Git Avançado"),
                        self.check_label(false, "Cobertura de Testes"),
                    ]
                    .spacing(8)
                    .into(),
                ),
            ],
        )
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn permissions_page(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let capabilities = [
            ("i-f-folder-src", "Ler workspace"),
            ("i-f-git", "Escrever arquivos"),
            ("i-f-shell", "Executar processos"),
            ("i-globe", "Acesso à rede"),
            ("i-branch", "Git: commit"),
            ("i-branch", "Git: push"),
            ("i-t-check", "Aceitar entrega"),
        ];
        let roles = [
            "Planejador",
            "Implementador",
            "Verificador",
            "Revisor",
            "Plugins",
        ];
        let demo_policy = |capability: usize, role: usize| -> (Tone, &'static str, &'static str) {
            match (capability, role) {
                (0, _) => (Tone::Success, "Permitir", "i-check"),
                (6, _) => (Tone::Neutral, "Somente você", "i-lock"),
                (5, _) | (3, 0..=3) | (1 | 4, 0 | 2 | 3) | (2, 0 | 3) => {
                    (Tone::Error, "Negar", "i-x")
                }
                _ => (Tone::Warning, "Perguntar", "i-help"),
            }
        };
        // Canvas matrix: 28-unit header, a 200-unit capability column padded
        // 10, then one equal column per role padded 6, rows of 34. Narrow
        // windows give the capability column 176 so role cells keep their text.
        let narrow = self.width < 1280.0;
        let capability_width: f32 = if narrow { 176.0 } else { 200.0 };
        let header_cell = |label: &'static str, first: bool| -> Element<'_, Message> {
            let caption = text(label)
                .size(11.5)
                .line_height(lh(15.0))
                .font(HEADING_FONT)
                .color(p.text_secondary)
                .wrapping(text::Wrapping::None);
            let cell = container(caption)
                .padding([0, if first { 10 } else { 8 }])
                .center_y(28)
                .clip(true);
            if first {
                cell.width(capability_width).into()
            } else {
                cell.width(Length::FillPortion(1)).into()
            }
        };
        let mut matrix = column![
            container(row(std::iter::once(header_cell("Capacidade", true))
                .chain(roles.iter().map(|role| header_cell(role, false)))))
            .width(Length::Fill)
            .style(move |_| container::Style {
                // Canvas S13 table heads: the toolbar fill.
                background: Some(p.toolbar_bg.into()),
                ..Default::default()
            }),
            kit::line(p.pane_border, false),
        ];
        for (index, (icon, label)) in capabilities.iter().enumerate() {
            let mark: Element<'_, Message> = if icon.starts_with("i-f-") || icon.starts_with("i-t-")
            {
                kit::art(icon, 16.0).into()
            } else {
                // Canvas: line capabilities carry the 15-unit capability mark.
                kit::icon(icon, 15.0, p.capability_mark).into()
            };
            let mut line = row![
                container(
                    row![mark, self.cell(*label)]
                        .spacing(8)
                        .align_y(Alignment::Center)
                )
                .padding([0, 10])
                .width(capability_width)
                .center_y(34)
                .clip(true)
            ];
            for role in 0..roles.len() {
                let value: Element<'_, Message> = if self.demo {
                    let (tone, state, icon) = demo_policy(index, role);
                    kit::tone_select(p, tone, state, icon)
                } else if index == 6 {
                    kit::tone_chip(
                        p,
                        Tone::Neutral,
                        "Somente você",
                        (!narrow).then_some("i-lock"),
                    )
                } else {
                    text("Não aplicada")
                        .size(12)
                        .color(p.text_muted)
                        .wrapping(text::Wrapping::None)
                        .into()
                };
                line = line.push(
                    container(value)
                        .padding([0, 6])
                        .width(Length::FillPortion(1))
                        .center_y(34)
                        .clip(true),
                );
            }
            matrix = matrix.push(line).push(kit::line(p.canvas_bg, false));
        }
        let matrix = container(matrix)
            .padding(1)
            .width(Length::Fill)
            .style(move |_| kit::boxed(Some(p.surface_base), p.pane_border, 1.0, 0.0));
        let saved: Vec<Vec<Element<'_, Message>>> = if self.demo {
            [
                (
                    "cargo test -p *",
                    "Executar processos",
                    "Verificador",
                    "Na tarefa",
                    "T-128",
                ),
                (
                    "scripts/automate.sh run --profile quick",
                    "Executar processos",
                    "Verificador",
                    "Permanente",
                    "—",
                ),
                (
                    "application/crates/**",
                    "Escrever arquivos",
                    "Implementador",
                    "Na tarefa",
                    "T-128",
                ),
            ]
            .into_iter()
            .map(|(pattern, capability, agent, validity, task)| {
                vec![
                    kit::mono(pattern, 12.0, p.text_primary).into(),
                    self.cell(capability),
                    self.cell(agent),
                    self.cell(validity),
                    kit::mono(task, 12.5, p.text_primary).into(),
                    self.row_link("Revogar", true),
                ]
            })
            .collect()
        } else {
            Vec::new()
        };
        let requests = if self.demo {
            vec![
                self.setting(
                    "Expirar pedidos sem resposta",
                    None,
                    false,
                    self.stepper("10", "min"),
                ),
                self.setting(
                    "Notificar pedidos",
                    None,
                    false,
                    self.segmented(vec![
                        (None, "Na barra", false, None),
                        (None, "Notificação do sistema", false, None),
                        (None, "Ambos", true, None),
                    ]),
                ),
                self.setting(
                    "Mostrar comando completo antes de autorizar",
                    None,
                    false,
                    self.toggle(None, true, None, ""),
                ),
            ]
        } else {
            vec![
                self.setting(
                    "Expirar pedidos sem resposta",
                    None,
                    false,
                    self.note("Indisponível · pedidos de permissão ainda não existem"),
                ),
                self.setting(
                    "Notificar pedidos",
                    None,
                    false,
                    self.note("Indisponível · pedidos de permissão ainda não existem"),
                ),
                self.setting(
                    "Mostrar comando completo antes de autorizar",
                    None,
                    false,
                    self.note("Indisponível · nenhum comando pede autorização nesta versão"),
                ),
            ]
        };
        column![
            container(self.info_strip(
                true,
                "Sem sandbox de sistema nesta versão.",
                if self.demo {
                    "Processos autorizados rodam com as permissões do seu usuário. Push e aceitação de entrega ficam sempre com você."
                } else {
                    "Tarefas controladas rodam como processos locais do usuário. Políticas de permissão ainda não são aplicadas."
                }
            ))
            .padding(iced::Padding {
                bottom: 16.0,
                ..iced::Padding::ZERO
            }),
            self.cfg_section(
                "Matriz de permissões",
                (!self.demo).then_some("Papéis fixos do fluxo; independem de agentes configurados"),
                vec![
                    container(matrix)
                        .padding(iced::Padding {
                            top: 4.0,
                            ..iced::Padding::ZERO
                        })
                        .into()
                ]
            ),
            self.cfg_section(
                "Regras salvas",
                None,
                vec![
                    container(self.table_rows(
                        &[
                            ("Padrão", Length::Fill),
                            ("Capacidade", Length::Fixed(140.0)),
                            ("Agente", Length::Fixed(110.0)),
                            ("Validade", Length::Fixed(100.0)),
                            ("Tarefa", Length::Fixed(70.0)),
                            ("", Length::Fixed(70.0)),
                        ],
                        saved,
                        Some((
                            "Nenhuma regra salva",
                            "Autorizações ainda não são registradas nesta versão.",
                        )),
                        28.0,
                    ))
                    .padding(iced::Padding {
                        top: 4.0,
                        ..iced::Padding::ZERO
                    })
                    .into()
                ],
            ),
            self.cfg_section("Pedidos", None, requests),
        ]
        .into()
    }

    /// Demonstration medians per profile: canvas bars (70 | fill | 44) on a
    /// 520-unit block, below the profile cards.
    fn medians(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let line = |label: &'static str, share: u16, color: Color, value: &'static str| {
            row![
                text(label)
                    .size(12)
                    .line_height(lh(16.0))
                    .color(p.text_secondary)
                    .width(70),
                kit::stacked(p, &[(share, color)]),
                text(value)
                    .size(12)
                    .line_height(lh(16.0))
                    .color(p.text_muted)
                    .width(44)
                    .align_x(Alignment::End),
            ]
            .spacing(10)
            .align_y(Alignment::Center)
        };
        container(
            column![
                line("Rápido", 80, p.series_teal, "1,8 min"),
                line("Padrão", 260, p.action_bg, "6,2 min"),
                line("Completo", 1000, p.lang_markdown, "24 min"),
            ]
            .spacing(6),
        )
        // Canvas: 12 below the cards' row, which ends one unit above the
        // taller default card (that unit is already in the row above).
        .padding(iced::Padding {
            top: 11.0,
            bottom: 0.0,
            ..iced::Padding::ZERO
        })
        .max_width(520)
        .into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn execution_page(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let profile = move |art: &'static str,
                            name: &'static str,
                            command: &'static str,
                            detail: &'static str,
                            median: &'static str,
                            default: bool|
              -> Element<'_, Message> {
            let mut title = row![
                kit::art(art, 26.0),
                text(name)
                    .size(13.5)
                    .font(HEADING_FONT)
                    .color(p.text_primary)
            ]
            .spacing(8)
            .align_y(Alignment::Center);
            if default {
                title = title.push(kit::tone_chip(p, Tone::Info, "Padrão do projeto", None));
            }
            // Canvas card: code 8 below the title and 4 above the detail,
            // the median 6 below; 12-unit text.
            container(column![
                title,
                Space::new().height(8),
                kit::mono(command, 11.5, p.text_secondary).line_height(lh(15.0)),
                Space::new().height(4),
                text(detail)
                    .size(12)
                    .line_height(lh(16.0))
                    .color(p.text_muted),
                Space::new().height(6),
                row![
                    kit::icon("i-clock", 12.0, p.text_muted),
                    text(median)
                        .size(12)
                        .line_height(lh(16.0))
                        .color(p.text_primary)
                ]
                .spacing(5)
                .align_y(Alignment::Center)
            ])
            // 12 inside the canvas border: one unit, or two on the default
            // card, which is therefore two units taller (centred in the row).
            .padding(if default { 14 } else { 13 })
            .width(Length::Fill)
            .style(move |_| {
                kit::boxed(
                    Some(p.surface_base),
                    if default { p.action_bg } else { p.pane_border },
                    if default { 2.0 } else { 1.0 },
                    4.0,
                )
            })
            .into()
        };
        let mut sections = Vec::new();
        if self.demo {
            sections.push(self.cfg_section(
                "Perfis de verificação",
                None,
                vec![
                        // Three equal cards on whole units (crisp borders),
                        // as the canvas raster snaps them.
                        container(responsive(move |size| {
                            let pitch = (size.width - 20.0) / 3.0;
                            // Left edges snap down, right edges up (canvas raster).
                            let start = |k: f32| (k * (pitch + 10.0)).floor();
                            let end = |k: f32| k.mul_add(pitch + 10.0, pitch).ceil();
                            let cards = [
                                profile(
                                    "i-t-play",
                                    "Rápido",
                                    "./scripts/automate.sh run --profile quick",
                                    "fmt, clippy, testes unitários",
                                    "mediana 1 min 50 s",
                                    false,
                                ),
                                profile(
                                    "i-t-check",
                                    "Padrão",
                                    "./scripts/automate.sh run --profile standard",
                                    "Rápido + integração + lint de docs",
                                    "mediana 6 min 10 s",
                                    true,
                                ),
                                profile(
                                    "i-t-shield",
                                    "Completo",
                                    "./scripts/automate.sh run --profile full",
                                    "Padrão + capturas visuais + auditoria",
                                    "mediana 24 min · exige autorização",
                                    false,
                                ),
                            ];
                            row(cards.into_iter().zip([0.0_f32, 1.0, 2.0]).map(|(card, k)| {
                                let gap = if k > 0.0 {
                                    start(k) - end(k - 1.0)
                                } else {
                                    0.0
                                };
                                row![
                                    Space::new().width(gap),
                                    container(card).width(end(k) - start(k))
                                ]
                                .align_y(Alignment::Center)
                                .into()
                            }))
                            .align_y(Alignment::Center)
                            .into()
                        }))
                        // The default card's height: 14 + 26 + 8 + 15 + 4 + 16
                        // + 6 + 16 + 14 (responsive needs a bounded height).
                        .height(119.0 + 3.0)
                        // The canvas's 4 above the cards, less the unit the
                        // taller default card rises above them.
                        .padding(iced::Padding {
                            top: 3.0,
                            ..iced::Padding::ZERO
                        })
                        .into(),
                        self.medians(),
                    ],
            ));
        } else {
            sections.push(self.cfg_section(
                "Perfis de verificação",
                None,
                // Canvas structure without data: the three profile slots
                // (dashed, as unavailable cards) and the medians line, each
                // stating why it is empty.
                vec![
                    row((0..3).map(|_| {
                        container(kit::dashed(
                            p.surface_base,
                            p.dash_border,
                            container(
                                text("Perfil não configurado")
                                    .size(12)
                                    .color(kit::unavailable_text(p)),
                            )
                            .center_x(Length::Fill)
                            .center_y(Length::Fill)
                            .into(),
                        ))
                        .height(118)
                        .width(Length::Fill)
                        .into()
                    }))
                    .spacing(10)
                    .padding(iced::Padding {
                        top: 4.0,
                        ..iced::Padding::ZERO
                    })
                    .into(),
                    container(column![
                        self.note("Indisponível · perfis de verificação por projeto ainda não existem nesta versão"),
                        self.note("Medianas indisponíveis · nenhuma verificação registrada"),
                    ]
                    .spacing(6))
                    .padding(iced::Padding {
                        top: 12.0,
                        ..iced::Padding::ZERO
                    })
                    .into(),
                ],
            ));
        }
        let evidence = self.setting(
            "Exigir evidência para “verificado”",
            Some("Sem evidência o estado fica “não confirmado”"),
            false,
            row![kit::tone_chip(
                p,
                Tone::Success,
                "Sempre · regra da constituição",
                Some("i-lock")
            )]
            .into(),
        );
        let (oracle, processes) = if self.demo {
            (
                vec![
                    self.setting(
                        "Verificar automaticamente após alteração",
                        None,
                        false,
                        self.segmented(vec![
                            (None, "Nunca", false, None),
                            (None, "Perfil rápido", true, None),
                            (None, "Perfil padrão", false, None),
                        ]),
                    ),
                    evidence,
                    self.setting(
                        "Invalidar verificação quando",
                        None,
                        false,
                        row![
                            self.check_label(true, "arquivo de origem mudar"),
                            self.check_label(true, "spec mudar"),
                            self.check_label(false, "toolchain mudar"),
                        ]
                        .spacing(8)
                        .into(),
                    ),
                    self.setting(
                        "Guardar histórico de verificações",
                        None,
                        false,
                        self.stepper("90", "dias"),
                    ),
                ],
                vec![
                    self.setting(
                        "Prazo padrão",
                        Some("Cancela o processo filho ao expirar"),
                        false,
                        self.stepper("10", "min"),
                    ),
                    self.setting("Paralelismo de tarefas", None, false, self.stepper("2", "")),
                    self.setting(
                        "Variáveis de ambiente repassadas",
                        None,
                        false,
                        // Canvas row: 37 units, a whole-unit control band.
                        container(
                            row![
                                self.code("PATH RUSTUP_HOME CARGO_HOME", true),
                                // Canvas: 12 units here, 12.5 elsewhere.
                                text("Editar").size(12).color(p.link)
                            ]
                            .spacing(8)
                            .align_y(Alignment::Center),
                        )
                        .center_y(20)
                        .into(),
                    ),
                    self.setting(
                        "Diretório de artefatos",
                        Some("Fora do checkout, para manter o repositório pequeno"),
                        false,
                        self.code("~/.cache/ox", false),
                    ),
                ],
            )
        } else {
            // The canvas rows, each with the value this version really has
            // or the reason it is unavailable.
            (
                vec![
                    self.setting(
                        "Verificar automaticamente após alteração",
                        None,
                        false,
                        self.note("Indisponível · não há perfis de verificação"),
                    ),
                    evidence,
                    self.setting(
                        "Invalidar verificação quando",
                        None,
                        false,
                        self.note("Indisponível · não há verificações registradas"),
                    ),
                    self.setting(
                        "Guardar histórico de verificações",
                        None,
                        false,
                        self.note("Indisponível · o histórico não é gravado nesta versão"),
                    ),
                ],
                vec![
                    self.setting(
                        "Prazo padrão",
                        Some("Cancela o processo filho ao expirar"),
                        false,
                        self.fixed_value("10 segundos", "fixo nesta versão"),
                    ),
                    self.setting(
                        "Paralelismo de tarefas",
                        None,
                        false,
                        self.note("Indisponível · não configurável nesta versão"),
                    ),
                    self.setting(
                        "Variáveis de ambiente repassadas",
                        None,
                        false,
                        self.note("Indisponível · não configurável nesta versão"),
                    ),
                    self.setting(
                        "Diretório de artefatos",
                        None,
                        false,
                        self.note("Indisponível · pasta exclusiva por tentativa, não configurável"),
                    ),
                ],
            )
        };
        sections.push(self.cfg_section("Oráculo e evidência", None, oracle));
        sections.push(self.cfg_section("Execução de processos", None, processes));
        column(sections).into()
    }

    /// Footer: change count (or the session scope), Cancelar, Aplicar, OK.
    fn settings_footer(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let changes = self.settings_changes();
        let status = match changes {
            0 => "As preferências valem somente nesta sessão.".to_owned(),
            1 => "1 alteração não aplicada".to_owned(),
            n => format!("{n} alterações não aplicadas"),
        };
        let wrap = |id: usize, button: Element<'static, Message>| -> Element<'static, Message> {
            container(button)
                .id(iced::widget::Id::from(format!("welcome-control-{id}")))
                .into()
        };
        container(
            row![
                kit::icon("i-info", 13.0, p.text_muted),
                text(status)
                    .size(12)
                    .color(p.text_muted)
                    .width(Length::Fill),
                wrap(
                    225,
                    kit::action(
                        p,
                        Kind::Secondary,
                        self.focus == Some(225),
                        None,
                        "Cancelar",
                        Some(Message::BackSettings),
                        32.0
                    )
                    .into()
                ),
                wrap(
                    APPLY,
                    kit::action(
                        p,
                        Kind::Secondary,
                        self.focus == Some(APPLY),
                        None,
                        "Aplicar",
                        self.settings_dirty().then_some(Message::ApplySettings),
                        32.0
                    )
                    .into()
                ),
                wrap(
                    226,
                    kit::action(
                        p,
                        Kind::Primary,
                        self.focus == Some(226),
                        None,
                        "OK",
                        Some(Message::SaveSettings),
                        32.0
                    )
                    .into()
                ),
            ]
            .spacing(8)
            .align_y(Alignment::Center),
        )
        // Canvas footer: 32-unit buttons, 10 above and below (52 in all).
        .padding([10, 16])
        .width(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.toolbar_bg.into()),
            ..Default::default()
        })
        .into()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tree_ids_are_unique_and_search_filters_by_label_or_group() {
        let mut ids: Vec<_> = TREE
            .iter()
            .flat_map(|(_, items)| items.iter().map(|i| i.id))
            .collect();
        let count = ids.len();
        ids.sort_unstable();
        ids.dedup();
        assert_eq!(ids.len(), count);
        assert_eq!(visible_tree("").len(), TREE.len());
        let found = visible_tree("ATALHO");
        assert_eq!(found.len(), 1);
        assert_eq!(found[0].1[0].label, "Teclado e atalhos");
        assert_eq!(visible_tree("segurança")[0].1.len(), 2);
        assert!(visible_tree("inexistente").is_empty());
        for page in [
            Page::General,
            Page::Keyboard,
            Page::Models,
            Page::Agents,
            Page::Permissions,
            Page::Execution,
        ] {
            assert_eq!(page.category().1.target, Target::Page(page));
        }
        for (_, items) in TREE {
            for item in items {
                assert!(super::super::kit::has_icon(item.tile), "{}", item.tile);
            }
        }
    }
}
