// Copyright 2016 Google Inc.
// Copyright 2020 Yevhenii Reizner
//
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

use crate::{ALPHA_U8_OPAQUE, ALPHA_U8_TRANSPARENT};
use crate::{BlendMode, Color, IntRect, LengthU32, Paint, PixmapRef, PremultipliedColorU8, Shader};

use crate::alpha_runs::AlphaRun;
use crate::blitter::{Blitter, Mask};
use crate::color::AlphaU8;
use crate::geom::ScreenIntRect;
use crate::mask::SubMaskRef;
use crate::math::LENGTH_U32_ONE;
use crate::pipeline::{self, RasterPipeline, RasterPipelineBuilder};
use crate::pixmap::SubPixmapMut;

pub struct RasterPipelineBlitter<'a, 'b: 'a> {
    mask: Option<SubMaskRef<'a>>,
    pixmap_src: PixmapRef<'a>,
    pixmap: &'a mut SubPixmapMut<'b>,
    memset2d_color: Option<PremultipliedColorU8>,
    blit_anti_h_rp: RasterPipeline,
    blit_rect_rp: RasterPipeline,
    blit_mask_rp: RasterPipeline,
    is_mask: bool,
    output_exclusions: Option<&'a [IntRect]>,
    output_clip: Option<ScreenIntRect>,
}

