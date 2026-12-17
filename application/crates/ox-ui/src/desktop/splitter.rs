//! Sidebar handle; drag lifetime is owned by Desktop's global event subscription.
use super::Message;
use iced::advanced::{Widget, layout, mouse, renderer, widget::Tree};
use iced::{Color, Element, Length, Rectangle, Size, Theme};
struct Splitter {
    /// Decorative separator color while idle.
    rest: Color,
    /// Interaction color while hovered or dragged.
    color: Color,
    width: f32,
    draggable: bool,
    active: bool,
}
impl Widget<Message, Theme, iced::Renderer> for Splitter {
    fn size(&self) -> Size<Length> {
        Size::new(Length::Fixed(self.width), Length::Fill)
    }
    fn layout(
        &mut self,
        _: &mut Tree,
        _: &iced::Renderer,
        limits: &layout::Limits,
    ) -> layout::Node {
        layout::Node::new(limits.resolve(self.width, Length::Fill, Size::ZERO))
    }
    fn update(
        &mut self,
        _: &mut Tree,
        event: &iced::Event,
        layout: iced::advanced::Layout<'_>,
        cursor: mouse::Cursor,
        _: &iced::Renderer,
        _: &mut dyn iced::advanced::Clipboard,
        shell: &mut iced::advanced::Shell<'_, Message>,
        _: &Rectangle,
    ) {
        if self.draggable
            && matches!(
                event,
                iced::Event::Mouse(mouse::Event::ButtonPressed(mouse::Button::Left))
            )
            && cursor.is_over(layout.bounds())
        {
            shell.publish(Message::SidebarStart(
                cursor.position().map_or(0.0, |p| p.x - layout.bounds().x),
            ));
            shell.capture_event();
        }
    }
    fn draw(
        &self,
        _: &Tree,
        renderer: &mut iced::Renderer,
        _: &Theme,
        _: &renderer::Style,
        layout: iced::advanced::Layout<'_>,
        cursor: mouse::Cursor,
        _: &Rectangle,
    ) {
        use iced::advanced::Renderer as _;
        let b = layout.bounds();
        let engaged = self.draggable && (self.active || cursor.is_over(b));
        let width = if engaged { 4.0 } else { 1.0 };
        renderer.fill_quad(
            renderer::Quad {
                bounds: Rectangle {
                    x: b.x + (b.width - width) / 2.0,
                    y: b.y,
                    width,
                    height: b.height,
                },
                ..Default::default()
            },
            if engaged { self.color } else { self.rest },
        );
    }
    fn mouse_interaction(
        &self,
        _: &Tree,
        layout: iced::advanced::Layout<'_>,
        cursor: mouse::Cursor,
        _: &Rectangle,
        _: &iced::Renderer,
    ) -> mouse::Interaction {
        if self.draggable && (self.active || cursor.is_over(layout.bounds())) {
            mouse::Interaction::ResizingHorizontally
        } else {
            mouse::Interaction::None
        }
    }
}
pub(super) fn divider<'a>(
    rest: Color,
    color: Color,
    openness: f32,
    draggable: bool,
    active: bool,
) -> Element<'a, Message> {
    Element::new(Splitter {
        rest,
        color,
        width: openness.mul_add(5.0, 1.0),
        draggable,
        active,
    })
}
