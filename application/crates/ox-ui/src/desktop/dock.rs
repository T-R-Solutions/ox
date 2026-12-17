//! Active document heading and the bottom tool-window dock.
use super::{Desktop, Message, chrome, hint, kit};
use crate::design::{self, HEADING_FONT};
use crate::workbench::Surface;
use iced::widget::{Space, button, column, container, row, scrollable, text};
use iced::{Alignment, Element, Length};

/// Tool windows hosted by the bottom dock, in tab order (ids 640–643).
pub(super) const DOCK_TOOLS: [Surface; 4] = [
    Surface::Problems,
    Surface::Tests,
    Surface::Trace,
    Surface::Terminal,
];

impl Desktop {
    pub(super) fn dock_controls(&self) -> Vec<(usize, Message)> {
        if !self.dock_visible() {
            return Vec::new();
        }
        let mut controls: Vec<_> = DOCK_TOOLS
            .iter()
            .enumerate()
            .map(|(i, s)| (640 + i, Message::Navigate(*s)))
            .collect();
        controls.push((645, Message::Dock));
        controls
    }
    pub(super) fn dock_visible(&self) -> bool {
        self.dock_open && self.surface != Surface::Focus
    }
    /// Canvas document tab strip (30 units plus its rule): the open document
    /// as the active tab (white, two-unit action-colored top edge, icon and
    /// close). A demonstration also shows the canvas's inactive task tab.
    /// The tool panel opens from Exibir and Ctrl+J, as in the canvas.
    pub(super) fn document_heading(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let close_focused = self.focus == Some(chrome::TAB_CLOSE);
        let close = button(
            // Canvas close glyph: 11 units wide, no extra slot.
            container(kit::icon("i-x", 11.0, p.icon_faint))
                .center_x(11)
                .center_y(16),
        )
        .padding(0)
        .on_press_maybe((!self.back_stack.is_empty()).then_some(Message::GoBack))
        .style(move |_, status| kit::style(p, kit::Kind::Toolbar, close_focused, status));
        let title = if self.demo && self.surface == Surface::Tasks {
            "T-128 · Agrupar comandos"
        } else {
            chrome::tab_title(self.surface)
        };
        let tab = container(
            column![
                container(Space::new())
                    .width(Length::Fill)
                    .height(2)
                    .style(move |_| {
                        container::Style {
                            background: Some(p.action_bg.into()),
                            ..Default::default()
                        }
                    }),
                container(
                    row![
                        kit::icon(chrome::surface_icon(self.surface), 14.0, p.text_strong),
                        text(title)
                            .size(12.5)
                            .width(chrome::text_width(title, 12.5, HEADING_FONT))
                            .font(HEADING_FONT)
                            .color(p.text_strong)
                            .wrapping(text::Wrapping::None),
                        hint::show(
                            close,
                            "Fechar e voltar à tela anterior",
                            p,
                            hint::Position::Below,
                            hint::Activation::HoverOrFocus(close_focused),
                        ),
                    ]
                    .spacing(7)
                    .align_y(Alignment::Center)
                )
                .padding([0, 12])
                .center_y(28),
            ]
            .width(Length::Shrink),
        )
        .style(move |_| container::Style {
            background: Some(p.surface_base.into()),
            ..Default::default()
        });
        let mut strip = row![tab, kit::line(p.pane_border, true)].height(30);
        if self.demo {
            let focused = self.focus == Some(chrome::TAB_DEMO_TASK);
            let (icon, label, target) = if self.surface == Surface::Tasks {
                ("i-puzzle", "Plugins", Surface::Tools)
            } else {
                ("i-list", "T-128", Surface::Tasks)
            };
            strip = strip.push(
                button(
                    container(
                        row![
                            kit::icon(icon, 14.0, p.text_secondary),
                            text(label)
                                .size(12.5)
                                .width(chrome::text_width(label, 12.5, crate::design::UI_FONT))
                                .color(p.text_secondary)
                                .wrapping(text::Wrapping::None)
                        ]
                        .spacing(7)
                        .align_y(Alignment::Center),
                    )
                    .padding([0, 12])
                    .center_y(30),
                )
                .padding(0)
                .on_press(Message::Navigate(target))
                .style(move |_, status| {
                    let mut style = kit::style(p, kit::Kind::Flat, focused, status);
                    style.border.radius = 0.0.into();
                    style
                }),
            );
            strip = strip.push(kit::line(p.pane_border, true));
        }
        column![
            container(strip)
                .width(Length::Fill)
                .style(move |_| container::Style {
                    background: Some(p.surface_recessed.into()),
                    ..Default::default()
                }),
            kit::line(p.pane_border, false)
        ]
        .into()
    }
    /// Bottom tool panel as a canvas pane: underlined tabs (30 units),
    /// evidence badge and hide control in the header, content below.
    pub(super) fn dock_panel(&self, height: f32) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut tabs = row![].align_y(Alignment::Center);
        for (i, surface) in DOCK_TOOLS.iter().enumerate() {
            let active = *surface == self.dock_tool;
            let focused = self.focus == Some(640 + i);
            let color = if active {
                p.text_primary
            } else {
                p.text_secondary
            };
            let label = text(surface.title()).size(12).color(color);
            let label = if active {
                label.font(HEADING_FONT)
            } else {
                label
            };
            tabs = tabs.push(
                button(
                    column![
                        container(
                            row![
                                kit::icon(chrome::surface_icon(*surface), 13.0, color),
                                label
                            ]
                            .spacing(6)
                            .align_y(Alignment::Center)
                        )
                        .padding([0, 12])
                        .center_y(28),
                        container(Space::new())
                            .width(Length::Fill)
                            .height(2)
                            .style(move |_| container::Style {
                                background: active.then_some(p.action_bg.into()),
                                ..Default::default()
                            }),
                    ]
                    .width(Length::Shrink),
                )
                .padding(0)
                .on_press(Message::Navigate(*surface))
                .style(move |_, status| {
                    let mut style = kit::style(p, kit::Kind::Flat, focused, status);
                    style.border.radius = 0.0.into();
                    style
                }),
            );
        }
        let mut header = row![tabs, Space::new().width(Length::Fill)]
            .spacing(8)
            .align_y(Alignment::Center);
        if matches!(self.dock_tool, Surface::Tests | Surface::Trace) {
            header = header.push(self.evidence_badge());
        }
        let hide_focused = self.focus == Some(645);
        header = header.push(hint::show(
            button(
                container(kit::icon("i-x", 13.0, p.text_secondary))
                    .center_x(26)
                    .center_y(26),
            )
            .padding(0)
            .on_press(Message::Dock)
            .style(move |_, status| kit::style(p, kit::Kind::Toolbar, hide_focused, status)),
            "Ocultar painel de ferramentas",
            p,
            hint::Position::Below,
            hint::Activation::HoverOrFocus(hide_focused),
        ));
        column![
            kit::line(p.pane_border, false),
            container(header)
                .padding(iced::Padding {
                    top: 0.0,
                    right: 6.0,
                    bottom: 0.0,
                    left: 4.0
                })
                .height(30)
                .width(Length::Fill)
                .style(move |_| container::Style {
                    background: Some(p.toolbar_bg.into()),
                    ..Default::default()
                }),
            kit::line(p.pane_border, false),
            scrollable(
                container(self.tool_content(self.dock_tool))
                    .padding([8, 12])
                    .width(Length::Fill)
            )
            .id("dock")
            .direction(design::thin_scrollbar())
            .style(design::scrollable_style(p))
            .height(Length::Fill)
        ]
        // 30% of the work area (rounded by the caller), so short windows
        // keep the document usable.
        .height(height)
        .into()
    }
}
