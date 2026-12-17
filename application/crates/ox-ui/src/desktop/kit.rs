//! Canvas v3 building blocks (REDESIGN-CANVAS-20261212): the icons, buttons,
//! chips, switches, panes, group rows and charts of the "Ox — Redesign v3
//! (desktop)" canvas, drawn with palette roles only. Multicolor icons are
//! embedded artwork from the canvas (like the OX signature); monochrome icons
//! are tinted by a role.
#![expect(
    clippy::large_types_passed_by_value,
    reason = "every style closure owns a copy of the Copy palette; a reference would be copied anyway"
)]
use super::canvas_icons::ICONS;
use super::{Element, Message};
use crate::design::{CODE_FONT, HEADING_FONT};
use crate::tokens::Palette;
use iced::advanced::{Layout, Widget, layout, mouse, renderer, widget::Tree};
use iced::widget::svg::{self, Handle, Svg};
use iced::widget::{Space, button, column, container, row, stack, text};
use iced::{Alignment, Border, Color, Length, Rectangle, Shadow, Size, Theme};
use std::sync::OnceLock;

fn handles() -> &'static [Handle] {
    static HANDLES: OnceLock<Vec<Handle>> = OnceLock::new();
    HANDLES.get_or_init(|| {
        ICONS
            .iter()
            .map(|(_, svg, _)| Handle::from_memory(svg.as_bytes()))
            .collect()
    })
}

fn index(name: &str) -> usize {
    ICONS
        .binary_search_by(|(id, _, _)| id.cmp(&name))
        .unwrap_or_else(|_| {
            debug_assert!(false, "unknown canvas icon {name}");
            ICONS
                .binary_search_by(|(id, _, _)| id.cmp(&"i-info"))
                .unwrap_or(0)
        })
}

/// Whether a canvas icon exists (used by tests).
#[cfg(test)]
pub(super) fn has_icon(name: &str) -> bool {
    ICONS.binary_search_by(|(id, _, _)| id.cmp(&name)).is_ok()
}

/// Monochrome canvas icon tinted with `color`.
pub(super) fn icon<'a>(name: &str, size: f32, color: Color) -> Svg<'a> {
    Svg::new(handles()[index(name)].clone())
        .width(size)
        .height(size)
        .style(move |_, _| svg::Style { color: Some(color) })
}

/// Multicolor canvas artwork at its own colors (language, plugin and
/// category marks).
pub(super) fn art<'a>(name: &str, size: f32) -> Svg<'a> {
    let index = index(name);
    debug_assert!(!ICONS[index].2 || name.starts_with("i-"), "{name}");
    Svg::new(handles()[index].clone()).width(size).height(size)
}

/// A one-unit line in `color`, horizontal unless `vertical`.
pub(super) fn line<'a>(color: Color, vertical: bool) -> Element<'a, Message> {
    let base = container(Space::new());
    let base = if vertical {
        base.width(1).height(Length::Fill)
    } else {
        base.height(1).width(Length::Fill)
    };
    base.style(move |_| container::Style {
        background: Some(color.into()),
        ..Default::default()
    })
    .into()
}

/// Short vertical separator of the toolbar (1×18, 4 units of margin).
pub(super) fn separator<'a>(p: Palette) -> Element<'a, Message> {
    container(
        container(Space::new())
            .width(1)
            .height(18)
            .style(move |_| container::Style {
                background: Some(p.pane_border.into()),
                ..Default::default()
            }),
    )
    .padding([0, 4])
    .into()
}