impl<'a, 'b: 'a> RasterPipelineBlitter<'a, 'b> {
    pub fn new(
        paint: &Paint<'a>,
        mask: Option<SubMaskRef<'a>>,
        pixmap: &'a mut SubPixmapMut<'b>,
    ) -> Option<Self> {
        // Make sure that `mask` has the same size as `pixmap`.
        if let Some(mask) = mask {
            if mask.size.width() != pixmap.size.width()
                || mask.size.height() != pixmap.size.height()
            {
                log::warn!("Pixmap and Mask are expected to have the same size");
                return None;
            }
        }

        // Fast-reject.
        // This is basically SkInterpretXfermode().
        match paint.blend_mode {
            // `Destination` keep the pixmap unchanged. Nothing to do here.
            BlendMode::Destination => return None,
            BlendMode::DestinationIn if paint.shader.is_opaque() && paint.is_solid_color() => {
                return None;
            }
            _ => {}
        }

        // We can strength-reduce SourceOver into Source when opaque.
        let mut blend_mode = paint.blend_mode;
        if paint.shader.is_opaque() && blend_mode == BlendMode::SourceOver && mask.is_none() {
            blend_mode = BlendMode::Source;
        }

        // When we're drawing a constant color in Source mode, we can sometimes just memset.
        let mut memset2d_color = None;
        if paint.is_solid_color() && blend_mode == BlendMode::Source && mask.is_none() {
            // Unlike Skia, our shader cannot be constant.
            // Therefore there is no need to run a raster pipeline to get shader's color.
            if let Shader::SolidColor(ref color) = paint.shader {
                memset2d_color = Some(color.premultiply().to_color_u8());
            }
        };

        // Clear is just a transparent color memset.
        if blend_mode == BlendMode::Clear && !paint.anti_alias && mask.is_none() {
            blend_mode = BlendMode::Source;
            memset2d_color = Some(PremultipliedColorU8::TRANSPARENT);
        }

        let blit_anti_h_rp = {
            let mut p = RasterPipelineBuilder::new();
            p.set_force_hq_pipeline(paint.force_hq_pipeline);
            if !paint.shader.push_stages(&mut p) {
                return None;
            }

            if mask.is_some() {
                p.push(pipeline::Stage::MaskU8);
            }

            if blend_mode.should_pre_scale_coverage() {
                p.push(pipeline::Stage::Scale1Float);
                p.push(pipeline::Stage::LoadDestination);
                if let Some(blend_stage) = blend_mode.to_stage() {
                    p.push(blend_stage);
                }
            } else {
                p.push(pipeline::Stage::LoadDestination);
                if let Some(blend_stage) = blend_mode.to_stage() {
                    p.push(blend_stage);
                }

                p.push(pipeline::Stage::Lerp1Float);
            }

            p.push(pipeline::Stage::Store);

            p.compile()
        };

        let blit_rect_rp = {
            let mut p = RasterPipelineBuilder::new();
            p.set_force_hq_pipeline(paint.force_hq_pipeline);
            if !paint.shader.push_stages(&mut p) {
                return None;
            }

            if mask.is_some() {
                p.push(pipeline::Stage::MaskU8);
            }

            if blend_mode == BlendMode::SourceOver && mask.is_none() {
                // TODO: ignore when dither_rate is non-zero
                p.push(pipeline::Stage::SourceOverRgba);
            } else {
                if blend_mode != BlendMode::Source {
                    p.push(pipeline::Stage::LoadDestination);
                    if let Some(blend_stage) = blend_mode.to_stage() {
                        p.push(blend_stage);
                    }
                }

                p.push(pipeline::Stage::Store);
            }

            p.compile()
        };

        let blit_mask_rp = {
            let mut p = RasterPipelineBuilder::new();
            p.set_force_hq_pipeline(paint.force_hq_pipeline);
            if !paint.shader.push_stages(&mut p) {
                return None;
            }

            if mask.is_some() {
                p.push(pipeline::Stage::MaskU8);
            }

            if blend_mode.should_pre_scale_coverage() {
                p.push(pipeline::Stage::ScaleU8);
                p.push(pipeline::Stage::LoadDestination);
                if let Some(blend_stage) = blend_mode.to_stage() {
                    p.push(blend_stage);
                }
            } else {
                p.push(pipeline::Stage::LoadDestination);
                if let Some(blend_stage) = blend_mode.to_stage() {
                    p.push(blend_stage);
                }

                p.push(pipeline::Stage::LerpU8);
            }

            p.push(pipeline::Stage::Store);

            p.compile()
        };

        let pixmap_src = match paint.shader {
            Shader::Pattern(ref patt) => patt.pixmap,
            // Just a dummy one.
            _ => PixmapRef::from_bytes(&[0, 0, 0, 0], 1, 1).unwrap(),
        };

        Some(RasterPipelineBlitter {
            mask,
            pixmap_src,
            pixmap,
            memset2d_color,
            blit_anti_h_rp,
            blit_rect_rp,
            blit_mask_rp,
            is_mask: false,
            output_exclusions: None,
            output_clip: None,
        })
    }

    pub(crate) fn set_output_clip(&mut self, clip: Option<ScreenIntRect>) {
        self.output_clip = clip;
    }

    pub(crate) fn set_output_exclusions(&mut self, excluded: Option<&'a [IntRect]>) {
        self.output_exclusions = excluded;
    }

    fn blit_rect_unpruned(&mut self, rect: &ScreenIntRect) {
        if let Some(c) = self.memset2d_color {
            if self.is_mask {
                for y in 0..rect.height() {
                    let start = self
                        .pixmap
                        .offset(rect.x() as usize, (rect.y() + y) as usize);
                    let end = start + rect.width() as usize;
                    self.pixmap.data[start..end]
                        .iter_mut()
                        .for_each(|p| *p = c.alpha());
                }
            } else {
                for y in 0..rect.height() {
                    let start = self
                        .pixmap
                        .offset(rect.x() as usize, (rect.y() + y) as usize);
                    let end = start + rect.width() as usize;
                    self.pixmap.pixels_mut()[start..end]
                        .iter_mut()
                        .for_each(|p| *p = c);
                }
            }

            return;
        }

        let mask_ctx = self.mask.map(|c| c.mask_ctx()).unwrap_or_default();

        self.blit_rect_rp.run(
            rect,
            pipeline::AAMaskCtx::default(),
            mask_ctx,
            self.pixmap_src,
            self.pixmap,
        );
    }

    pub fn new_mask(pixmap: &'a mut SubPixmapMut<'b>) -> Option<Self> {
        let color = Color::WHITE.premultiply();

        let memset2d_color = Some(color.to_color_u8());

        let blit_anti_h_rp = {
            let mut p = RasterPipelineBuilder::new();
            p.push_uniform_color(color);
            p.push(pipeline::Stage::LoadDestinationU8);
            p.push(pipeline::Stage::Lerp1Float);
            p.push(pipeline::Stage::StoreU8);
            p.compile()
        };

        let blit_rect_rp = {
            let mut p = RasterPipelineBuilder::new();
            p.push_uniform_color(color);
            p.push(pipeline::Stage::StoreU8);
            p.compile()
        };

        let blit_mask_rp = {
            let mut p = RasterPipelineBuilder::new();
            p.push_uniform_color(color);
            p.push(pipeline::Stage::LoadDestinationU8);
            p.push(pipeline::Stage::LerpU8);
            p.push(pipeline::Stage::StoreU8);
            p.compile()
        };

        Some(RasterPipelineBlitter {
            mask: None,
            pixmap_src: PixmapRef::from_bytes(&[0, 0, 0, 0], 1, 1).unwrap(),
            pixmap,
            memset2d_color,
            blit_anti_h_rp,
            blit_rect_rp,
            blit_mask_rp,
            is_mask: true,
            output_exclusions: None,
            output_clip: None,
        })
    }
}

