//! Supplied identity, embedded so the executable never depends on `.local/assets`.
use iced::widget::svg::{Handle, Svg};
use std::sync::OnceLock;

/// The signature at a canvas size (58×18 title bar, 64×20 start header).
pub(super) fn signature_sized(high_contrast: bool, width: f32, height: f32) -> Svg<'static> {
    static COLOR: OnceLock<Handle> = OnceLock::new();
    static WHITE: OnceLock<Handle> = OnceLock::new();
    let handle = if high_contrast {
        WHITE
            .get_or_init(|| {
                Handle::from_memory(
                    include_bytes!("../../assets/identity/logo-branco.svg").as_slice(),
                )
            })
            .clone()
    } else {
        COLOR
            .get_or_init(|| {
                Handle::from_memory(
                    include_bytes!("../../assets/identity/logo-escuro.svg").as_slice(),
                )
            })
            .clone()
    };
    Svg::new(handle).width(width).height(height)
}
