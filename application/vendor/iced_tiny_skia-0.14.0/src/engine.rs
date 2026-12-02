use crate::Primitive;
use crate::core::renderer::Quad;
use crate::core::{Background, Color, Gradient, Rectangle, Size, Transformation, Vector};
use crate::graphics::{Image, Text};
use crate::text;

#[derive(Debug)]
pub struct Engine {
    text_pipeline: text::Pipeline,
    clip_state: ClipState,
    future_clears: Vec<Rectangle>,
    future_output_exclusions: Vec<tiny_skia::IntRect>,
    #[cfg(test)]
    pub(crate) fills_skipped: usize,
    #[cfg(test)]
    pub(crate) integral_aa_fills: usize,
    #[cfg(test)]
    pub(crate) opaque_rect_fills: usize,

    #[cfg(feature = "image")]
    pub(crate) raster_pipeline: crate::raster::Pipeline,
    #[cfg(feature = "svg")]
    pub(crate) vector_pipeline: crate::vector::Pipeline,
}

impl Engine {
    pub fn new() -> Self {
        Self {
            text_pipeline: text::Pipeline::new(),
            clip_state: ClipState::default(),
            future_clears: Vec::new(),
            future_output_exclusions: Vec::new(),
            #[cfg(test)]
            fills_skipped: 0,
            #[cfg(test)]
            integral_aa_fills: 0,
            #[cfg(test)]
            opaque_rect_fills: 0,
            #[cfg(feature = "image")]
            raster_pipeline: crate::raster::Pipeline::new(),
            #[cfg(feature = "svg")]
            vector_pipeline: crate::vector::Pipeline::new(),
        }
    }

    // The caller owns the mask. Reset at every draw, including resize/reuse.
    pub fn begin_clip_frame(&mut self, mask: &mut tiny_skia::Mask) {
        mask.clear();
        self.clip_state = ClipState::default();
    }

    pub fn adjust_clip_mask(&mut self, mask: &mut tiny_skia::Mask, bounds: Rectangle) {
        self.clip_state.adjust(mask, bounds);
    }

    pub fn set_future_clears(&mut self, clears: Vec<Rectangle>) {
        self.future_output_exclusions = clears
            .iter()
            .filter_map(|r| {
                tiny_skia::IntRect::from_xywh(
                    r.x as i32,
                    r.y as i32,
                    r.width as u32,
                    r.height as u32,
                )
            })
            .collect();
        self.future_clears = clears;
    }

    fn fill_is_discarded(
        &self,
        path: &tiny_skia::Path,
        transform: tiny_skia::Transform,
        mask: Option<&tiny_skia::Mask>,
        clip: Rectangle,
        width: u32,
        height: u32,
    ) -> bool {
        if self.future_clears.is_empty() {
            return false;
        }
        let masked = match mask {
            Some(mask) => match binary_rect_support(mask, clip) {
                Some(support) => {
                    if covered_by(&[support], &self.future_clears) {
                        return true;
                    }
                    Some(support)
                }
                None => return false,
            },
            None => None,
        };
        let Some(physical) = path.clone().transform(transform) else {
            return false;
        };
        let bounds = physical.bounds();
        let left = (bounds.left().floor() - 2.0).max(0.0).min(width as f32);
        let top = (bounds.top().floor() - 2.0).max(0.0).min(height as f32);
        let right = (bounds.right().ceil() + 2.0).max(0.0).min(width as f32);
        let bottom = (bounds.bottom().ceil() + 2.0).max(0.0).min(height as f32);
        if ![left, top, right, bottom].into_iter().all(f32::is_finite)
            || left >= right
            || top >= bottom
        {
            return false;
        }
        let mut footprint = Rectangle {
            x: left,
            y: top,
            width: right - left,
            height: bottom - top,
        };
        if let Some(masked) = masked {
            let Some(intersection) = footprint.intersection(&masked) else {
                return false;
            };
            footprint = intersection;
        }
        covered_by(&[footprint], &self.future_clears)
    }

