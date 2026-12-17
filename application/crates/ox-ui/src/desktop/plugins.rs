//! S12 Plugins as in the canvas v3 artboard "Plugins": extension list (350),
//! plugin detail (fill) and a 336-unit column with the Plugin Host and the
//! project suggestions. The desktop has no connected host, catalog or
//! installed plugin, so in normal use every pane keeps the canvas structure
//! with an honest empty or unavailable state; the canvas example data
//! appears only in a demonstration session (`OX_DEMO=1`).
use super::kit::{self, Kind, Tone};
use super::{Desktop, Element, Message, demo};
use crate::design::{self, HEADING_FONT};
use iced::widget::{
    Space, button, column, container, responsive, row, scrollable, text, text_input,
};
use iced::{Alignment, Color, Length};

pub(super) const TAB_BASE: usize = 750;
pub(super) const TABS: [&str; 3] = ["Instalados", "Marketplace", "Atualizações"];
const TAB_ICONS: [&str; 3] = ["i-puzzle", "i-download", "i-refresh"];
pub(super) const SEARCH: usize = 753;
pub(super) const ROW_BASE: usize = 800;
pub(super) const DETAIL_TAB_BASE: usize = 790;
/// Detail header actions (Atualizar, Desativar, Desinstalar), demonstration only.
pub(super) const DETAIL_ACTION_BASE: usize = 740;
/// "Instalar" of each suggestion, demonstration only.
pub(super) const SUGGESTION_BASE: usize = 743;
pub(super) const DETAIL_TABS: [&str; 5] = [
    "Visão geral",
    "Permissões",
    "Desempenho",
    "Notas da versão",
    "Avaliações",
];

impl Desktop {
    /// Demonstration plugins the search keeps, in list order: rendering
    /// and the focus order share this list.
    fn visible_plugins(&self) -> Vec<usize> {
        let query = self.plugin_query.trim().to_lowercase();
        (0..demo::PLUGINS.len())
            .filter(|&i| demo::PLUGINS[i].name.to_lowercase().contains(&query))
            .collect()
    }

    /// Controls of S12 in rendered order.
    pub(super) fn plugin_controls(&self) -> Vec<(usize, Message)> {
        let mut controls: Vec<(usize, Message)> = (0..TABS.len())
            .map(|tab| (TAB_BASE + tab, Message::PluginTab(tab)))
            .collect();
        // Without the Plugin Host there is nothing to search: the field is
        // unavailable and leaves the focus order.
        if self.demo {
            controls.push((SEARCH, Message::InputFocused(SEARCH)));
        }
        if self.demo && self.plugin_tab == 0 {
            controls.extend(
                self.visible_plugins()
                    .into_iter()
                    .map(|i| (ROW_BASE + i, Message::PluginSelect(i))),
            );
            controls.extend((0..3).map(|i| (DETAIL_ACTION_BASE + i, Message::DemoNotice)));
            controls.extend(
                (0..DETAIL_TABS.len()).map(|i| (DETAIL_TAB_BASE + i, Message::PluginDetailTab(i))),
            );
        }
        if self.demo {
            controls.extend(
                (0..demo::SUGGESTED.len()).map(|i| (SUGGESTION_BASE + i, Message::DemoNotice)),
            );
        }
        controls
    }