/// Background-and-border helper for plain boxes.
pub(super) fn boxed(
    background: Option<Color>,
    border: Color,
    width: f32,
    radius: f32,
) -> container::Style {
    container::Style {
        background: background.map(Into::into),
        border: Border {
            color: border,
            width,
            radius: radius.into(),
        },
        ..Default::default()
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(super) enum Kind {
    /// Filled action (30 high, action fill and darker outline).
    Primary,
    /// White fill with the input outline.
    Secondary,
    /// White fill, error text and a light error outline.
    DangerOutline,
    /// Borderless toolbar button that shows a fill on hover.
    Toolbar,
    /// Toolbar button with an outline (inspector "more").
    ToolbarOutlined,
    /// Combobox look: white fill, outline and 3-unit radius.
    Combo,
    /// Command menu trigger on the dark title bar.
    Menu,
    /// Title-bar trigger that is open or selected.
    MenuOpen,
    /// Activity rail entry; `true` is the active destination.
    Rail(bool),
    /// Plain row or card that only shows hover and focus.
    Flat,
    /// White card with a border that lifts on hover (start actions).
    Card,
}

/// Button style for the canvas kinds. Focus adds a two-unit boundary in the
/// focus role. Disabled filled and outlined buttons share one recessed,
/// borderless look with muted content, so an unavailable action never reads
/// as an enabled one (DESIGN: unavailable buttons drop their outline).
pub(super) fn style(
    p: Palette,
    kind: Kind,
    focused: bool,
    status: button::Status,
) -> button::Style {
    let hovered = matches!(status, button::Status::Hovered | button::Status::Pressed);
    let disabled = status == button::Status::Disabled;
    let (mut bg, mut fg, mut border, radius) = match kind {
        Kind::Primary => (Some(p.action_bg), p.action_text, p.action_hover, 4.0),
        Kind::Secondary => (Some(p.surface_base), p.text_primary, p.input_border, 4.0),
        Kind::DangerOutline => (Some(p.surface_base), p.error_fg, p.danger_border, 4.0),
        Kind::Toolbar => (None, p.text_secondary, Color::TRANSPARENT, 4.0),
        Kind::ToolbarOutlined => (None, p.text_secondary, p.input_border, 4.0),
        Kind::Combo => (Some(p.surface_base), p.text_primary, p.input_border, 3.0),
        Kind::Menu => (None, p.chrome_text, Color::TRANSPARENT, 4.0),
        Kind::MenuOpen => (Some(p.chrome_hover), p.text_shell, Color::TRANSPARENT, 4.0),
        // The active ring sits outside the item (see `chrome::rail_button`).
        Kind::Rail(true) => (Some(p.surface_base), p.action_bg, Color::TRANSPARENT, 6.0),
        Kind::Rail(false) => (None, p.text_secondary, Color::TRANSPARENT, 6.0),
        Kind::Flat => (None, p.text_primary, Color::TRANSPARENT, 0.0),
        Kind::Card => (Some(p.surface_base), p.text_primary, p.pane_border, 6.0),
    };
    if hovered && !disabled {
        match kind {
            Kind::Primary => bg = Some(p.action_hover),
            Kind::Secondary | Kind::DangerOutline | Kind::Combo | Kind::Flat => {
                bg = Some(p.hover_bg);
            }
            Kind::Toolbar | Kind::ToolbarOutlined => {
                bg = Some(p.hover_bg);
                border = p.border_decorative;
            }
            Kind::Menu | Kind::MenuOpen => bg = Some(p.chrome_hover),
            Kind::Rail(false) => {
                bg = Some(p.border_decorative);
                fg = p.text_primary;
            }
            Kind::Rail(true) => {}
            Kind::Card => border = p.border_decorative,
        }
    }
    if disabled {
        fg = unavailable_text(p);
        if matches!(kind, Kind::Primary | Kind::Secondary | Kind::DangerOutline) {
            // On the recessed fill the ink has its own token: in high contrast
            // it stays a third into the fill instead of half (above 4.5:1).
            fg = p.unavailable_on_recessed;
            bg = Some(p.surface_recessed);
            border = Color::TRANSPARENT;
        }
    }
    let ring = focused && !disabled;
    let width = if ring {
        border = match kind {
            Kind::Menu | Kind::MenuOpen => p.text_shell,
            _ => p.focus,
        };
        2.0
    } else if border == Color::TRANSPARENT {
        0.0
    } else {
        1.0
    };
    button::Style {
        background: bg.map(Into::into),
        text_color: fg,
        border: Border {
            color: border,
            width,
            radius: radius.into(),
        },
        shadow: Shadow::default(),
        snap: true,
    }
}

/// Labelled action button: optional icon (14) and 12.5 text, 30 high.
#[allow(clippy::too_many_arguments)]
pub(super) fn action<'a>(
    p: Palette,
    kind: Kind,
    focused: bool,
    icon_name: Option<&str>,
    label: &'a str,
    message: Option<Message>,
    height: f32,
) -> iced::widget::Button<'a, Message> {
    let color = match kind {
        Kind::Primary => p.action_text,
        Kind::DangerOutline => p.error_fg,
        _ => p.text_primary,
    };
    let color = if message.is_none() {
        unavailable_text(p)
    } else {
        color
    };
    let mut content = row![].spacing(6).align_y(Alignment::Center);
    if let Some(name) = icon_name {
        content = content.push(icon(name, 14.0, color));
    }
    let label = text(label).size(12.5).wrapping(text::Wrapping::None);
    content = content.push(if kind == Kind::Primary && message.is_some() {
        label.font(HEADING_FONT)
    } else {
        label
    });
    button(container(content).center_y(Length::Fill))
        .height(height)
        // Canvas: 12 of padding inside a one-unit border (drawn inside here).
        .padding([0, 13])
        .on_press_maybe(message)
        .style(move |_, status| style(p, kind, focused, status))
}