    pub fn draw_quad(
        &mut self,
        quad: &Quad,
        background: &Background,
        transformation: Transformation,
        pixels: &mut tiny_skia::PixmapMut<'_>,
        clip_mask: &mut tiny_skia::Mask,
        clip_bounds: Rectangle,
    ) {
        let physical_bounds = quad.bounds * transformation;

        if !clip_bounds.intersects(&physical_bounds) {
            return;
        }

        let clip_mask = (!physical_bounds.is_within(&clip_bounds)).then_some(clip_mask as &_);

        let transform = into_transform(transformation);

        // Make sure the border radius is not larger than the bounds
        let border_width = quad
            .border
            .width
            .min(quad.bounds.width / 2.0)
            .min(quad.bounds.height / 2.0);

        let mut fill_border_radius = <[f32; 4]>::from(quad.border.radius);

        for radius in &mut fill_border_radius {
            *radius = (*radius)
                .min(quad.bounds.width / 2.0)
                .min(quad.bounds.height / 2.0);
        }

        let path = rounded_rectangle(quad.bounds, fill_border_radius);

        let shadow = quad.shadow;

        if shadow.color.a > 0.0 {
            let shadow_bounds = Rectangle {
                x: quad.bounds.x + shadow.offset.x - shadow.blur_radius,
                y: quad.bounds.y + shadow.offset.y - shadow.blur_radius,
                width: quad.bounds.width + shadow.blur_radius * 2.0,
                height: quad.bounds.height + shadow.blur_radius * 2.0,
            } * transformation;

            let radii = fill_border_radius
                .into_iter()
                .map(|radius| radius * transformation.scale_factor())
                .collect::<Vec<_>>();
            let (x, y, width, height) = (
                shadow_bounds.x as u32,
                shadow_bounds.y as u32,
                shadow_bounds.width as u32,
                shadow_bounds.height as u32,
            );
            let half_width = physical_bounds.width / 2.0;
            let half_height = physical_bounds.height / 2.0;

            let colors = (y..y + height)
                .flat_map(|y| (x..x + width).map(move |x| (x as f32, y as f32)))
                .filter_map(|(x, y)| {
                    tiny_skia::Size::from_wh(half_width, half_height).map(|size| {
                        let shadow_distance = rounded_box_sdf(
                            Vector::new(
                                x - physical_bounds.position().x
                                    - (shadow.offset.x * transformation.scale_factor())
                                    - half_width,
                                y - physical_bounds.position().y
                                    - (shadow.offset.y * transformation.scale_factor())
                                    - half_height,
                            ),
                            size,
                            &radii,
                        )
                        .max(0.0);
                        let shadow_alpha = 1.0
                            - smoothstep(
                                -shadow.blur_radius * transformation.scale_factor(),
                                shadow.blur_radius * transformation.scale_factor(),
                                shadow_distance,
                            );

                        let mut color = into_color(shadow.color);
                        color.apply_opacity(shadow_alpha);

                        color.to_color_u8().premultiply()
                    })
                })
                .collect();

            if let Some(pixmap) = tiny_skia::IntSize::from_wh(width, height)
                .and_then(|size| tiny_skia::Pixmap::from_vec(bytemuck::cast_vec(colors), size))
            {
                pixels.draw_pixmap(
                    x as i32,
                    y as i32,
                    pixmap.as_ref(),
                    &tiny_skia::PixmapPaint::default(),
                    tiny_skia::Transform::default(),
                    None,
                );
            }
        }

        let mut paint = tiny_skia::Paint {
            shader: match background {
                Background::Color(color) => tiny_skia::Shader::SolidColor(into_color(*color)),
                Background::Gradient(Gradient::Linear(linear)) => {
                    let (start, end) = linear.angle.to_distance(&quad.bounds);

                    let stops: Vec<tiny_skia::GradientStop> = linear
                        .stops
                        .into_iter()
                        .flatten()
                        .map(|stop| {
                            tiny_skia::GradientStop::new(
                                stop.offset,
                                tiny_skia::Color::from_rgba(
                                    stop.color.b,
                                    stop.color.g,
                                    stop.color.r,
                                    stop.color.a,
                                )
                                .expect("Create color"),
                            )
                        })
                        .collect();

                    tiny_skia::LinearGradient::new(
                        tiny_skia::Point {
                            x: start.x,
                            y: start.y,
                        },
                        tiny_skia::Point { x: end.x, y: end.y },
                        if stops.is_empty() {
                            vec![tiny_skia::GradientStop::new(0.0, tiny_skia::Color::BLACK)]
                        } else {
                            stops
                        },
                        tiny_skia::SpreadMode::Pad,
                        tiny_skia::Transform::identity(),
                    )
                    .expect("Create linear gradient")
                }
            },
            anti_alias: true,
            ..tiny_skia::Paint::default()
        };
        // Preserve path/paint validation and the original mask pipeline. Only
        // omit a whole fill whose every possible output pixel will be replaced
        // by an original later Source clear. Border and shadow stay unchanged.
        let discarded = matches!(background,Background::Color(color) if color.a==0.0)
            || self.fill_is_discarded(
                &path,
                transform,
                clip_mask,
                clip_bounds,
                pixels.width(),
                pixels.height(),
            );
        #[cfg(test)]
        if discarded {
            self.fills_skipped += 1;
        }
        if !discarded {
            // Only a solid axis-aligned rectangle with exact physical integer
            // edges has full coverage on every output pixel. Keep the original
            // mask, shader, blend mode and future-output omission pipeline.
            if matches!(background, Background::Color(_))
                && fill_border_radius.into_iter().all(|r| r == 0.0)
                && clip_mask.is_some()
                && [physical_bounds.x, physical_bounds.y,
                    physical_bounds.x + physical_bounds.width,
                    physical_bounds.y + physical_bounds.height]
                    .into_iter().all(|v| v.is_finite() && v.fract() == 0.0)
                && quad_fill_has_integral_edges(&path, transform)
            {
                paint.anti_alias = false;
                #[cfg(test)]
                { self.integral_aa_fills += 1; }
            }
            let output_clip = clip_mask
                .and_then(|mask| binary_rect_support(mask, clip_bounds))
                .and_then(|s| {
                    let left = (s.x - 2.0).max(0.0);
                    let top = (s.y - 2.0).max(0.0);
                    tiny_skia::IntRect::from_xywh(
                        left as i32,
                        top as i32,
                        (s.x + s.width + 2.0 - left) as u32,
                        (s.y + s.height + 2.0 - top) as u32,
                    )
                });
            // An opaque constant LP source is independent of the destination.
            // Only replace a mask proven to be the current engine-generated
            // binary rectangle, including a full byte check at this use site.
            let opaque_path = if !paint.anti_alias
                && !paint.force_hq_pipeline
                && matches!(background, Background::Color(color) if color.a == 1.0)
            {
                clip_mask.and_then(|mask| self.opaque_quad_path(&path, &paint, transform, mask, clip_bounds))
            } else { None };
            if let Some(opaque_path) = opaque_path {
                pixels.fill_path_clipped_omitting(
                    &opaque_path, &paint, tiny_skia::FillRule::EvenOdd,
                    tiny_skia::Transform::identity(), None,
                    &self.future_output_exclusions, None,
                );
                #[cfg(test)]
                { self.opaque_rect_fills += 1; }
            } else {
                pixels.fill_path_clipped_omitting(
                    &path, &paint, tiny_skia::FillRule::EvenOdd,
                    transform, clip_mask, &self.future_output_exclusions, output_clip,
                );
            }
        }

        if border_width > 0.0 {
            // Border path is offset by half the border width
            let border_bounds = Rectangle {
                x: quad.bounds.x + border_width / 2.0,
                y: quad.bounds.y + border_width / 2.0,
                width: quad.bounds.width - border_width,
                height: quad.bounds.height - border_width,
            };

            // Make sure the border radius is correct
            let mut border_radius = <[f32; 4]>::from(quad.border.radius);
            let mut is_simple_border = true;

            for radius in &mut border_radius {
                *radius = if *radius == 0.0 {
                    // Path should handle this fine
                    0.0
                } else if *radius > border_width / 2.0 {
                    *radius - border_width / 2.0
                } else {
                    is_simple_border = false;
                    0.0
                }
                .min(border_bounds.width / 2.0)
                .min(border_bounds.height / 2.0);
            }

            // Stroking a path works well in this case
            if is_simple_border {
                let border_path = rounded_rectangle(border_bounds, border_radius);

                pixels.stroke_path(
                    &border_path,
                    &tiny_skia::Paint {
                        shader: tiny_skia::Shader::SolidColor(into_color(quad.border.color)),
                        anti_alias: true,
                        ..tiny_skia::Paint::default()
                    },
                    &tiny_skia::Stroke {
                        width: border_width,
                        ..tiny_skia::Stroke::default()
                    },
                    transform,
                    clip_mask,
                );
            } else {
                // Draw corners that have too small border radii as having no border radius,
                // but mask them with the rounded rectangle with the correct border radius.
                let mut temp_pixmap =
                    tiny_skia::Pixmap::new(quad.bounds.width as u32, quad.bounds.height as u32)
                        .unwrap();

                let mut quad_mask =
                    tiny_skia::Mask::new(quad.bounds.width as u32, quad.bounds.height as u32)
                        .unwrap();

                let zero_bounds = Rectangle {
                    x: 0.0,
                    y: 0.0,
                    width: quad.bounds.width,
                    height: quad.bounds.height,
                };
                let path = rounded_rectangle(zero_bounds, fill_border_radius);

                quad_mask.fill_path(&path, tiny_skia::FillRule::EvenOdd, true, transform);
                let path_bounds = Rectangle {
                    x: border_width / 2.0,
                    y: border_width / 2.0,
                    width: quad.bounds.width - border_width,
                    height: quad.bounds.height - border_width,
                };

                let border_radius_path = rounded_rectangle(path_bounds, border_radius);

                temp_pixmap.stroke_path(
                    &border_radius_path,
                    &tiny_skia::Paint {
                        shader: tiny_skia::Shader::SolidColor(into_color(quad.border.color)),
                        anti_alias: true,
                        ..tiny_skia::Paint::default()
                    },
                    &tiny_skia::Stroke {
                        width: border_width,
                        ..tiny_skia::Stroke::default()
                    },
                    transform,
                    Some(&quad_mask),
                );

                pixels.draw_pixmap(
                    quad.bounds.x as i32,
                    quad.bounds.y as i32,
                    temp_pixmap.as_ref(),
                    &tiny_skia::PixmapPaint::default(),
                    transform,
                    clip_mask,
                );
            }
        }
    }