impl Blitter for RasterPipelineBlitter<'_, '_> {
    fn blit_h(&mut self, x: u32, y: u32, width: LengthU32) {
        let r = ScreenIntRect::from_xywh_safe(x, y, width, LENGTH_U32_ONE);
        self.blit_rect(&r);
    }

    fn blit_anti_h(&mut self, mut x: u32, y: u32, aa: &mut [AlphaU8], runs: &mut [AlphaRun]) {
        let mask_ctx = self.mask.map(|c| c.mask_ctx()).unwrap_or_default();

        let mut aa_offset = 0;
        let mut run_offset = 0;
        let mut run_opt = runs[0];
        while let Some(run) = run_opt {
            let width = LengthU32::from(run);

            match aa[aa_offset] {
                ALPHA_U8_TRANSPARENT => {}
                ALPHA_U8_OPAQUE => {
                    self.blit_h(x, y, width);
                }
                alpha => {
                    self.blit_anti_h_rp.ctx.current_coverage = alpha as f32 * (1.0 / 255.0);

                    let rect = ScreenIntRect::from_xywh_safe(x, y, width, LENGTH_U32_ONE);
                    let excluded = self.output_exclusions;
                    surviving_spans(excluded, self.output_clip, rect, |rect| {
                        self.blit_anti_h_rp.run(
                            &rect,
                            pipeline::AAMaskCtx::default(),
                            mask_ctx,
                            self.pixmap_src,
                            self.pixmap,
                        );
                    });
                }
            }

            x += width.get();
            run_offset += usize::from(run.get());
            aa_offset += usize::from(run.get());
            run_opt = runs[run_offset];
        }
    }

    fn blit_v(&mut self, x: u32, y: u32, height: LengthU32, alpha: AlphaU8) {
        let bounds = ScreenIntRect::from_xywh_safe(x, y, LENGTH_U32_ONE, height);

        let mask = Mask {
            image: [alpha, alpha],
            bounds,
            row_bytes: 0, // so we reuse the 1 "row" for all of height
        };

        self.blit_mask(&mask, &bounds);
    }

    fn blit_anti_h2(&mut self, x: u32, y: u32, alpha0: AlphaU8, alpha1: AlphaU8) {
        let bounds = ScreenIntRect::from_xywh(x, y, 2, 1).unwrap();

        let mask = Mask {
            image: [alpha0, alpha1],
            bounds,
            row_bytes: 2,
        };

        self.blit_mask(&mask, &bounds);
    }

    fn blit_anti_v2(&mut self, x: u32, y: u32, alpha0: AlphaU8, alpha1: AlphaU8) {
        let bounds = ScreenIntRect::from_xywh(x, y, 1, 2).unwrap();

        let mask = Mask {
            image: [alpha0, alpha1],
            bounds,
            row_bytes: 1,
        };

        self.blit_mask(&mask, &bounds);
    }

    fn blit_rect(&mut self, rect: &ScreenIntRect) {
        let excluded = self.output_exclusions;
        surviving_spans(excluded, self.output_clip, *rect, |rect| {
            self.blit_rect_unpruned(&rect)
        });
    }