/// A demonstration button: drawn as the canvas shows it (enabled look),
/// but without an action, so it is outside the focus order.
pub(super) fn shown_action<'a>(
    p: Palette,
    kind: Kind,
    icon_name: Option<&str>,
    label: &'a str,
    height: f32,
) -> iced::widget::Button<'a, Message> {
    let color = match kind {
        Kind::Primary => p.action_text,
        Kind::DangerOutline => p.error_fg,
        _ => p.text_primary,
    };
    let mut content = row![].spacing(6).align_y(Alignment::Center);
    if let Some(name) = icon_name {
        content = content.push(icon(name, 14.0, color));
    }
    let label = text(label)
        .size(12.5)
        .color(color)
        .wrapping(text::Wrapping::None);
    content = content.push(if kind == Kind::Primary {
        label.font(HEADING_FONT)
    } else {
        label
    });
    button(container(content).center_y(Length::Fill))
        .height(height)
        .padding([0, 13])
        .style(move |_, _| style(p, kind, false, button::Status::Active))
}

/// Compact state chip: tinted fill, 11.5 semibold label and optional icon.
pub(super) fn chip<'a>(
    label: impl text::IntoFragment<'a>,
    icon_name: Option<&str>,
    background: Color,
    foreground: Color,
) -> Element<'a, Message> {
    let mut content = row![].spacing(4).align_y(Alignment::Center);
    if let Some(name) = icon_name {
        content = content.push(icon(name, 11.0, foreground));
    }
    content = content.push(
        text(label)
            .size(11.5)
            .font(HEADING_FONT)
            .color(foreground)
            .wrapping(text::Wrapping::None),
    );
    container(content)
        .padding([1, 7])
        .style(move |_| boxed(Some(background), Color::TRANSPARENT, 0.0, 3.0))
        .into()
}

/// Chip kinds of the canvas, by meaning.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(super) enum Tone {
    Success,
    Running,
    Warning,
    Error,
    Info,
    Neutral,
    Inferred,
    Planned,
}

pub(super) fn tone_chip<'a>(
    p: Palette,
    tone: Tone,
    label: impl text::IntoFragment<'a>,
    icon_name: Option<&str>,
) -> Element<'a, Message> {
    let (bg, fg) = match tone {
        Tone::Success => (p.success_bg, p.success_fg),
        Tone::Running => (p.domain_execution_bg, p.running_fg),
        Tone::Warning => (p.warning_bg, p.warning_fg),
        Tone::Error => (p.error_bg, p.error_fg),
        Tone::Info => (p.surface_selected, p.action_hover),
        Tone::Neutral | Tone::Planned => (p.explorer_bg, p.text_secondary),
        Tone::Inferred => (p.inferred_bg, p.inferred_fg),
    };
    chip(label, icon_name, bg, fg)
}