    // The caller additionally proves solid Color alpha=1 and default LP paint.
    // Identity/provenance alone does not prove bytes after mutable access: scan
    // the entire mask on every use, including its zero exterior.
    pub(crate) fn opaque_quad_path(
        &self, path: &tiny_skia::Path, paint: &tiny_skia::Paint<'_>, transform: tiny_skia::Transform,
        mask: &tiny_skia::Mask, clip: Rectangle,
    ) -> Option<tiny_skia::Path> {
        if paint.anti_alias || paint.force_hq_pipeline
            || !matches!(&paint.shader, tiny_skia::Shader::SolidColor(color) if color.alpha() == 1.0)
            || self.clip_state.bounds != Some(clip)
            || self.clip_state.mask_identity != Some((mask.data().as_ptr() as usize, mask.width(), mask.height()))
            || !quad_fill_has_integral_edges(path, transform)
        { return None; }
        let support = binary_rect_support(mask, clip)?;
        let left = support.x as usize;
        let top = support.y as usize;
        let right = (support.x + support.width) as usize;
        let bottom = (support.y + support.height) as usize;
        let width = mask.width() as usize;
        if right > width || bottom > mask.height() as usize { return None; }
        for (y, row) in mask.data().chunks_exact(width).enumerate() {
            if y >= top && y < bottom {
                if !row[..left].iter().all(|v| *v == 0)
                    || !row[left..right].iter().all(|v| *v == 255)
                    || !row[right..].iter().all(|v| *v == 0)
                { return None; }
            } else if !row.iter().all(|v| *v == 0) { return None; }
        }
        let physical = path.clone().transform(transform)?;
        let b = physical.bounds();
        let shape = Rectangle { x: b.left(), y: b.top(), width: b.width(), height: b.height() };
        let clipped = shape.intersection(&support)?;
        let rect = tiny_skia::Rect::from_xywh(clipped.x, clipped.y, clipped.width, clipped.height)?;
        Some(tiny_skia::PathBuilder::from_rect(rect))
    }