    fn blit_mask(&mut self, mask: &Mask, clip: &ScreenIntRect) {
        let aa_mask_ctx = pipeline::AAMaskCtx {
            pixels: mask.image,
            stride: mask.row_bytes,
            shift: (mask.bounds.left() + mask.bounds.top() * mask.row_bytes) as usize,
        };

        let mask_ctx = self.mask.map(|c| c.mask_ctx()).unwrap_or_default();

        let excluded = self.output_exclusions;
        surviving_spans(excluded, self.output_clip, *clip, |rect| {
            self.blit_mask_rp.run(
                &rect,
                pipeline::AAMaskCtx {
                    pixels: aa_mask_ctx.pixels,
                    stride: aa_mask_ctx.stride,
                    shift: aa_mask_ctx.shift,
                },
                mask_ctx,
                self.pixmap_src,
                self.pixmap,
            );
        });
    }
}

// HQ uses 8 lanes and LP uses 16. Only complete 16-pixel blocks relative
// to the ORIGINAL run origin are omitted; surviving tail placement is intact.
fn surviving_spans(
    excluded: Option<&[IntRect]>,
    output_clip: Option<ScreenIntRect>,
    rect: ScreenIntRect,
    mut draw: impl FnMut(ScreenIntRect),
) {
    // Keep original 16-lane origins and the original tail when restricting to
    // a conservative current mask support. This also preserves HQ's 8 lanes.
    let rect = if let Some(clip) = output_clip {
        let left = rect.left().max(clip.left());
        let right = rect.right().min(clip.right());
        let top = rect.top().max(clip.top());
        let bottom = rect.bottom().min(clip.bottom());
        if left >= right || top >= bottom {
            return;
        }
        let left = rect.left() + (left - rect.left()) / 16 * 16;
        let right = (rect.left() + (right - rect.left()).div_ceil(16) * 16).min(rect.right());
        ScreenIntRect::from_xywh(left, top, right - left, bottom - top).unwrap()
    } else {
        rect
    };
    let Some(excluded) = excluded else {
        draw(rect);
        return;
    };
    // Fixed stack capacities bound this optimization, never the output. More
    // exclusions keep the current-mask clip but retain all original writes.
    if excluded.is_empty() || excluded.len() > 32 {
        draw(rect);
        return;
    }
    let full = rect.to_int_rect();
    if excluded.iter().any(|r| {
        r.left() <= full.left()
            && r.top() <= full.top()
            && r.right() >= full.right()
            && r.bottom() >= full.bottom()
    }) {
        return;
    }
    let mut pieces = arrayvec::ArrayVec::<(u32, u32, u32, u32), 32>::new();
    for r in excluded {
        let Some(i) = r.intersect(&full) else {
            continue;
        };
        let left = rect.left() + (i.left() as u32 - rect.left()).div_ceil(16) * 16;
        let right = rect.left() + (i.right() as u32 - rect.left()) / 16 * 16;
        if left >= right {
            continue;
        }
        if pieces
            .try_push((left, right, i.top() as u32, i.bottom() as u32))
            .is_err()
        {
            draw(rect);
            return;
        }
    }
    if pieces.is_empty() {
        draw(rect);
        return;
    }
    let mut ys = arrayvec::ArrayVec::<u32, 66>::new();
    if ys.try_push(rect.top()).is_err() || ys.try_push(rect.bottom()).is_err() {
        draw(rect);
        return;
    }
    for &(_, _, top, bottom) in &pieces {
        if ys.try_push(top).is_err() || ys.try_push(bottom).is_err() {
            draw(rect);
            return;
        }
    }
    // All capacity checks finish before the first write. Filtering this one
    // x-sorted list in each y band preserves union order without an extra list.
    pieces.sort_unstable_by_key(|piece| piece.0);
    ys.sort_unstable();
    for band in ys.windows(2) {
        let top = band[0];
        let bottom = band[1];
        if top == bottom {
            continue;
        }
        let mut live = rect.left();
        for &(left, right, p_top, p_bottom) in &pieces {
            if p_top > top || p_bottom < bottom {
                continue;
            }
            if live < left {
                draw(ScreenIntRect::from_xywh(live, top, left - live, bottom - top).unwrap());
            }
            live = live.max(right);
        }
        if live < rect.right() {
            draw(ScreenIntRect::from_xywh(live, top, rect.right() - live, bottom - top).unwrap());
        }
    }
}