/// Canvas policy selector of the permission matrix: a 22-unit tone chip
/// with its icon and a trailing chevron (the demonstration shows it only).
pub(super) fn tone_select<'a>(
    p: Palette,
    tone: Tone,
    label: &'a str,
    icon_name: &str,
) -> Element<'a, Message> {
    let (bg, fg) = match tone {
        Tone::Success => (p.success_bg, p.success_fg),
        Tone::Running => (p.domain_execution_bg, p.running_fg),
        Tone::Warning => (p.warning_bg, p.warning_fg),
        Tone::Error => (p.error_bg, p.error_fg),
        Tone::Info => (p.surface_selected, p.action_hover),
        Tone::Neutral | Tone::Planned => (p.explorer_bg, p.text_secondary),
        Tone::Inferred => (p.inferred_bg, p.inferred_fg),
    };
    container(
        row![
            icon(icon_name, 11.0, fg),
            text(label)
                .size(11.5)
                .font(HEADING_FONT)
                .color(fg)
                .wrapping(text::Wrapping::None),
            icon("i-chev-d", 9.0, fg),
        ]
        .spacing(4)
        .align_y(Alignment::Center),
    )
    .padding([0, 8])
    .center_y(22)
    .style(move |_| boxed(Some(bg), Color::TRANSPARENT, 0.0, 3.0))
    .into()
}

/// Status bar with, in high contrast, a chrome-border rule on top: there
/// the bar and the page are both near-black and would otherwise merge.
pub(super) fn status_edge(
    p: Palette,
    appearance: crate::design::Appearance,
    bar: Element<'_, Message>,
) -> Element<'_, Message> {
    if appearance == crate::design::Appearance::HighContrast {
        column![line(p.chrome_border, false), bar].into()
    } else {
        bar
    }
}

/// Switch (32×18 track, 14 knob); visual state only.
pub(super) fn switch<'a>(p: Palette, on: bool) -> Element<'a, Message> {
    faded_switch(p, on, 1.0)
}

/// Switch drawn at `alpha`, as inside a canvas row with reduced opacity.
pub(super) fn faded_switch<'a>(p: Palette, on: bool, alpha: f32) -> Element<'a, Message> {
    let knob = container(Space::new())
        .width(14)
        .height(14)
        .style(move |_| boxed(Some(p.surface_base), Color::TRANSPARENT, 0.0, 7.0));
    let track = if on {
        row![Space::new().width(Length::Fill), knob]
    } else {
        row![knob, Space::new().width(Length::Fill)]
    };
    container(track.align_y(Alignment::Center))
        .width(32)
        .height(18)
        .padding(2)
        .style(move |_| {
            boxed(
                Some(if on { p.action_bg } else { p.track_off }.scale_alpha(alpha)),
                Color::TRANSPARENT,
                0.0,
                9.0,
            )
        })
        .into()
}

/// Section of the docked layout: white body, pane border and a 30-unit
/// header strip with icon, title and trailing controls.
pub(super) fn pane<'a>(
    p: Palette,
    icon_name: Option<&str>,
    title: impl text::IntoFragment<'a>,
    trailing: Option<Element<'a, Message>>,
    body: Element<'a, Message>,
) -> Element<'a, Message> {
    pane_with(
        p,
        icon_name.map(|name| icon(name, 15.0, p.text_secondary).into()),
        title,
        trailing,
        body,
    )
}

/// [`pane`] with a caller-drawn leading mark (plugin artwork, tinted icon).
pub(super) fn pane_with<'a>(
    p: Palette,
    leading: Option<Element<'a, Message>>,
    title: impl text::IntoFragment<'a>,
    trailing: Option<Element<'a, Message>>,
    body: Element<'a, Message>,
) -> Element<'a, Message> {
    let mut header = row![].spacing(7).align_y(Alignment::Center);
    if let Some(leading) = leading {
        header = header.push(leading);
    }
    header = header.push(
        text(title)
            .size(12)
            .font(HEADING_FONT)
            .color(p.text_primary)
            .wrapping(text::Wrapping::None),
    );
    header = header.push(Space::new().width(Length::Fill));
    if let Some(trailing) = trailing {
        header = header.push(trailing);
    }
    container(column![
        container(header)
            .height(30)
            .padding(iced::Padding {
                top: 0.0,
                right: 6.0,
                bottom: 0.0,
                left: 10.0
            })
            .width(Length::Fill)
            .center_y(30)
            .style(move |_| container::Style {
                background: Some(p.toolbar_bg.into()),
                ..Default::default()
            }),
        line(p.pane_border, false),
        container(body).width(Length::Fill).height(Length::Fill),
    ])
    .width(Length::Fill)
    .height(Length::Fill)
    .padding(1)
    .style(move |_| boxed(Some(p.surface_base), p.pane_border, 1.0, 0.0))
    .into()
}