    #[cfg(test)]
    pub(crate) fn draw_quad_d13_reference(
        &mut self,
        quad: &Quad,
        background: &Background,
        transformation: Transformation,
        pixels: &mut tiny_skia::PixmapMut<'_>,
        clip_mask: &mut tiny_skia::Mask,
        clip_bounds: Rectangle,
    ) {
        let physical_bounds = quad.bounds * transformation;

        if !clip_bounds.intersects(&physical_bounds) {
            return;
        }

        let clip_mask = (!physical_bounds.is_within(&clip_bounds)).then_some(clip_mask as &_);

        let transform = into_transform(transformation);

        // Make sure the border radius is not larger than the bounds
        let border_width = quad
            .border
            .width
            .min(quad.bounds.width / 2.0)
            .min(quad.bounds.height / 2.0);

        let mut fill_border_radius = <[f32; 4]>::from(quad.border.radius);

        for radius in &mut fill_border_radius {
            *radius = (*radius)
                .min(quad.bounds.width / 2.0)
                .min(quad.bounds.height / 2.0);
        }

        let path = rounded_rectangle(quad.bounds, fill_border_radius);

        let shadow = quad.shadow;

        if shadow.color.a > 0.0 {
            let shadow_bounds = Rectangle {
                x: quad.bounds.x + shadow.offset.x - shadow.blur_radius,
                y: quad.bounds.y + shadow.offset.y - shadow.blur_radius,
                width: quad.bounds.width + shadow.blur_radius * 2.0,
                height: quad.bounds.height + shadow.blur_radius * 2.0,
            } * transformation;

            let radii = fill_border_radius
                .into_iter()
                .map(|radius| radius * transformation.scale_factor())
                .collect::<Vec<_>>();
            let (x, y, width, height) = (
                shadow_bounds.x as u32,
                shadow_bounds.y as u32,
                shadow_bounds.width as u32,
                shadow_bounds.height as u32,
            );
            let half_width = physical_bounds.width / 2.0;
            let half_height = physical_bounds.height / 2.0;

            let colors = (y..y + height)
                .flat_map(|y| (x..x + width).map(move |x| (x as f32, y as f32)))
                .filter_map(|(x, y)| {
                    tiny_skia::Size::from_wh(half_width, half_height).map(|size| {
                        let shadow_distance = rounded_box_sdf(
                            Vector::new(
                                x - physical_bounds.position().x
                                    - (shadow.offset.x * transformation.scale_factor())
                                    - half_width,
                                y - physical_bounds.position().y
                                    - (shadow.offset.y * transformation.scale_factor())
                                    - half_height,
                            ),
                            size,
                            &radii,
                        )
                        .max(0.0);
                        let shadow_alpha = 1.0
                            - smoothstep(
                                -shadow.blur_radius * transformation.scale_factor(),
                                shadow.blur_radius * transformation.scale_factor(),
                                shadow_distance,
                            );

                        let mut color = into_color(shadow.color);
                        color.apply_opacity(shadow_alpha);

                        color.to_color_u8().premultiply()
                    })
                })
                .collect();

            if let Some(pixmap) = tiny_skia::IntSize::from_wh(width, height)
                .and_then(|size| tiny_skia::Pixmap::from_vec(bytemuck::cast_vec(colors), size))
            {
                pixels.draw_pixmap(
                    x as i32,
                    y as i32,
                    pixmap.as_ref(),
                    &tiny_skia::PixmapPaint::default(),
                    tiny_skia::Transform::default(),
                    None,
                );
            }
        }

        let mut paint = tiny_skia::Paint {
            shader: match background {
                Background::Color(color) => tiny_skia::Shader::SolidColor(into_color(*color)),
                Background::Gradient(Gradient::Linear(linear)) => {
                    let (start, end) = linear.angle.to_distance(&quad.bounds);

                    let stops: Vec<tiny_skia::GradientStop> = linear
                        .stops
                        .into_iter()
                        .flatten()
                        .map(|stop| {
                            tiny_skia::GradientStop::new(
                                stop.offset,
                                tiny_skia::Color::from_rgba(
                                    stop.color.b,
                                    stop.color.g,
                                    stop.color.r,
                                    stop.color.a,
                                )
                                .expect("Create color"),
                            )
                        })
                        .collect();

                    tiny_skia::LinearGradient::new(
                        tiny_skia::Point {
                            x: start.x,
                            y: start.y,
                        },
                        tiny_skia::Point { x: end.x, y: end.y },
                        if stops.is_empty() {
                            vec![tiny_skia::GradientStop::new(0.0, tiny_skia::Color::BLACK)]
                        } else {
                            stops
                        },
                        tiny_skia::SpreadMode::Pad,
                        tiny_skia::Transform::identity(),
                    )
                    .expect("Create linear gradient")
                }
            },
            anti_alias: true,
            ..tiny_skia::Paint::default()
        };
        // Preserve path/paint validation and the original mask pipeline. Only
        // omit a whole fill whose every possible output pixel will be replaced
        // by an original later Source clear. Border and shadow stay unchanged.
        let discarded = matches!(background,Background::Color(color) if color.a==0.0)
            || self.fill_is_discarded(
                &path,
                transform,
                clip_mask,
                clip_bounds,
                pixels.width(),
                pixels.height(),
            );
        #[cfg(test)]
        if discarded {
            self.fills_skipped += 1;
        }
        if !discarded {
            // Only a solid axis-aligned rectangle with exact physical integer
            // edges has full coverage on every output pixel. Keep the original
            // mask, shader, blend mode and future-output omission pipeline.
            if matches!(background, Background::Color(_))
                && fill_border_radius.into_iter().all(|r| r == 0.0)
                && clip_mask.is_some()
                && [physical_bounds.x, physical_bounds.y,
                    physical_bounds.x + physical_bounds.width,
                    physical_bounds.y + physical_bounds.height]
                    .into_iter().all(|v| v.is_finite() && v.fract() == 0.0)
                && quad_fill_has_integral_edges(&path, transform)
            {
                paint.anti_alias = false;
                #[cfg(test)]
                { self.integral_aa_fills += 1; }
            }
            let output_clip = clip_mask
                .and_then(|mask| binary_rect_support(mask, clip_bounds))
                .and_then(|s| {
                    let left = (s.x - 2.0).max(0.0);
                    let top = (s.y - 2.0).max(0.0);
                    tiny_skia::IntRect::from_xywh(
                        left as i32,
                        top as i32,
                        (s.x + s.width + 2.0 - left) as u32,
                        (s.y + s.height + 2.0 - top) as u32,
                    )
                });
            pixels.fill_path_clipped_omitting(
                &path,
                &paint,
                tiny_skia::FillRule::EvenOdd,
                transform,
                clip_mask,
                &self.future_output_exclusions,
                output_clip,
            );
        }

        if border_width > 0.0 {
            // Border path is offset by half the border width
            let border_bounds = Rectangle {
                x: quad.bounds.x + border_width / 2.0,
                y: quad.bounds.y + border_width / 2.0,
                width: quad.bounds.width - border_width,
                height: quad.bounds.height - border_width,
            };

            // Make sure the border radius is correct
            let mut border_radius = <[f32; 4]>::from(quad.border.radius);
            let mut is_simple_border = true;

            for radius in &mut border_radius {
                *radius = if *radius == 0.0 {
                    // Path should handle this fine
                    0.0
                } else if *radius > border_width / 2.0 {
                    *radius - border_width / 2.0
                } else {
                    is_simple_border = false;
                    0.0
                }
                .min(border_bounds.width / 2.0)
                .min(border_bounds.height / 2.0);
            }

            // Stroking a path works well in this case
            if is_simple_border {
                let border_path = rounded_rectangle(border_bounds, border_radius);

                pixels.stroke_path(
                    &border_path,
                    &tiny_skia::Paint {
                        shader: tiny_skia::Shader::SolidColor(into_color(quad.border.color)),
                        anti_alias: true,
                        ..tiny_skia::Paint::default()
                    },
                    &tiny_skia::Stroke {
                        width: border_width,
                        ..tiny_skia::Stroke::default()
                    },
                    transform,
                    clip_mask,
                );
            } else {
                // Draw corners that have too small border radii as having no border radius,
                // but mask them with the rounded rectangle with the correct border radius.
                let mut temp_pixmap =
                    tiny_skia::Pixmap::new(quad.bounds.width as u32, quad.bounds.height as u32)
                        .unwrap();

                let mut quad_mask =
                    tiny_skia::Mask::new(quad.bounds.width as u32, quad.bounds.height as u32)
                        .unwrap();

                let zero_bounds = Rectangle {
                    x: 0.0,
                    y: 0.0,
                    width: quad.bounds.width,
                    height: quad.bounds.height,
                };
                let path = rounded_rectangle(zero_bounds, fill_border_radius);

                quad_mask.fill_path(&path, tiny_skia::FillRule::EvenOdd, true, transform);
                let path_bounds = Rectangle {
                    x: border_width / 2.0,
                    y: border_width / 2.0,
                    width: quad.bounds.width - border_width,
                    height: quad.bounds.height - border_width,
                };

                let border_radius_path = rounded_rectangle(path_bounds, border_radius);

                temp_pixmap.stroke_path(
                    &border_radius_path,
                    &tiny_skia::Paint {
                        shader: tiny_skia::Shader::SolidColor(into_color(quad.border.color)),
                        anti_alias: true,
                        ..tiny_skia::Paint::default()
                    },
                    &tiny_skia::Stroke {
                        width: border_width,
                        ..tiny_skia::Stroke::default()
                    },
                    transform,
                    Some(&quad_mask),
                );

                pixels.draw_pixmap(
                    quad.bounds.x as i32,
                    quad.bounds.y as i32,
                    temp_pixmap.as_ref(),
                    &tiny_skia::PixmapPaint::default(),
                    transform,
                    clip_mask,
                );
            }
        }
    }

