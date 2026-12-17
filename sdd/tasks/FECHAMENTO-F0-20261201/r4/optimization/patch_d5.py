import os
import stat
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D5")


def checked_path(path, root, *, optional=False, directory=False):
    if ".." in path.parts or ".." in root.parts:
        raise ValueError(f"Parent traversal is not permitted: {path}")
    path = path.absolute()
    root = root.absolute()
    if not path.is_relative_to(root):
        raise ValueError(f"Path is outside the declared root: {path}")
    components = [*reversed(path.parents), path]
    for current in components[1:]:
        try:
            info = current.lstat()
        except FileNotFoundError:
            if optional and current == path:
                return None
            raise
        is_directory = current != path or directory
        valid_type = stat.S_ISDIR(info.st_mode) if is_directory else stat.S_ISREG(info.st_mode)
        system_tmp = current == Path("/tmp")
        trusted_tmp = system_tmp and info.st_mode & stat.S_ISVTX
        owned = info.st_uid in (0, os.getuid()) or trusted_tmp
        if current.is_relative_to(root):
            owned = info.st_uid == os.getuid()
        if (
            not valid_type
            or not owned
            or (info.st_mode & 0o022 and not trusted_tmp)
        ):
            raise ValueError(
                f"Expected an owned ordinary path protected from other writers: {current}"
            )
    return path


def prepare_changes(sources, destinations):
    originals = {}
    for path, root in {**sources, **destinations}.items():
        present = checked_path(path, root, optional=path not in sources)
        originals[path] = path.read_bytes() if present is not None else None
    return originals


def apply_changes(changes, originals, roots):
    for path, original in originals.items():
        present = checked_path(path, roots[path], optional=original is None)
        current = path.read_bytes() if present is not None else None
        if current != original:
            raise RuntimeError(f"Input or destination changed before applying candidate patch: {path}")
    for path, content in changes.items():
        path.write_bytes(content)


def main():
    sources = {
        ROOT / "tiny-skia-0.11.4/src/painter.rs": ROOT,
        ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs": ROOT,
        OUT / "run_d4.py": OUT,
    }
    destinations = {
        ROOT / "tiny-skia-0.11.4/src/painter.rs": ROOT,
        ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs": ROOT,
        OUT / "run_d5.py": OUT,
    }
    originals = prepare_changes(sources, destinations)
    changes = {}
    p = ROOT / "tiny-skia-0.11.4/src/painter.rs"
    s = originals[p].decode()
    s = s.replace(
        """                let clip_rect =
                    raster_clip.unwrap_or_else(|| self.size().to_screen_int_rect(0, 0));""",
        """                let clip_rect = self.size().to_screen_int_rect(0, 0);""",
    )
    # Keep EdgeBuilder, SuperBlitter, scan bounds and AA overflow decisions original.
    needle = """                if paint.anti_alias {
                    scan::path_aa::fill_path(path, fill_rule, &clip_rect, &mut blitter);"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        """                blitter.set_device_clip(raster_clip);

"""
        + needle,
    )
    s = s.replace(
        "additional conservative device-space scan clip",
        "additional conservative device-space output clip",
    ).replace("normal full scan to preserve", "normal full output to preserve")
    changes[p] = s.encode()
    p = ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs"
    s = originals[p].decode().replace(
        "    is_mask: bool,", "    is_mask: bool,\n    device_clip: Option<ScreenIntRect>,"
    )
    s = s.replace(
        "            is_mask: false,", "            is_mask: false,\n            device_clip: None,"
    ).replace(
        "            is_mask: true,", "            is_mask: true,\n            device_clip: None,"
    )
    needle = "    pub fn new_mask(pixmap: &'a mut SubPixmapMut<'b>) -> Option<Self> {"
    helper = """    pub(crate) fn set_device_clip(&mut self, clip: Option<ScreenIntRect>) {
        self.device_clip = clip;
    }

    // Coverage has already been generated against the original full scan clip.
    // Keep the original 8/16-lane batch origins and tail location. Only batches
    // wholly outside the conservative device clip may be omitted.
    fn clipped_rect(&self, rect: ScreenIntRect) -> Option<ScreenIntRect> {
        let Some(clip) = self.device_clip else { return Some(rect); };
        let left = rect.left().max(clip.left());
        let right = rect.right().min(clip.right());
        let top = rect.top().max(clip.top());
        let bottom = rect.bottom().min(clip.bottom());
        if left >= right || top >= bottom { return None; }
        const LANES: u32 = 16;
        let left = rect.left() + (left - rect.left()) / LANES * LANES;
        let right = (rect.left() + (right - rect.left()).div_ceil(LANES) * LANES).min(rect.right());
        ScreenIntRect::from_xywh(left, top, right - left, bottom - top)
    }

"""
    if needle not in s:
        raise AssertionError
    s = s.replace(needle, helper + needle)
    needle = """                    let rect = ScreenIntRect::from_xywh_safe(x, y, width, LENGTH_U32_ONE);
                    self.blit_anti_h_rp.run("""
    s = s.replace(
        needle,
        """                    let rect = ScreenIntRect::from_xywh_safe(x, y, width, LENGTH_U32_ONE);
                    if let Some(rect) = self.clipped_rect(rect) {
                    self.blit_anti_h_rp.run(""",
    )
    needle = """                        self.pixmap,
                    );
                }
            }

            x += width.get();"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        needle.replace("                    );", "                    );\n                    }"),
    )
    s = s.replace(
        """    fn blit_rect(&mut self, rect: &ScreenIntRect) {
""",
        """    fn blit_rect(&mut self, rect: &ScreenIntRect) {
        let Some(rect) = self.clipped_rect(*rect) else { return; };
        let rect = &rect;
""",
    )
    s = s.replace(
        """    fn blit_mask(&mut self, mask: &Mask, clip: &ScreenIntRect) {
""",
        """    fn blit_mask(&mut self, mask: &Mask, clip: &ScreenIntRect) {
        let Some(clip) = self.clipped_rect(*clip) else { return; };
        let clip = &clip;
""",
    )
    changes[p] = s.encode()
    # New runner writes only D5 nominal artifacts.
    s = (
        originals[OUT / "run_d4.py"].decode()
        .replace("candidate-D4'", "candidate-D5'")
        .replace("label='D4-'", "label='D5-'")
        .replace("D4-native-compile", "D5-native-compile")
        .replace("variant='D4'", "variant='D5'")
        .replace("D4-artifact.json", "D5-artifact.json")
        .replace("OUT/'D4-offscreen'", "OUT/'D5-offscreen'")
    )
    changes[OUT / "run_d5.py"] = s.encode()

    apply_changes(changes, originals, {**sources, **destinations})
    print("D5 blitter clipped only after original AA coverage, aligned16pixel batches")


if __name__ == "__main__":
    main()