/// Collapsible-looking group row (24 or 28 high): chevron, optional icon,
/// label and a lighter count.
pub(super) fn group_row<'a>(
    p: Palette,
    height: f32,
    icon_name: Option<&str>,
    label: impl text::IntoFragment<'a>,
    count: Option<String>,
    padding_x: f32,
) -> Element<'a, Message> {
    let mut content = row![icon("i-chev-d", 11.0, p.icon_faint)]
        .spacing(6)
        .align_y(Alignment::Center);
    if let Some(name) = icon_name {
        content = content.push(icon(name, 12.0, p.text_muted));
    }
    content = content.push(
        text(label)
            .size(11.5)
            .font(HEADING_FONT)
            .color(p.text_secondary),
    );
    if let Some(count) = count {
        content = content.push(text(count).size(11.5).color(p.text_faint));
    }
    column![
        container(content)
            .height(height - 1.0)
            .center_y(height - 1.0)
            .padding([0.0, padding_x])
            .width(Length::Fill)
            .style(move |_| container::Style {
                background: Some(p.toolbar_bg.into()),
                ..Default::default()
            }),
        line(p.group_divider, false)
    ]
    .into()
}

/// Uppercase small heading of inspector sections.
pub(super) fn caps<'a>(p: Palette, label: &str) -> Element<'a, Message> {
    text(label.to_uppercase())
        .size(11.5)
        .line_height(text::LineHeight::Absolute(15.0.into()))
        .font(HEADING_FONT)
        .color(p.text_secondary)
        .into()
}

/// Definition-list row (label column and value) with a light divider.
pub(super) fn definition<'a>(
    p: Palette,
    label: impl text::IntoFragment<'a>,
    label_width: f32,
    value: Element<'a, Message>,
) -> Element<'a, Message> {
    column![
        row![
            // Canvas rows: a 16-unit line (12.5 normal) plus 5 above and
            // below, so each row and its rule sit on whole units (27).
            container(
                text(label)
                    .size(12.5)
                    .line_height(text::LineHeight::Absolute(16.0.into()))
                    .color(p.text_muted)
            )
            .width(label_width)
            .padding([5, 10]),
            container(value).width(Length::Fill).padding([5, 10]),
        ]
        .align_y(Alignment::Center),
        line(p.canvas_bg, false)
    ]
    .into()
}

pub(super) fn value<'a>(p: Palette, content: impl text::IntoFragment<'a>) -> Element<'a, Message> {
    text(content)
        .size(12.5)
        .line_height(text::LineHeight::Absolute(16.0.into()))
        .color(p.text_primary)
        .wrapping(text::Wrapping::WordOrGlyph)
        .into()
}

pub(super) fn mono<'a>(
    content: impl text::IntoFragment<'a>,
    size: f32,
    color: Color,
) -> iced::widget::Text<'a> {
    text(content)
        .size(size)
        .font(CODE_FONT)
        .color(color)
        .wrapping(text::Wrapping::None)
}

/// Five rating stars of `size`; `filled` of them in the rating role.
pub(super) fn stars<'a>(p: Palette, filled: usize, size: f32) -> Element<'a, Message> {
    row((0..5).map(|i| {
        icon(
            "i-star-fill",
            size,
            if i < filled { p.rating } else { p.rating_off },
        )
        .into()
    }))
    .spacing(1)
    .into()
}

/// Round initials badge (26 units) of the local profile.
pub(super) fn avatar<'a>(p: Palette, initials: String) -> Element<'a, Message> {
    container(
        text(initials)
            .size(11)
            .font(crate::design::HEADING_FONT)
            .color(p.shell_deep),
    )
    .center_x(26)
    .center_y(26)
    .style(move |_| boxed(Some(p.avatar_bg), Color::TRANSPARENT, 0.0, 13.0))
    .into()
}

/// Rounded tile that holds a language or plugin mark.
pub(super) fn badge(
    background: Color,
    size: f32,
    radius: f32,
    content: Element<'_, Message>,
) -> Element<'_, Message> {
    container(content)
        .center_x(size)
        .center_y(size)
        .style(move |_| boxed(Some(background), Color::TRANSPARENT, 0.0, radius))
        .into()
}