    #[cfg(test)]
    pub(crate) fn draw_quad_reference(
        &mut self,
        quad: &Quad,
        background: &Background,
        transformation: Transformation,
        pixels: &mut tiny_skia::PixmapMut<'_>,
        clip_mask: &mut tiny_skia::Mask,
        clip_bounds: Rectangle,
    ) {
        let physical_bounds = quad.bounds * transformation;

        if !clip_bounds.intersects(&physical_bounds) {
            return;
        }

        let clip_mask = (!physical_bounds.is_within(&clip_bounds)).then_some(clip_mask as &_);

        let transform = into_transform(transformation);

        // Make sure the border radius is not larger than the bounds
        let border_width = quad
            .border
            .width
            .min(quad.bounds.width / 2.0)
            .min(quad.bounds.height / 2.0);

        let mut fill_border_radius = <[f32; 4]>::from(quad.border.radius);

        for radius in &mut fill_border_radius {
            *radius = (*radius)
                .min(quad.bounds.width / 2.0)
                .min(quad.bounds.height / 2.0);
        }

        let path = rounded_rectangle(quad.bounds, fill_border_radius);

        let shadow = quad.shadow;

        if shadow.color.a > 0.0 {
            let shadow_bounds = Rectangle {
                x: quad.bounds.x + shadow.offset.x - shadow.blur_radius,
                y: quad.bounds.y + shadow.offset.y - shadow.blur_radius,
                width: quad.bounds.width + shadow.blur_radius * 2.0,
                height: quad.bounds.height + shadow.blur_radius * 2.0,
            } * transformation;

            let radii = fill_border_radius
                .into_iter()
                .map(|radius| radius * transformation.scale_factor())
                .collect::<Vec<_>>();
            let (x, y, width, height) = (
                shadow_bounds.x as u32,
                shadow_bounds.y as u32,
                shadow_bounds.width as u32,
                shadow_bounds.height as u32,
            );
            let half_width = physical_bounds.width / 2.0;
            let half_height = physical_bounds.height / 2.0;

            let colors = (y..y + height)
                .flat_map(|y| (x..x + width).map(move |x| (x as f32, y as f32)))
                .filter_map(|(x, y)| {
                    tiny_skia::Size::from_wh(half_width, half_height).map(|size| {
                        let shadow_distance = rounded_box_sdf(
                            Vector::new(
                                x - physical_bounds.position().x
                                    - (shadow.offset.x * transformation.scale_factor())
                                    - half_width,
                                y - physical_bounds.position().y
                                    - (shadow.offset.y * transformation.scale_factor())
                                    - half_height,
                            ),
                            size,
                            &radii,
                        )
                        .max(0.0);
                        let shadow_alpha = 1.0
                            - smoothstep(
                                -shadow.blur_radius * transformation.scale_factor(),
                                shadow.blur_radius * transformation.scale_factor(),
                                shadow_distance,
                            );

                        let mut color = into_color(shadow.color);
                        color.apply_opacity(shadow_alpha);

                        color.to_color_u8().premultiply()
                    })
                })
                .collect();

            if let Some(pixmap) = tiny_skia::IntSize::from_wh(width, height)
                .and_then(|size| tiny_skia::Pixmap::from_vec(bytemuck::cast_vec(colors), size))
            {
                pixels.draw_pixmap(
                    x as i32,
                    y as i32,
                    pixmap.as_ref(),
                    &tiny_skia::PixmapPaint::default(),
                    tiny_skia::Transform::default(),
                    None,
                );
            }
        }

        pixels.fill_path(
            &path,
            &tiny_skia::Paint {
                shader: match background {
                    Background::Color(color) => tiny_skia::Shader::SolidColor(into_color(*color)),
                    Background::Gradient(Gradient::Linear(linear)) => {
                        let (start, end) = linear.angle.to_distance(&quad.bounds);

                        let stops: Vec<tiny_skia::GradientStop> = linear
                            .stops
                            .into_iter()
                            .flatten()
                            .map(|stop| {
                                tiny_skia::GradientStop::new(
                                    stop.offset,
                                    tiny_skia::Color::from_rgba(
                                        stop.color.b,
                                        stop.color.g,
                                        stop.color.r,
                                        stop.color.a,
                                    )
                                    .expect("Create color"),
                                )
                            })
                            .collect();

                        tiny_skia::LinearGradient::new(
                            tiny_skia::Point {
                                x: start.x,
                                y: start.y,
                            },
                            tiny_skia::Point { x: end.x, y: end.y },
                            if stops.is_empty() {
                                vec![tiny_skia::GradientStop::new(0.0, tiny_skia::Color::BLACK)]
                            } else {
                                stops
                            },
                            tiny_skia::SpreadMode::Pad,
                            tiny_skia::Transform::identity(),
                        )
                        .expect("Create linear gradient")
                    }
                },
                anti_alias: true,
                ..tiny_skia::Paint::default()
            },
            tiny_skia::FillRule::EvenOdd,
            transform,
            clip_mask,
        );

        if border_width > 0.0 {
            // Border path is offset by half the border width
            let border_bounds = Rectangle {
                x: quad.bounds.x + border_width / 2.0,
                y: quad.bounds.y + border_width / 2.0,
                width: quad.bounds.width - border_width,
                height: quad.bounds.height - border_width,
            };

            // Make sure the border radius is correct
            let mut border_radius = <[f32; 4]>::from(quad.border.radius);
            let mut is_simple_border = true;

            for radius in &mut border_radius {
                *radius = if *radius == 0.0 {
                    // Path should handle this fine
                    0.0
                } else if *radius > border_width / 2.0 {
                    *radius - border_width / 2.0
                } else {
                    is_simple_border = false;
                    0.0
                }
                .min(border_bounds.width / 2.0)
                .min(border_bounds.height / 2.0);
            }

            // Stroking a path works well in this case
            if is_simple_border {
                let border_path = rounded_rectangle(border_bounds, border_radius);

                pixels.stroke_path(
                    &border_path,
                    &tiny_skia::Paint {
                        shader: tiny_skia::Shader::SolidColor(into_color(quad.border.color)),
                        anti_alias: true,
                        ..tiny_skia::Paint::default()
                    },
                    &tiny_skia::Stroke {
                        width: border_width,
                        ..tiny_skia::Stroke::default()
                    },
                    transform,
                    clip_mask,
                );
            } else {
                // Draw corners that have too small border radii as having no border radius,
                // but mask them with the rounded rectangle with the correct border radius.
                let mut temp_pixmap =
                    tiny_skia::Pixmap::new(quad.bounds.width as u32, quad.bounds.height as u32)
                        .unwrap();

                let mut quad_mask =
                    tiny_skia::Mask::new(quad.bounds.width as u32, quad.bounds.height as u32)
                        .unwrap();

                let zero_bounds = Rectangle {
                    x: 0.0,
                    y: 0.0,
                    width: quad.bounds.width,
                    height: quad.bounds.height,
                };
                let path = rounded_rectangle(zero_bounds, fill_border_radius);

                quad_mask.fill_path(&path, tiny_skia::FillRule::EvenOdd, true, transform);
                let path_bounds = Rectangle {
                    x: border_width / 2.0,
                    y: border_width / 2.0,
                    width: quad.bounds.width - border_width,
                    height: quad.bounds.height - border_width,
                };

                let border_radius_path = rounded_rectangle(path_bounds, border_radius);

                temp_pixmap.stroke_path(
                    &border_radius_path,
                    &tiny_skia::Paint {
                        shader: tiny_skia::Shader::SolidColor(into_color(quad.border.color)),
                        anti_alias: true,
                        ..tiny_skia::Paint::default()
                    },
                    &tiny_skia::Stroke {
                        width: border_width,
                        ..tiny_skia::Stroke::default()
                    },
                    transform,
                    Some(&quad_mask),
                );

                pixels.draw_pixmap(
                    quad.bounds.x as i32,
                    quad.bounds.y as i32,
                    temp_pixmap.as_ref(),
                    &tiny_skia::PixmapPaint::default(),
                    transform,
                    clip_mask,
                );
            }
        }
    }

