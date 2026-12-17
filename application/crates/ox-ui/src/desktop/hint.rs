//! Transient control labels rendered without changing the control geometry.
use super::Message;
use crate::{design, tokens::Palette};
use iced::advanced::{
    Clipboard, Layout, Shell, Widget, layout, mouse, overlay, renderer,
    widget::{Operation, Tree, tree},
};
use iced::widget::{container, text};
use iced::{Element, Event, Length, Point, Rectangle, Size, Theme, Vector, keyboard, window};

#[derive(Clone, Copy)]
pub(super) enum Position {
    Below,
    Right,
}

#[derive(Clone, Copy)]
pub(super) enum Activation {
    Hover,
    HoverOrFocus(bool),
    #[expect(
        dead_code,
        reason = "kept from the earlier redesign (pre-existing edit); no current hint is focus-only"
    )]
    Focus(bool),
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Trigger {
    Pointer,
    Keyboard,
}

struct State {
    focused: bool,
    visible: Option<Trigger>,
}

struct Hint<'a> {
    content: Element<'a, Message>,
    label: Element<'a, Message>,
    position: Position,
    focused: bool,
    hover: bool,
}

#[expect(
    clippy::large_types_passed_by_value,
    reason = "the label style closure owns its copy of the palette"
)]
pub(super) fn show<'a>(
    content: impl Into<Element<'a, Message>>,
    label: &'a str,
    palette: Palette,
    position: Position,
    activation: Activation,
) -> Element<'a, Message> {
    Element::new(Hint {
        content: content.into(),
        label: container(text(label).size(13))
            .padding(8)
            .style(move |_| {
                design::panel(
                    palette.surface_base,
                    palette.text_primary,
                    palette.border_interactive,
                )
            })
            .into(),
        position,
        focused: matches!(
            activation,
            Activation::Focus(true) | Activation::HoverOrFocus(true)
        ),
        hover: !matches!(activation, Activation::Focus(_)),
    })
}
impl Widget<Message, Theme, iced::Renderer> for Hint<'_> {
    fn size(&self) -> Size<Length> {
        self.content.as_widget().size()
    }
    fn children(&self) -> Vec<Tree> {
        vec![Tree::new(&self.content), Tree::new(&self.label)]
    }
    fn tag(&self) -> tree::Tag {
        tree::Tag::of::<State>()
    }
    fn state(&self) -> tree::State {
        tree::State::new(State {
            focused: self.focused,
            visible: None,
        })
    }
    fn diff(&self, tree: &mut Tree) {
        let state = tree.state.downcast_mut::<State>();
        if state.focused != self.focused {
            state.focused = self.focused;
            if self.focused {
                state.visible = Some(Trigger::Keyboard);
            } else if state.visible == Some(Trigger::Keyboard) {
                state.visible = None;
            }
        }
        tree.diff_children(&[&self.content, &self.label]);
    }
    fn layout(
        &mut self,
        tree: &mut Tree,
        renderer: &iced::Renderer,
        layout: &layout::Limits,
    ) -> layout::Node {
        self.content
            .as_widget_mut()
            .layout(&mut tree.children[0], renderer, layout)
    }
    fn operate(
        &mut self,
        tree: &mut Tree,
        layout: Layout<'_>,
        renderer: &iced::Renderer,
        operation: &mut dyn Operation,
    ) {
        self.content
            .as_widget_mut()
            .operate(&mut tree.children[0], layout, renderer, operation);
    }
    fn update(
        &mut self,
        tree: &mut Tree,
        event: &iced::Event,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        renderer: &iced::Renderer,
        clipboard: &mut dyn Clipboard,
        shell: &mut Shell<'_, Message>,
        viewport: &Rectangle,
    ) {
        let state = tree.state.downcast_mut::<State>();
        let over_control = || {
            layout
                .bounds()
                .intersection(viewport)
                .is_some_and(|bounds| cursor.is_over(bounds))
        };
        let visible = match event {
            Event::Mouse(mouse::Event::CursorEntered | mouse::Event::CursorMoved { .. }) => {
                (self.hover && over_control()).then_some(Trigger::Pointer)
            }
            Event::Mouse(
                mouse::Event::CursorLeft
                | mouse::Event::ButtonPressed(_)
                | mouse::Event::WheelScrolled { .. },
            )
            | Event::Window(window::Event::Unfocused)
            | Event::Keyboard(keyboard::Event::KeyPressed { .. })
            | Event::Touch(_) => None,
            Event::Window(window::Event::RedrawRequested(_))
                if state.visible == Some(Trigger::Pointer) && !over_control() =>
            {
                None
            }
            _ => state.visible,
        };
        if visible.is_some() != state.visible.is_some() {
            shell.invalidate_layout();
            shell.request_redraw();
        }
        state.visible = visible;
        self.content.as_widget_mut().update(
            &mut tree.children[0],
            event,
            layout,
            cursor,
            renderer,
            clipboard,
            shell,
            viewport,
        );
    }
    fn draw(
        &self,
        tree: &Tree,
        renderer: &mut iced::Renderer,
        theme: &Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
    ) {
        self.content.as_widget().draw(
            &tree.children[0],
            renderer,
            theme,
            style,
            layout,
            cursor,
            viewport,
        );
    }
    fn mouse_interaction(
        &self,
        tree: &Tree,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
        viewport: &Rectangle,
        renderer: &iced::Renderer,
    ) -> mouse::Interaction {
        self.content.as_widget().mouse_interaction(
            &tree.children[0],
            layout,
            cursor,
            viewport,
            renderer,
        )
    }
    fn overlay<'a>(
        &'a mut self,
        tree: &'a mut Tree,
        layout: Layout<'a>,
        renderer: &iced::Renderer,
        viewport: &Rectangle,
        translation: Vector,
    ) -> Option<overlay::Element<'a, Message, Theme, iced::Renderer>> {
        let anchor = layout.bounds() + translation;
        if tree.state.downcast_ref::<State>().visible.is_some() && anchor.intersects(viewport) {
            Some(overlay::Element::new(Box::new(Label {
                content: &mut self.label,
                tree: &mut tree.children[1],
                anchor,
                position: self.position,
            })))
        } else {
            self.content.as_widget_mut().overlay(
                &mut tree.children[0],
                layout,
                renderer,
                viewport,
                translation,
            )
        }
    }
}
struct Label<'a, 'b> {
    content: &'a mut Element<'b, Message>,
    tree: &'a mut Tree,
    anchor: Rectangle,
    position: Position,
}
impl overlay::Overlay<Message, Theme, iced::Renderer> for Label<'_, '_> {
    fn layout(&mut self, renderer: &iced::Renderer, bounds: Size) -> layout::Node {
        let node = self.content.as_widget_mut().layout(
            self.tree,
            renderer,
            &layout::Limits::new(Size::ZERO, bounds),
        );
        let size = node.size();
        let anchor = self.anchor;
        let (x, y) = match self.position {
            Position::Below => (anchor.x, anchor.y + anchor.height + 6.0),
            Position::Right => (
                anchor.x + anchor.width + 6.0,
                anchor.center_y() - size.height / 2.0,
            ),
        };
        let x = x.clamp(4.0, (bounds.width - size.width - 4.0).max(4.0));
        let y = y.clamp(4.0, (bounds.height - size.height - 4.0).max(4.0));
        node.move_to(Point::new(x, y))
    }
    fn draw(
        &self,
        renderer: &mut iced::Renderer,
        theme: &Theme,
        style: &renderer::Style,
        layout: Layout<'_>,
        cursor: mouse::Cursor,
    ) {
        self.content.as_widget().draw(
            self.tree,
            renderer,
            theme,
            style,
            layout,
            cursor,
            &Rectangle::with_size(Size::new(f32::MAX, f32::MAX)),
        );
    }
}
