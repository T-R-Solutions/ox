#!/usr/bin/env python3
from pathlib import Path
import difflib
OUT=Path(__file__).resolve().parent
P=Path('/tmp/ox-f0-r4-candidate-D2/iced_tiny_skia-0.14.0/src/layer.rs')
before=P.read_text()
start=before.index('        let text = damage::diff(')
end=before.index('\n        let primitives = damage::list(',start)
replacement='''        // Item bounds are local to their own transform. Metadata-only changes
        // must invalidate both placements even when the cached Text is equal.
        let text_bounds = |item: &Item<Text>| {
            let clip = item.clip_bounds() * item.transformation();
            item.as_slice().iter().filter_map(Text::visible_bounds)
                .map(|bounds| bounds * item.transformation())
                .filter_map(|bounds| bounds.intersection(&clip))
                .collect::<Vec<_>>()
        };
        let text = damage::diff(
            &previous.text,
            &current.text,
            text_bounds,
            |text_a, text_b| {
                if text_a.transformation() != text_b.transformation()
                    || text_a.clip_bounds() != text_b.clip_bounds() {
                    return text_bounds(text_a).into_iter().chain(text_bounds(text_b)).collect();
                }
                let clip = text_a.clip_bounds() * text_a.transformation();
                damage::list(
                    text_a.as_slice(),
                    text_b.as_slice(),
                    |text| {
                        text.visible_bounds().into_iter()
                            .map(|bounds| bounds * text_a.transformation())
                            .filter_map(|bounds| bounds.intersection(&clip))
                            .collect()
                    },
                    |text_a, text_b| text_a == text_b,
                )
            },
        );
'''
after=before[:start]+replacement+before[end:]
P.write_text(after)
(OUT/'D2-text-damage.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='D/layer.rs',tofile='D2/layer.rs')))
print(P)