    pub fn draw_text(
        &mut self,
        text: &Text,
        transformation: Transformation,
        pixels: &mut tiny_skia::PixmapMut<'_>,
        clip_mask: &mut tiny_skia::Mask,
        clip_bounds: Rectangle,
    ) {
        match text {
            Text::Paragraph {
                paragraph,
                position,
                color,
                clip_bounds: local_clip_bounds,
                transformation: local_transformation,
            } => {
                let transformation = transformation * *local_transformation;
                let Some(clip_bounds) =
                    clip_bounds.intersection(&(*local_clip_bounds * transformation))
                else {
                    return;
                };

                let physical_bounds =
                    Rectangle::new(*position, paragraph.min_bounds) * transformation;

                if !clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask = match physical_bounds.is_within(&clip_bounds) {
                    true => None,
                    false => {
                        self.adjust_clip_mask(clip_mask, clip_bounds);
                        Some(clip_mask as &_)
                    }
                };

                self.text_pipeline.draw_paragraph(
                    paragraph,
                    *position,
                    *color,
                    pixels,
                    clip_mask,
                    transformation,
                );
            }
            Text::Editor {
                editor,
                position,
                color,
                clip_bounds: local_clip_bounds,
                transformation: local_transformation,
            } => {
                let transformation = transformation * *local_transformation;
                let Some(clip_bounds) =
                    clip_bounds.intersection(&(*local_clip_bounds * transformation))
                else {
                    return;
                };

                let physical_bounds = Rectangle::new(*position, editor.bounds) * transformation;

                if !clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask = match physical_bounds.is_within(&clip_bounds) {
                    true => None,
                    false => {
                        self.adjust_clip_mask(clip_mask, clip_bounds);
                        Some(clip_mask as &_)
                    }
                };

                self.text_pipeline.draw_editor(
                    editor,
                    *position,
                    *color,
                    pixels,
                    clip_mask,
                    transformation,
                );
            }
            Text::Cached {
                content,
                bounds,
                color,
                size,
                line_height,
                font,
                align_x,
                align_y,
                shaping,
                clip_bounds: local_clip_bounds,
            } => {
                let Some(clip_bounds) =
                    clip_bounds.intersection(&(*local_clip_bounds * transformation))
                else {
                    return;
                };
                let physical_bounds = *bounds * transformation;

                if !clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask = match physical_bounds.is_within(&clip_bounds) {
                    true => None,
                    false => {
                        self.adjust_clip_mask(clip_mask, clip_bounds);
                        Some(clip_mask as &_)
                    }
                };

                self.text_pipeline.draw_cached(
                    content,
                    *bounds,
                    *color,
                    *size,
                    *line_height,
                    *font,
                    *align_x,
                    *align_y,
                    *shaping,
                    pixels,
                    clip_mask,
                    transformation,
                );
            }
            Text::Raw {
                raw,
                transformation: local_transformation,
            } => {
                let Some(buffer) = raw.buffer.upgrade() else {
                    return;
                };

                let transformation = transformation * *local_transformation;
                let (width, height) = buffer.size();

                let physical_bounds = Rectangle::new(
                    raw.position,
                    Size::new(
                        width.unwrap_or(clip_bounds.width),
                        height.unwrap_or(clip_bounds.height),
                    ),
                ) * transformation;

                if !clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask = if physical_bounds.is_within(&clip_bounds) {
                    None
                } else {
                    self.adjust_clip_mask(clip_mask, clip_bounds);
                    Some(clip_mask as &_)
                };

                self.text_pipeline.draw_raw(
                    &buffer,
                    raw.position,
                    raw.color,
                    pixels,
                    clip_mask,
                    transformation,
                );
            }
        }
    }

    pub fn draw_primitive(
        &mut self,
        primitive: &Primitive,
        transformation: Transformation,
        pixels: &mut tiny_skia::PixmapMut<'_>,
        clip_mask: &mut tiny_skia::Mask,
        clip_bounds: Rectangle,
    ) {
        match primitive {
            Primitive::Fill { path, paint, rule } => {
                let physical_bounds = {
                    let bounds = path.bounds();

                    Rectangle {
                        x: bounds.x(),
                        y: bounds.y(),
                        width: bounds.width(),
                        height: bounds.height(),
                    } * transformation
                };

                if !clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask =
                    (!physical_bounds.is_within(&clip_bounds)).then_some(clip_mask as &_);

                pixels.fill_path(
                    path,
                    paint,
                    *rule,
                    into_transform(transformation),
                    clip_mask,
                );
            }
            Primitive::Stroke {
                path,
                paint,
                stroke,
            } => {
                let physical_bounds = {
                    let bounds = path.bounds();

                    Rectangle {
                        x: bounds.x() - stroke.width / 2.0,
                        y: bounds.y() - stroke.width / 2.0,
                        width: bounds.width() + stroke.width,
                        height: bounds.height() + stroke.width,
                    } * transformation
                };

                if !clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask =
                    (!physical_bounds.is_within(&clip_bounds)).then_some(clip_mask as &_);

                pixels.stroke_path(
                    path,
                    paint,
                    stroke,
                    into_transform(transformation),
                    clip_mask,
                );
            }
        }
    }