/// Proportional bar of `(share, color)` segments over a track, 8 high.
pub(super) fn stacked<'a>(p: Palette, segments: &[(u16, Color)]) -> Element<'a, Message> {
    let mut bar = row![].height(8).width(Length::Fill);
    let used: u16 = segments.iter().map(|(share, _)| *share).sum();
    let last = segments.len().saturating_sub(1);
    for (index, (share, color)) in segments.iter().enumerate() {
        let color = *color;
        // The track is a rounded capsule: the outer segments round its ends.
        let left = if index == 0 { 4.0 } else { 0.0 };
        let right = if index == last && used >= 1000 {
            4.0
        } else {
            0.0
        };
        bar = bar.push(
            container(Space::new())
                .width(Length::FillPortion((*share).max(1)))
                .height(8)
                .style(move |_| container::Style {
                    background: Some(color.into()),
                    border: Border {
                        radius: iced::border::Radius {
                            top_left: left,
                            top_right: right,
                            bottom_right: right,
                            bottom_left: left,
                        },
                        ..Border::default()
                    },
                    ..Default::default()
                }),
        );
    }
    if used < 1000 && !segments.is_empty() {
        bar = bar.push(Space::new().width(Length::FillPortion(1000 - used)));
    }
    container(bar)
        .width(Length::Fill)
        .height(8)
        .clip(true)
        .style(move |_| boxed(Some(p.group_divider), Color::TRANSPARENT, 0.0, 4.0))
        .into()
}

/// Column-chart grid: five one-unit rules at 0/25/50/75/100 % of `height`,
/// snapped down to whole units (Chromium raster), the top rule one unit
/// above the plot and the baseline on its last row.
fn grid<'a>(p: Palette, height: f32) -> Element<'a, Message> {
    let mut lines = column![].height(height + 1.0).width(Length::Fill);
    let mut previous = 0.0_f32;
    for i in 0..5_u8 {
        let at = (f32::from(i) * height / 4.0).floor();
        if i > 0 {
            lines = lines.push(Space::new().height(at - previous - 1.0));
        }
        previous = at;
        // High contrast: the light grid role would vanish into the page.
        let rule = if is_high_contrast(p) {
            p.pane_border
        } else {
            p.canvas_bg
        };
        lines = lines.push(line(if i == 4 { p.chart_grid } else { rule }, false));
    }
    lines.into()
}

/// Column chart: one rounded bar per value with its label above, over the
/// canvas grid. `max` is the value of the top grid line.
pub(super) fn columns<'a>(
    p: Palette,
    values: &[(String, f32)],
    max: f32,
    height: f32,
    color: Color,
) -> Element<'a, Message> {
    let bars = row(values.iter().map(|(label, value)| {
        let ratio = if max > 0.0 {
            (value / max).clamp(0.0, 1.0)
        } else {
            0.0
        };
        let bar_height = (height * ratio).round();
        let bar = container(Space::new())
            .width(Length::FillPortion(72))
            .height(bar_height.max(0.0))
            .style(move |_| container::Style {
                background: Some(color.into()),
                border: Border {
                    radius: iced::border::Radius {
                        top_left: 7.0_f32.min(bar_height / 2.0),
                        top_right: 7.0_f32.min(bar_height / 2.0),
                        bottom_right: 0.0,
                        bottom_left: 0.0,
                    },
                    ..Default::default()
                },
                ..Default::default()
            });
        container(
            column![
                Space::new().height(Length::Fill),
                text(label.clone())
                    .size(12)
                    .font(HEADING_FONT)
                    .color(p.text_muted)
                    .width(Length::Fill)
                    .align_x(Alignment::Center),
                Space::new().height(6),
                row![
                    Space::new().width(Length::FillPortion(14)),
                    bar,
                    Space::new().width(Length::FillPortion(14))
                ]
            ]
            .height(Length::Fill),
        )
        .width(Length::Fill)
        .height(Length::Fill)
        .into()
    }))
    .height(height + 18.0)
    .width(Length::Fill);
    stack![column![Space::new().height(17), grid(p, height)], bars]
        .width(Length::Fill)
        .height(height + 18.0)
        .into()
}

fn hex(color: Color) -> String {
    let [r, g, b, _] = color.into_rgba8();
    format!("#{r:02X}{g:02X}{b:02X}")
}

