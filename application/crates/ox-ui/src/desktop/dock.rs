//! Active document heading and the bottom tool-window dock.
use super::{Desktop, Message, icons};
use crate::design::{self, ButtonRole};
use crate::workbench::Surface;
use iced::widget::{Space, button, column, container, row, rule, scrollable, space, text};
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
    pub(super) fn document_heading(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let title = container(
            text(self.surface.title())
                .size(13)
                .color(p.text_primary)
                .wrapping(text::Wrapping::None),
        )
        .padding([7, 12]);
        let marker = container(Space::new().width(Length::Fill).height(2)).style(move |_| {
            container::Style {
                background: Some(p.selection_indicator.into()),
                ..Default::default()
            }
        });
        let heading = container(iced::widget::stack![
            container(title).padding(iced::Padding {
                top: 2.0,
                ..iced::Padding::ZERO
            }),
            column![marker]
        ])
        .style(move |_| container::Style {
            background: Some(p.surface_base.into()),
            ..Default::default()
        });
        column![
            container(heading)
                .width(Length::Fill)
                .padding([0, 6])
                .style(move |_| container::Style {
                    background: Some(p.explorer_bg.into()),
                    ..Default::default()
                }),
            rule::horizontal(1)
        ]
        .into()
    }
    pub(super) fn dock_panel(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut tabs = row![].spacing(1).align_y(Alignment::Center);
        for (i, surface) in DOCK_TOOLS.iter().enumerate() {
            let active = *surface == self.dock_tool;
            let focused = self.focus == Some(640 + i);
            tabs = tabs.push(
                button(text(surface.title()).size(13))
                    .padding([6, 12])
                    .on_press(Message::Navigate(*surface))
                    .style(move |_, status| {
                        let mut style =
                            design::button_style(p, ButtonRole::Tab(active), focused, status);
                        if active && !focused {
                            // Underline-equivalent: a solid boundary on the active tool.
                            style.border.color = p.selection_indicator;
                        }
                        style
                    }),
            );
        }
        let mut header = row![
            text("FERRAMENTAS").size(12).color(p.text_muted),
            tabs,
            space::horizontal()
        ]
        .spacing(12)
        .align_y(Alignment::Center);
        if matches!(self.dock_tool, Surface::Tests | Surface::Trace) {
            header = header.push(self.evidence_badge());
        }
        header = header.push(self.icon_control(
            645,
            "Ocultar painel de ferramentas",
            icons::Kind::Close,
            Message::Dock,
        ));
        column![
            rule::horizontal(1),
            container(header)
                .padding([4, 12])
                .width(Length::Fill)
                .style(move |_| container::Style {
                    background: Some(p.explorer_bg.into()),
                    ..Default::default()
                }),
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
        // 30% of the work area, so short windows keep the document usable.
        .height(Length::FillPortion(3))
        .into()
    }
}