    pub fn draw_image(
        &mut self,
        image: &Image,
        _transformation: Transformation,
        _pixels: &mut tiny_skia::PixmapMut<'_>,
        _clip_mask: &mut tiny_skia::Mask,
        _clip_bounds: Rectangle,
    ) {
        match image {
            #[cfg(feature = "image")]
            Image::Raster { image, bounds, .. } => {
                let physical_bounds = *bounds * _transformation;

                if !_clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask =
                    (!physical_bounds.is_within(&_clip_bounds)).then_some(_clip_mask as &_);

                let center = physical_bounds.center();
                let radians = f32::from(image.rotation);

                let transform = into_transform(_transformation).post_rotate_at(
                    radians.to_degrees(),
                    center.x,
                    center.y,
                );

                self.raster_pipeline.draw(
                    &image.handle,
                    image.filter_method,
                    *bounds,
                    image.opacity,
                    _pixels,
                    transform,
                    clip_mask,
                );
            }
            #[cfg(feature = "svg")]
            Image::Vector { svg, bounds, .. } => {
                let physical_bounds = *bounds * _transformation;

                if !_clip_bounds.intersects(&physical_bounds) {
                    return;
                }

                let clip_mask =
                    (!physical_bounds.is_within(&_clip_bounds)).then_some(_clip_mask as &_);

                let center = physical_bounds.center();
                let radians = f32::from(svg.rotation);

                let transform = into_transform(_transformation).post_rotate_at(
                    radians.to_degrees(),
                    center.x,
                    center.y,
                );

                self.vector_pipeline.draw(
                    &svg.handle,
                    svg.color,
                    *bounds,
                    svg.opacity,
                    _pixels,
                    transform,
                    clip_mask,
                );
            }
            #[cfg(not(feature = "image"))]
            Image::Raster { .. } => {
                log::warn!("Unsupported primitive in `iced_tiny_skia`: {image:?}",);
            }
            #[cfg(not(feature = "svg"))]
            Image::Vector { .. } => {
                log::warn!("Unsupported primitive in `iced_tiny_skia`: {image:?}",);
            }
        }
    }

    pub fn trim(&mut self) {
        self.text_pipeline.trim_cache();

        #[cfg(feature = "image")]
        self.raster_pipeline.trim_cache();

        #[cfg(feature = "svg")]
        self.vector_pipeline.trim_cache();
    }
}

pub fn into_color(color: Color) -> tiny_skia::Color {
    tiny_skia::Color::from_rgba(color.b, color.g, color.r, color.a)
        .expect("Convert color from iced to tiny_skia")
}

// Inspect the actual transformed path: Rectangle's scaled width can round
// differently from transforming (x + width). Any uncertain case retains AA.
pub(crate) fn quad_fill_has_integral_edges(path: &tiny_skia::Path, transform: tiny_skia::Transform) -> bool {
    if transform.kx != 0.0 || transform.ky != 0.0
        || transform.sx != transform.sy || transform.sx <= 0.0
        || ![transform.sx, transform.sy, transform.tx, transform.ty].into_iter().all(f32::is_finite)
    { return false; }
    let Some(physical) = path.clone().transform(transform) else { return false; };
    let bounds = physical.bounds();
    bounds.width() > 0.0 && bounds.height() > 0.0
        && [bounds.left(), bounds.top(), bounds.right(), bounds.bottom()]
            .into_iter().all(|v| v.is_finite() && v.fract() == 0.0)
}

fn into_transform(transformation: Transformation) -> tiny_skia::Transform {
    let translation = transformation.translation();

    tiny_skia::Transform {
        sx: transformation.scale_factor(),
        kx: 0.0,
        ky: 0.0,
        sy: transformation.scale_factor(),
        tx: translation.x,
        ty: translation.y,
    }
}

fn rounded_rectangle(bounds: Rectangle, border_radius: [f32; 4]) -> tiny_skia::Path {
    let [top_left, top_right, bottom_right, bottom_left] = border_radius;

    if top_left == 0.0 && top_right == 0.0 && bottom_right == 0.0 && bottom_left == 0.0 {
        return tiny_skia::PathBuilder::from_rect(
            tiny_skia::Rect::from_xywh(bounds.x, bounds.y, bounds.width, bounds.height)
                .expect("Build quad rectangle"),
        );
    }

    if top_left == top_right
        && top_left == bottom_right
        && top_left == bottom_left
        && top_left == bounds.width / 2.0
        && top_left == bounds.height / 2.0
    {
        return tiny_skia::PathBuilder::from_circle(
            bounds.x + bounds.width / 2.0,
            bounds.y + bounds.height / 2.0,
            top_left,
        )
        .expect("Build circle path");
    }

    let mut builder = tiny_skia::PathBuilder::new();

    builder.move_to(bounds.x + top_left, bounds.y);
    builder.line_to(bounds.x + bounds.width - top_right, bounds.y);

    if top_right > 0.0 {
        arc_to(
            &mut builder,
            bounds.x + bounds.width - top_right,
            bounds.y,
            bounds.x + bounds.width,
            bounds.y + top_right,
            top_right,
        );
    }

    maybe_line_to(
        &mut builder,
        bounds.x + bounds.width,
        bounds.y + bounds.height - bottom_right,
    );

    if bottom_right > 0.0 {
        arc_to(
            &mut builder,
            bounds.x + bounds.width,
            bounds.y + bounds.height - bottom_right,
            bounds.x + bounds.width - bottom_right,
            bounds.y + bounds.height,
            bottom_right,
        );
    }

    maybe_line_to(
        &mut builder,
        bounds.x + bottom_left,
        bounds.y + bounds.height,
    );

    if bottom_left > 0.0 {
        arc_to(
            &mut builder,
            bounds.x + bottom_left,
            bounds.y + bounds.height,
            bounds.x,
            bounds.y + bounds.height - bottom_left,
            bottom_left,
        );
    }

    maybe_line_to(&mut builder, bounds.x, bounds.y + top_left);

    if top_left > 0.0 {
        arc_to(
            &mut builder,
            bounds.x,
            bounds.y + top_left,
            bounds.x + top_left,
            bounds.y,
            top_left,
        );
    }

    builder.finish().expect("Build rounded rectangle path")
}

fn maybe_line_to(path: &mut tiny_skia::PathBuilder, x: f32, y: f32) {
    if path.last_point() != Some(tiny_skia::Point { x, y }) {
        path.line_to(x, y);
    }
}

fn arc_to(
    path: &mut tiny_skia::PathBuilder,
    x_from: f32,
    y_from: f32,
    x_to: f32,
    y_to: f32,
    radius: f32,
) {
    let svg_arc = kurbo::SvgArc {
        from: kurbo::Point::new(f64::from(x_from), f64::from(y_from)),
        to: kurbo::Point::new(f64::from(x_to), f64::from(y_to)),
        radii: kurbo::Vec2::new(f64::from(radius), f64::from(radius)),
        x_rotation: 0.0,
        large_arc: false,
        sweep: true,
    };

    match kurbo::Arc::from_svg_arc(&svg_arc) {
        Some(arc) => {
            arc.to_cubic_beziers(0.1, |p1, p2, p| {
                path.cubic_to(
                    p1.x as f32,
                    p1.y as f32,
                    p2.x as f32,
                    p2.y as f32,
                    p.x as f32,
                    p.y as f32,
                );
            });
        }
        None => {
            path.line_to(x_to, y_to);
        }
    }
}