/// Line chart with a light area: y labels on a 40-unit gutter, x labels
/// below, the canvas grid behind. The curve is a generated SVG without text.
pub(super) fn line_chart<'a>(
    p: Palette,
    points: &[f32],
    max: f32,
    y_labels: [&'a str; 5],
    x_labels: &[&'a str],
    height: f32,
    color: Color,
) -> Element<'a, Message> {
    let points = points.to_vec();
    let stroke = hex(color);
    // Drawn at the measured pixel size: the rasterizer keeps the viewBox
    // aspect, so a stretched unit viewBox would distort the curve.
    let curve = iced::widget::responsive(move |size| {
        let width = size.width.max(1.0);
        let count = points.len().max(2) - 1;
        #[allow(clippy::cast_precision_loss)]
        let coords: Vec<String> = points
            .iter()
            .enumerate()
            .map(|(i, value)| {
                let x = width * i as f32 / count as f32;
                let y = height.mul_add(-(value / max).clamp(0.0, 1.0), height);
                format!("{x:.2},{y:.2}")
            })
            .collect();
        let svg = format!(
            r#"<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0}" height="{height:.0}" viewBox="0 0 {width:.2} {height:.2}"><polygon points="0,{height:.2} {line} {width:.2},{height:.2}" fill="{stroke}" fill-opacity="0.12"/><polyline points="{line}" fill="none" stroke="{stroke}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/></svg>"#,
            line = coords.join(" "),
        );
        Svg::new(Handle::from_memory(svg.into_bytes()))
            .width(Length::Fill)
            .height(height)
            .into()
    })
    .height(height);
    // Y labels centered on their grid lines (the plot has a 7-unit inset).
    let gutter = column(y_labels.iter().rev().map(|label| {
        text(*label)
            .size(11)
            .font(HEADING_FONT)
            .color(p.text_faint)
            .line_height(text::LineHeight::Absolute(14.into()))
            .width(Length::Fill)
            .align_x(Alignment::End)
            .into()
    }))
    .spacing(height / 4.0 - 14.0)
    .padding(iced::Padding {
        right: 8.0,
        ..iced::Padding::ZERO
    })
    .width(40)
    .height(height + 14.0);
    // X labels centered under their points.
    let x_labels: Vec<&'a str> = x_labels.to_vec();
    // Canvas: the plot keeps 10 units free on the right; each label is
    // centered on its point (20-unit slots, text may overhang them).
    let x_axis = iced::widget::responsive(move |size| {
        let plot = (size.width - 50.0).max(1.0);
        #[allow(clippy::cast_precision_loss)]
        let step = plot / (x_labels.len().max(2) - 1) as f32;
        row(x_labels.iter().map(|label| {
            text(*label)
                .size(11)
                .font(HEADING_FONT)
                .color(p.text_faint)
                .width(20)
                .wrapping(text::Wrapping::None)
                .align_x(Alignment::Center)
                .into()
        }))
        .spacing((step - 20.0).max(0.0))
        .padding(iced::Padding {
            left: 30.0,
            ..iced::Padding::ZERO
        })
        .into()
    })
    .height(19);
    // Canvas: the axis strip is 26 units below the plot, labels 6 down;
    // the plot's 7-unit bottom inset is part of it.
    column![
        row![
            gutter,
            // The whole-unit grid reaches one unit below the plot; the
            // overhang does not count in the layout.
            container(stack![container(grid(p, height)).height(height), curve])
                .padding([7, 0])
                .width(Length::Fill)
        ]
        .padding(iced::Padding {
            right: 10.0,
            ..iced::Padding::ZERO
        }),
        x_axis,
    ]
    .into()
}

/// Leaf widget that draws a dashed rounded-corner rectangle along its bounds.
struct Dashed {
    color: Color,
}