    pub(super) fn tools_view(&self) -> Element<'_, Message> {
        let list = self.plugin_list_pane();
        let available = self.width - self.sidebar_width() - super::chrome::RAIL_WIDTH - 1.0;
        let body: Element<'_, Message> = if available >= 1100.0 {
            let aside = column![
                container(self.plugin_host_pane()).height(Length::Shrink),
                self.plugin_suggestions_pane()
            ]
            .spacing(6)
            .height(Length::Fill);
            row![
                container(list).width(350).height(Length::Fill),
                container(self.plugin_detail_pane())
                    .width(Length::Fill)
                    .height(Length::Fill),
                container(aside).width(336).height(Length::Fill)
            ]
            .spacing(6)
            .into()
        } else {
            // Narrow windows: host and suggestions side by side under the
            // detail, so both bodies (and their empty-state reasons) stay
            // visible instead of stacking into a clipped column. The list keeps
            // its 350 and the splits are rounded to whole units (crisp rules).
            let right = responsive(move |size| {
                let upper = ((size.height - 6.0) * 0.6).round();
                let half = ((size.width - 6.0) / 2.0).round();
                column![
                    container(self.plugin_detail_pane()).height(upper),
                    row![
                        container(self.plugin_host_pane())
                            .width(half)
                            .height(Length::Fill),
                        container(self.plugin_suggestions_pane())
                            .width(Length::Fill)
                            .height(Length::Fill)
                    ]
                    .spacing(6)
                    .height(Length::Fill)
                ]
                .spacing(6)
                .into()
            });
            row![
                container(list).width(350).height(Length::Fill),
                container(right).width(Length::Fill).height(Length::Fill)
            ]
            .spacing(6)
            .into()
        };
        container(body)
            .padding(6)
            .width(Length::Fill)
            .height(Length::Fill)
            .into()
    }

    fn plugin_tabs(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let tab = |index: usize| -> Element<'_, Message> {
            let selected = self.plugin_tab == index;
            let focused = self.focus == Some(TAB_BASE + index);
            let color = if selected {
                p.text_primary
            } else {
                p.text_secondary
            };
            let label = if index == 2 && self.demo {
                "Atualizações (1)"
            } else {
                TABS[index]
            };
            let caption = text(label).size(12).color(color);
            let caption = if selected {
                caption.font(HEADING_FONT)
            } else {
                caption
            };
            // Canvas: the label centered in the whole 30-unit tab, the
            // underline an inset shadow over its bottom.
            button(iced::widget::stack![
                container(
                    row![kit::icon(TAB_ICONS[index], 13.0, color), caption]
                        .spacing(6)
                        .align_y(Alignment::Center)
                )
                .padding([0, 10])
                .center_y(30),
                column![
                    Space::new().height(28),
                    container(Space::new())
                        .width(Length::Fill)
                        .height(2)
                        .style(move |_| container::Style {
                            background: selected.then_some(p.action_bg.into()),
                            ..Default::default()
                        })
                ]
            ])
            .padding(0)
            .on_press(Message::PluginTab(index))
            .style(move |_, status| {
                let mut style = kit::style(p, Kind::Flat, focused, status);
                style.border.radius = 0.0.into();
                style
            })
            .into()
        };
        container(column![row![tab(0), tab(1)], row![tab(2)]])
            .padding(iced::Padding {
                top: 0.0,
                right: 6.0,
                bottom: 0.0,
                left: 10.0,
            })
            .width(Length::Fill)
            .style(move |_| container::Style {
                background: Some(p.toolbar_bg.into()),
                ..Default::default()
            })
            .into()
    }

    fn plugin_row(&self, index: usize) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let plugin = &demo::PLUGINS[index];
        let selected = self.plugin_selected == index;
        let focused = self.focus == Some(ROW_BASE + index);
        let fade = |color: Color| {
            if plugin.enabled {
                color
            } else {
                color.scale_alpha(0.62)
            }
        };
        let mut name = row![
            text(plugin.name)
                .size(12.5)
                .line_height(text::LineHeight::Absolute(16.0.into()))
                .font(HEADING_FONT)
                .color(fade(p.text_primary))
                .wrapping(text::Wrapping::None)
        ]
        .spacing(6)
        .align_y(Alignment::Center);
        if let Some((tone, label)) = plugin.tag {
            name = name.push(kit::tone_chip(p, tone, label, None));
        }
        let content = row![
            kit::art(plugin.mark, 30.0).opacity(if plugin.enabled { 1.0_f32 } else { 0.62 }),
            // Whole-unit lines keep each row at the canvas 45 + rule, so the
            // rules stay crisp instead of landing between pixels.
            column![
                name,
                text(plugin.meta)
                    .size(11.5)
                    .line_height(text::LineHeight::Absolute(15.0.into()))
                    .color(fade(p.text_muted))
            ]
            .width(Length::Fill),
            kit::faded_switch(p, plugin.enabled, if plugin.enabled { 1.0 } else { 0.62 }),
        ]
        .spacing(10)
        .align_y(Alignment::Center);
        let marker = container(Space::new())
            .width(2)
            .height(Length::Fill)
            .style(move |_| container::Style {
                background: selected.then_some(p.action_bg.into()),
                ..Default::default()
            });
        column![
            button(
                row![
                    marker,
                    // The canvas marker is an inset shadow: 2 + 8 = 10.
                    container(content)
                        .padding(iced::Padding {
                            top: 7.0,
                            right: 10.0,
                            bottom: 7.0,
                            left: 8.0,
                        })
                        .width(Length::Fill)
                ]
                .height(Length::Shrink)
            )
            .padding(0)
            .width(Length::Fill)
            .on_press(Message::PluginSelect(index))
            .style(move |_, status| {
                let mut style = kit::style(p, Kind::Flat, focused, status);
                if selected {
                    style.background = Some(p.row_selected.into());
                }
                style
            }),
            kit::line(p.canvas_bg, false)
        ]
        .into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn plugin_list_pane(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let search_focused = self.focus == Some(SEARCH);
        let search = row![
            // Canvas: the light field border of the tool panes.
            Self::tracked_styled_input(
                text_input(
                    match self.plugin_tab {
                        0 => "Pesquisar instalados",
                        1 => "Pesquisar no Marketplace",
                        _ => "Pesquisar atualizações",
                    },
                    &self.plugin_query,
                )
                .id("plugin-search")
                .on_input_maybe(self.demo.then_some(Message::PluginQuery))
                .size(12)
                .line_height(text::LineHeight::Absolute(16.0.into()))
                .padding(iced::Padding {
                    top: 5.0,
                    right: 8.0,
                    bottom: 5.0,
                    left: 27.0,
                })
                .style(move |_, status| {
                    let mut style = design::input_style(p, status);
                    if matches!(status, text_input::Status::Disabled) {
                        // Unavailable: recessed and borderless.
                        style.border.width = 0.0;
                    } else if !search_focused {
                        style.border.color = p.input_border;
                        style.border.width = 1.0;
                    }
                    style.border.radius = 3.0.into();
                    style
                }),
                SEARCH
            ),
            // Canvas: 27-unit filter slot, glyph 5 from its left edge.
            container(kit::icon(
                "i-filter",
                14.0,
                if self.demo {
                    p.text_muted
                } else {
                    kit::unavailable_text(p)
                }
            ))
            .padding(iced::Padding {
                left: 5.0,
                ..iced::Padding::ZERO
            })
            .width(27)
            .center_y(26),
        ]
        .spacing(6)
        .align_y(Alignment::Center);
        let search = iced::widget::stack![
            search,
            container(kit::icon("i-search", 12.0, p.text_muted)).padding([7, 7])
        ];
        let body: Element<'_, Message> = if self.demo && self.plugin_tab == 0 {
            let enabled = demo::PLUGINS.iter().filter(|plugin| plugin.enabled).count();
            let mut rows = column![kit::group_row(
                p,
                25.0,
                None,
                format!("Ativos · {enabled}"),
                None,
                10.0
            )];
            let mut disabled_header = false;
            for index in self.visible_plugins() {
                let plugin = &demo::PLUGINS[index];
                if !plugin.enabled && !disabled_header {
                    disabled_header = true;
                    rows = rows.push(kit::group_row(
                        p,
                        25.0,
                        None,
                        format!("Desativados · {}", demo::PLUGINS.len() - enabled),
                        None,
                        10.0,
                    ));
                }
                rows = rows.push(self.plugin_row(index));
            }
            scrollable(rows)
                .direction(design::thin_scrollbar())
                .style(design::scrollable_style(p))
                .height(Length::Fill)
                .into()
        } else {
            let (title, detail) = match self.plugin_tab {
                0 => (
                    "Nenhum plugin instalado",
                    "O Plugin Host ainda não está conectado ao desktop; não há plugins para listar.",
                ),
                1 => (
                    "Marketplace indisponível",
                    "Nenhum catálogo de plugins está conectado a esta instalação.",
                ),
                _ => (
                    "Nenhuma atualização",
                    "Sem plugins instalados, não há atualizações a verificar.",
                ),
            };
            column![
                kit::group_row(p, 25.0, None, "Instalados · indisponível", None, 10.0),
                self.pane_empty("i-puzzle", title, detail)
            ]
            .into()
        };
        container(column![
            self.plugin_tabs(),
            kit::line(p.pane_border, false),
            container(search).padding(6),
            kit::line(p.group_divider, false),
            body
        ])
        .padding(1)
        .width(Length::Fill)
        .height(Length::Fill)
        .style(move |_| kit::boxed(Some(p.surface_base), p.pane_border, 1.0, 0.0))
        .into()
    }

    /// Centered empty state inside a canvas pane.
    pub(super) fn pane_empty<'a>(
        &self,
        icon: &str,
        title: &'a str,
        detail: &'a str,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        container(
            column![
                kit::icon(icon, 22.0, p.icon_faint),
                text(title)
                    .size(13)
                    .font(HEADING_FONT)
                    .color(p.text_primary)
                    .align_x(Alignment::Center),
                text(detail)
                    .size(12)
                    .color(p.text_muted)
                    .align_x(Alignment::Center)
                    .wrapping(text::Wrapping::WordOrGlyph),
            ]
            .spacing(6)
            .align_x(Alignment::Center)
            .max_width(300),
        )
        .padding([28, 16])
        .center_x(Length::Fill)
        .into()
    }

    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn plugin_detail_pane(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        if !(self.demo && self.plugin_tab == 0) {
            let actions = row![
                kit::action(
                    p,
                    Kind::Primary,
                    false,
                    Some("i-download"),
                    "Instalar",
                    None,
                    30.0
                ),
                kit::action(
                    p,
                    Kind::Secondary,
                    false,
                    Some("i-power"),
                    "Ativar",
                    None,
                    30.0
                ),
                kit::action(
                    p,
                    Kind::DangerOutline,
                    false,
                    Some("i-trash"),
                    "Desinstalar",
                    None,
                    30.0
                ),
            ]
            .spacing(6);
            return kit::pane(
                p,
                Some("i-puzzle"),
                "Detalhes",
                None,
                column![
                    self.pane_empty(
                        "i-puzzle",
                        "Nenhum plugin selecionado",
                        "Selecione um plugin na lista para ver versão, permissões, desempenho e estado.",
                    ),
                    container(
                        column![
                            actions,
                            text("Disponível quando o Plugin Host estiver conectado ao desktop.")
                                .size(12)
                                .color(p.text_muted)
                        ]
                        .spacing(8)
                        .align_x(Alignment::Center)
                    )
                    .center_x(Length::Fill)
                ]
                .into(),
            );
        }
        let plugin = &demo::PLUGINS[self.plugin_selected.min(demo::PLUGINS.len() - 1)];
        let header = row![
            kit::art(plugin.mark, 56.0),
            column![
                row![
                    text(plugin.name)
                        .size(20)
                        .font(HEADING_FONT)
                        .color(p.text_primary),
                    kit::tone_chip(
                        p,
                        if plugin.enabled {
                            Tone::Success
                        } else {
                            Tone::Neutral
                        },
                        if plugin.enabled {
                            "Ativo"
                        } else {
                            "Desativado"
                        },
                        Some("i-check")
                    ),
                    kit::tone_chip(p, Tone::Info, "Verificado pela Ox Labs", Some("i-verified")),
                ]
                .spacing(8)
                .align_y(Alignment::Center)
                .wrap(),
                text(demo::plugin_meta(plugin))
                    .size(12.5)
                    .color(p.text_secondary),
                row![
                    kit::stars(p, 5, 12.0),
                    text("4,7 · 1,2 mil avaliações")
                        .size(12)
                        .color(p.text_muted),
                    row![
                        kit::icon("i-download", 12.0, p.text_muted),
                        text("48 mil").size(12).color(p.text_muted)
                    ]
                    .spacing(4)
                    .align_y(Alignment::Center)
                ]
                .spacing(12)
                .align_y(Alignment::Center),
            ]
            .spacing(5)
            .width(Length::Fill),
            row![
                kit::action(
                    p,
                    Kind::Primary,
                    self.focus == Some(DETAIL_ACTION_BASE),
                    Some("i-download"),
                    "Atualizar para 0.9.3",
                    Some(Message::DemoNotice),
                    30.0
                )
                .width(160),
                kit::action(
                    p,
                    Kind::Secondary,
                    self.focus == Some(DETAIL_ACTION_BASE + 1),
                    Some("i-power"),
                    "Desativar",
                    Some(Message::DemoNotice),
                    30.0
                )
                .width(99),
                kit::action(
                    p,
                    Kind::DangerOutline,
                    self.focus == Some(DETAIL_ACTION_BASE + 2),
                    Some("i-trash"),
                    "Desinstalar",
                    Some(Message::DemoNotice),
                    30.0
                )
                .width(109),
            ]
            .spacing(6),
        ]
        .spacing(14)
        .align_y(Alignment::Start);
        let tabs = row(DETAIL_TABS.iter().enumerate().map(|(i, label)| {
            let selected = self.plugin_detail_tab == i;
            let focused = self.focus == Some(DETAIL_TAB_BASE + i);
            let caption = text(*label)
                .size(12.5)
                .line_height(text::LineHeight::Absolute(16.0.into()))
                .color(if selected {
                    p.text_primary
                } else {
                    p.text_muted
                });
            let caption = if selected {
                caption.font(HEADING_FONT)
            } else {
                caption
            };
            button(
                column![
                    // Canvas: 8 + 16 + 8, the underline an inset shadow
                    // inside the bottom padding.
                    container(caption).padding(iced::Padding {
                        top: 8.0,
                        right: 10.0,
                        bottom: 6.0,
                        left: 10.0,
                    }),
                    container(Space::new())
                        .width(Length::Fill)
                        .height(2)
                        .style(move |_| container::Style {
                            background: selected.then_some(p.action_bg.into()),
                            ..Default::default()
                        })
                ]
                .width(Length::Shrink),
            )
            .padding(0)
            .on_press(Message::PluginDetailTab(i))
            .style(move |_, status| {
                let mut style = kit::style(p, Kind::Flat, focused, status);
                style.border.radius = 0.0.into();
                style
            })
            .into()
        }))
        .spacing(2)
        .padding([0, 14]);
        let content: Element<'_, Message> = if self.plugin_detail_tab == 0 {
            responsive(move |size| {
                if size.width >= 760.0 {
                    row![
                        self.plugin_overview(),
                        kit::line(p.canvas_bg, true),
                        self.plugin_charts()
                    ]
                    .height(Length::Shrink)
                    .into()
                } else {
                    column![self.plugin_overview(), self.plugin_charts()].into()
                }
            })
            .height(Length::Shrink)
            .into()
        } else {
            self.pane_empty(
                "i-info",
                DETAIL_TABS[self.plugin_detail_tab],
                "Esta seção da demonstração não tem dados de exemplo no canvas.",
            )
        };
        // Canvas .tb buttons (border-box): 15 + 2 x 6 padding + 2 x 1 border.
        let trailing = row![
            container(kit::icon("i-external", 15.0, p.text_secondary))
                .center_x(29)
                .center_y(26),
            container(kit::icon("i-more", 15.0, p.text_secondary))
                .center_x(29)
                .center_y(26)
        ]
        .spacing(2);
        kit::pane_with(
            p,
            Some(kit::art(plugin.mark, 15.0).into()),
            plugin.name,
            Some(trailing.into()),
            scrollable(column![
                container(header).padding([16, 18]),
                kit::line(p.panel_divider, false),
                tabs,
                kit::line(p.panel_divider, false),
                content
            ])
            .direction(design::thin_scrollbar())
            .style(design::scrollable_style(p))
            .into(),
        )
    }

    fn plugin_host_pane(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let rows: Vec<(&str, Element<'_, Message>)> = if self.demo {
            let mut rows: Vec<(&str, Element<'_, Message>)> = vec![(
                "Plugin Host",
                kit::tone_chip(p, Tone::Success, "Em execução", Some("i-check")),
            )];
            rows.extend(
                demo::HOST
                    .iter()
                    .map(|(label, value)| (*label, kit::value(p, *value))),
            );
            rows
        } else {
            vec![
                (
                    "Plugin Host",
                    kit::tone_chip(p, Tone::Neutral, "Não conectado", Some("i-power")),
                ),
                ("Protocolo", kit::value(p, "Sem sessão com o desktop")),
                (
                    "Processos",
                    kit::value(p, "Indisponível · host não iniciado"),
                ),
                ("Memória total", kit::value(p, "Indisponível · sem medição")),
                (
                    "Último erro",
                    kit::value(p, "Indisponível · host não iniciado"),
                ),
            ]
        };
        let refresh = container(kit::icon(
            "i-refresh",
            14.0,
            if self.demo {
                p.text_secondary
            } else {
                kit::unavailable_text(p)
            },
        ))
        .center_x(26)
        .center_y(26);
        kit::pane(
            p,
            Some("i-chip"),
            "Plugin Host",
            Some(refresh.into()),
            // Scrolls when the tool panel shortens the window's lower band.
            scrollable(column(
                rows.into_iter()
                    .map(|(label, value)| kit::definition(p, label, 110.0, value)),
            ))
            .direction(design::thin_scrollbar())
            .style(design::scrollable_style(p))
            .into(),
        )
    }

    fn plugin_suggestions_pane(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        // Canvas: a 12-unit link padded 6 inside the header's own 6.
        // Without a demonstration the catalog is not connected: the label is
        // muted, not a live link.
        let link_color = if self.demo {
            p.link
        } else {
            kit::unavailable_text(p)
        };
        let link =
            container(text("Marketplace").size(12).color(link_color)).padding(iced::Padding {
                right: 6.0,
                ..iced::Padding::ZERO
            });
        let body: Element<'_, Message> =
            if self.demo {
                column(demo::SUGGESTED.iter().enumerate().map(
                    |(i, (mark, name, detail, rating))| {
                        column![
                            row![
                                kit::art(mark, 30.0),
                                // Canvas: 16 + 15 lines, stars 2 below (60 per row).
                                column![
                                    text(*name)
                                        .size(12.5)
                                        .line_height(text::LineHeight::Absolute(16.0.into()))
                                        .font(HEADING_FONT)
                                        .color(p.text_primary),
                                    text(*detail)
                                        .size(11.5)
                                        .line_height(text::LineHeight::Absolute(15.0.into()))
                                        .wrapping(text::Wrapping::None)
                                        .color(p.text_muted),
                                    Space::new().height(2),
                                    kit::stars(p, *rating, 10.0),
                                ]
                                .width(Length::Fill),
                                kit::action(
                                    p,
                                    Kind::Secondary,
                                    self.focus == Some(SUGGESTION_BASE + i),
                                    None,
                                    "Instalar",
                                    Some(Message::DemoNotice),
                                    26.0
                                ),
                            ]
                            .spacing(10)
                            .align_y(Alignment::Center)
                            .padding([8, 12]),
                            kit::line(p.canvas_bg, false)
                        ]
                        .into()
                    },
                ))
                .into()
            } else {
                self.pane_empty(
                    "i-star",
                    "Sem sugestões",
                    "Sugestões dependem do catálogo de plugins, que não está conectado.",
                )
            };
        kit::pane_with(
            p,
            Some(kit::icon("i-star", 15.0, p.rating).into()),
            "Sugeridos para este projeto",
            Some(link.into()),
            scrollable(body)
                .direction(design::thin_scrollbar())
                .style(design::scrollable_style(p))
                .height(Length::Fill)
                .into(),
        )
    }

    fn plugin_overview(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        column![
            text("Conecta o rust-analyzer ao Ox: diagnósticos, navegação e símbolos entram no grafo estrutural e no contexto dos agentes. O processo roda isolado como filho do Plugin Host e é encerrado com a sessão.")
                .size(13)
                .color(p.text_secondary)
                .line_height(1.55),
            // Canvas margins: 14 above each caption, 4 below the first and
            // 6 below the second; permission rows of 18 + 16 + rule.
            Space::new().height(14),
            kit::caps(p, "Permissões"),
            Space::new().height(4),
            column(demo::PERMISSIONS.iter().map(|(icon, label, tone, state, state_icon)| {
                let mark: Element<'_, Message> = if icon.starts_with("i-f-") {
                    kit::art(icon, 18.0).into()
                } else {
                    kit::icon(icon, 16.0, p.capability_mark).into()
                };
                column![
                    row![
                        mark,
                        text(*label).size(12.5).color(p.text_primary).width(Length::Fill),
                        kit::tone_chip(p, *tone, *state, Some(state_icon))
                    ]
                    .spacing(10)
                    .align_y(Alignment::Center)
                    .padding([8, 0]),
                    kit::line(p.canvas_bg, false)
                ]
                .into()
            })),
            Space::new().height(14),
            kit::caps(p, "Contribui com"),
            Space::new().height(6),
            row(demo::CONTRIBUTES
                .iter()
                .map(|(icon, label)| kit::tone_chip(p, Tone::Neutral, *label, Some(icon))))
            .spacing(6)
            .wrap()
            .vertical_spacing(6),
        ]
        .padding([14, 18])
        .width(Length::Fill)
        .into()
    }

    fn plugin_charts(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        // Canvas: the top y label rises above the plot into the caption's
        // margin; a 12-unit caption line keeps the plot 19 units down.
        column![
            // The caption overhangs an 11-unit band (containers do not
            // clip), so the plot's first rule lands on the canvas's whole
            // unit 19 below the caption box with the glyphs unmoved.
            container(
                text("Memória nas últimas 24 h")
                    .size(11.5)
                    .line_height(text::LineHeight::Absolute(12.0.into()))
                    .font(HEADING_FONT)
                    .color(p.text_secondary)
            )
            .padding(iced::Padding {
                top: 2.0,
                ..iced::Padding::ZERO
            })
            .height(11),
            kit::line_chart(
                p,
                &demo::MEMORY,
                160.0,
                ["0", "40", "80", "120", "160"],
                &["00h", "04h", "08h", "12h", "16h", "20h", "24h"],
                140.0,
                p.lang_markdown,
            ),
            // 14 plus the unit the caption band above gave back.
            Space::new().height(15),
            text("Latência p95 por requisição")
                .size(11.5)
                .line_height(text::LineHeight::Absolute(15.0.into()))
                .font(HEADING_FONT)
                .color(p.text_secondary),
            Space::new().height(4),
            column![
                container(row(demo::LATENCY_LABELS.iter().map(|label| {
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
                    &demo::LATENCY
                        .iter()
                        .map(|(label, value)| ((*label).to_owned(), *value))
                        .collect::<Vec<_>>(),
                    200.0,
                    140.0,
                    p.series_teal,
                ),
            ],
        ]
        .padding([14, 18])
        .width(Length::Fill)
        .into()
    }
}