fn smoothstep(a: f32, b: f32, x: f32) -> f32 {
    let x = ((x - a) / (b - a)).clamp(0.0, 1.0);

    x * x * (3.0 - 2.0 * x)
}

fn rounded_box_sdf(to_center: Vector, size: tiny_skia::Size, radii: &[f32]) -> f32 {
    let radius = match (to_center.x > 0.0, to_center.y > 0.0) {
        (true, true) => radii[2],
        (true, false) => radii[1],
        (false, true) => radii[3],
        (false, false) => radii[0],
    };

    let x = (to_center.x.abs() - size.width() + radius).max(0.0);
    let y = (to_center.y.abs() - size.height() + radius).max(0.0);

    (x.powf(2.0) + y.powf(2.0)).sqrt() - radius
}

#[cfg(test)]
pub(crate) fn adjust_clip_mask(clip_mask: &mut tiny_skia::Mask, bounds: Rectangle) {
    clip_mask.clear();

    let path = {
        let mut builder = tiny_skia::PathBuilder::new();
        builder.push_rect(
            tiny_skia::Rect::from_xywh(bounds.x, bounds.y, bounds.width, bounds.height).unwrap(),
        );

        builder.finish().unwrap()
    };

    clip_mask.fill_path(
        &path,
        tiny_skia::FillRule::EvenOdd,
        false,
        tiny_skia::Transform::default(),
    );
}

#[derive(Debug, Default)]
struct ClipState {
    bounds: Option<Rectangle>,
    mask_identity: Option<(usize, u32, u32)>,
    support: Option<(usize, usize, usize, usize)>,
}

impl ClipState {
    fn adjust(&mut self, mask: &mut tiny_skia::Mask, bounds: Rectangle) {
        if self.bounds == Some(bounds) {
            return;
        }
        let width = mask.width() as usize;
        let height = mask.height() as usize;
        // fill_path cannot write beyond the rectangle's containing pixel box.
        // One pixel of conservative padding also covers rasterizer edge rounding.
        if let Some((left, top, right, bottom)) = self.support.take() {
            for y in top..bottom {
                mask.data_mut()[y * width + left..y * width + right].fill(0);
            }
        }
        self.bounds = Some(bounds);
        self.mask_identity = Some((mask.data().as_ptr() as usize, mask.width(), mask.height()));
        let Some(rect) =
            tiny_skia::Rect::from_xywh(bounds.x, bounds.y, bounds.width, bounds.height)
        else {
            return;
        };
        let left = (rect.left().floor() - 1.0).max(0.0).min(width as f32) as usize;
        let top = (rect.top().floor() - 1.0).max(0.0).min(height as f32) as usize;
        let right = (rect.right().ceil() + 1.0).max(0.0).min(width as f32) as usize;
        let bottom = (rect.bottom().ceil() + 1.0).max(0.0).min(height as f32) as usize;
        self.support = Some((left, top, right, bottom));
        let mut builder = tiny_skia::PathBuilder::new();
        builder.push_rect(rect);
        mask.fill_path(
            &builder.finish().unwrap(),
            tiny_skia::FillRule::EvenOdd,
            false,
            tiny_skia::Transform::default(),
        );
    }
}

// A non-AA axis-aligned rectangle has a rectangular 0/255 support. Probe its
// rasterized edge neighborhoods rather than reimplement fixed-point rounding.
// Small/empty/clipped slivers fall back. The byte oracle checks the whole mask.
pub(crate) fn binary_rect_support(mask: &tiny_skia::Mask, bounds: Rectangle) -> Option<Rectangle> {
    let w = mask.width() as usize;
    let h = mask.height() as usize;
    let right = bounds.x + bounds.width;
    let bottom = bounds.y + bounds.height;
    if ![bounds.x, bounds.y, right, bottom]
        .into_iter()
        .all(f32::is_finite)
    {
        return None;
    }
    let l = bounds.x.max(0.0).min(w as f32);
    let t = bounds.y.max(0.0).min(h as f32);
    let r = right.max(0.0).min(w as f32);
    let b = bottom.max(0.0).min(h as f32);
    if r - l < 2.0 || b - t < 2.0 {
        return None;
    }
    let mx = ((l + r) / 2.0).floor().min((w - 1) as f32) as usize;
    let my = ((t + b) / 2.0).floor().min((h - 1) as f32) as usize;
    let data = mask.data();
    if data[my * w + mx] != 255 {
        return None;
    }
    let lx = (l.floor() - 2.0).max(0.0) as usize;
    let rx = (r.ceil() + 2.0).min(w as f32) as usize;
    let ty = (t.floor() - 2.0).max(0.0) as usize;
    let by = (b.ceil() + 2.0).min(h as f32) as usize;
    let left = (lx..(lx + 6).min(mx + 1)).find(|x| data[my * w + *x] == 255)?;
    let right = ((rx.saturating_sub(6)).max(mx)..rx).rfind(|x| data[my * w + *x] == 255)? + 1;
    let top = (ty..(ty + 6).min(my + 1)).find(|y| data[*y * w + mx] == 255)?;
    let bottom = ((by.saturating_sub(6)).max(my)..by).rfind(|y| data[*y * w + mx] == 255)? + 1;
    Some(Rectangle {
        x: left as f32,
        y: top as f32,
        width: (right - left) as f32,
        height: (bottom - top) as f32,
    })
}

fn covered_by(footprints: &[Rectangle], clears: &[Rectangle]) -> bool {
    let mut remaining = footprints.to_vec();
    for clear in clears {
        let mut next = Vec::new();
        for r in remaining {
            let Some(i) = r.intersection(clear) else {
                next.push(r);
                continue;
            };
            for part in [
                Rectangle {
                    x: r.x,
                    y: r.y,
                    width: r.width,
                    height: i.y - r.y,
                },
                Rectangle {
                    x: r.x,
                    y: i.y + i.height,
                    width: r.width,
                    height: r.y + r.height - i.y - i.height,
                },
                Rectangle {
                    x: r.x,
                    y: i.y,
                    width: i.x - r.x,
                    height: i.height,
                },
                Rectangle {
                    x: i.x + i.width,
                    y: i.y,
                    width: r.x + r.width - i.x - i.width,
                    height: i.height,
                },
            ] {
                if part.width > 0.0 && part.height > 0.0 {
                    next.push(part);
                }
            }
        }
        remaining = next;
        if remaining.is_empty() {
            return true;
        }
    }
    false
}