impl<M> Widget<M, Theme, iced::Renderer> for Dashed {
    fn size(&self) -> Size<Length> {
        Size::new(Length::Fill, Length::Fill)
    }
    fn layout(
        &mut self,
        _tree: &mut Tree,
        _renderer: &iced::Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        layout::Node::new(limits.max())
    }
    fn draw(
        &self,
        _tree: &Tree,
        renderer: &mut iced::Renderer,
        _theme: &Theme,
        _style: &renderer::Style,
        layout: Layout<'_>,
        _cursor: mouse::Cursor,
        _viewport: &Rectangle,
    ) {
        use iced::advanced::Renderer as _;
        let b = layout.bounds();
        // Canvas raster (Chromium, 1-unit dashed border with radius 6): dashes
        // of about 2.5 units spread evenly between points 5 units in from each
        // corner, and a faint quarter arc at each corner.
        let color = self.color;
        let mut quad = |x: f32, y: f32, width: f32, height: f32, alpha: f32| {
            renderer.fill_quad(
                renderer::Quad {
                    bounds: Rectangle {
                        x,
                        y,
                        width,
                        height,
                    },
                    ..Default::default()
                },
                color.scale_alpha(alpha),
            );
        };
        let dash = 2.5_f32;
        let spread = |span: f32| -> (f32, f32) {
            // Dash count nearest to a 3-unit gap, then the exact pitch.
            let count = ((span + 3.0) / (dash + 3.0)).round().max(2.0);
            (count, (span - dash) / (count - 1.0))
        };
        let (count, pitch) = spread(b.width - 10.0);
        for k in (0..2048_u16).map(f32::from).take_while(|k| *k < count) {
            let x = pitch.mul_add(k, b.x + 5.0);
            quad(x, b.y, dash, 1.0, 1.0);
            quad(x, b.y + b.height - 1.0, dash, 1.0, 1.0);
        }
        let (count, pitch) = spread(b.height - 10.0);
        for k in (0..2048_u16).map(f32::from).take_while(|k| *k < count) {
            let y = pitch.mul_add(k, b.y + 5.0);
            quad(b.x, y, 1.0, dash, 1.0);
            quad(b.x + b.width - 1.0, y, 1.0, dash, 1.0);
        }
        // Corners: the 6-unit arc, drawn faint as Chromium antialiases it.
        for (dx, dy) in [(1.0_f32, 2.0_f32), (2.0, 1.0)] {
            for (x, y) in [
                (b.x + dx, b.y + dy),
                (b.x + b.width - 1.0 - dx, b.y + dy),
                (b.x + dx, b.y + b.height - 1.0 - dy),
                (b.x + b.width - 1.0 - dx, b.y + b.height - 1.0 - dy),
            ] {
                quad(x, y, 1.0, 1.0, 0.35);
            }
        }
    }
}

/// `content` inside a dashed outline over `background` (drop zone, clone card).
pub(super) fn dashed(
    background: Color,
    color: Color,
    content: Element<'_, Message>,
) -> Element<'_, Message> {
    stack![
        container(content)
            .width(Length::Fill)
            .height(Length::Fill)
            .style(move |_| boxed(Some(background), Color::TRANSPARENT, 0.0, 6.0)),
        Element::new(Dashed { color }),
    ]
    .into()
}

/// Whether `p` is the high-contrast palette. The generated palette has no
/// equality; its page and text roles are unique among the three themes.
pub(super) fn is_high_contrast(p: Palette) -> bool {
    let hc = crate::tokens::HC;
    p.surface_base == hc.surface_base && p.text_primary == hc.text_primary
}

/// Muted ink of an unavailable control on the page: the muted text role,
/// mixed half way into the page in high contrast (token `unavailable_text`).
pub(super) const fn unavailable_text(p: Palette) -> Color {
    p.unavailable_text
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn canvas_icons_are_sorted_well_formed_and_without_text() {
        for pair in ICONS.windows(2) {
            assert!(pair[0].0 < pair[1].0, "{} before {}", pair[0].0, pair[1].0);
        }
        for (name, svg, mono) in ICONS {
            assert!(svg.starts_with("<svg") && svg.ends_with("</svg>"), "{name}");
            assert!(!svg.contains("<text"), "{name}");
            assert!(!svg.contains("currentColor"), "{name}");
            assert_eq!(svg.matches('<').count(), svg.matches('>').count(), "{name}");
            if mono {
                assert!(name.starts_with("i-"), "{name}");
            }
        }
        for name in [
            "i-search",
            "i-f-rust",
            "i-p-rust",
            "i-t-palette",
            "i-star-fill",
        ] {
            assert!(has_icon(name), "{name}");
        }
    }
}
