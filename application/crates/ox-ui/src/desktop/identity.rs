//! Supplied identity, embedded so the executable never depends on `.local/assets`.
use iced::widget::svg::{Handle, Svg};
use std::sync::OnceLock;

pub(super) fn signature(high_contrast: bool) -> Svg<'static> {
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
    Svg::new(handle).width(128).height(40)
}
