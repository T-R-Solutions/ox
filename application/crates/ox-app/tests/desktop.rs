//! Real X11 integration. Run explicitly with --ignored on a graphical Linux host.
#![forbid(unsafe_code)]
use std::{
    process::{Child, Command},
    thread,
    time::{Duration, Instant},
};
use x11rb::{connection::Connection, protocol::xproto::*, rust_connection::RustConnection};

type Result<T = ()> = std::result::Result<T, Box<dyn std::error::Error>>;
struct App(Child, std::path::PathBuf, std::path::PathBuf);
impl Drop for App {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}
fn wait_until(mut check: impl FnMut() -> Result<bool>) -> Result {
    let deadline = Instant::now() + Duration::from_secs(15);
    while Instant::now() < deadline {
        if check()? {
            return Ok(());
        }
        thread::sleep(Duration::from_millis(50));
    }
    Err("desktop observation timed out after 15s".into())
}
fn find(conn: &RustConnection, root: Window, pid_atom: Atom, pid: u32) -> Result<Option<Window>> {
    let property = conn
        .get_property(false, root, pid_atom, AtomEnum::CARDINAL, 0, 1)?
        .reply()?;
    if property.value32().and_then(|mut v| v.next()) == Some(pid) {
        return Ok(Some(root));
    }
    for child in conn.query_tree(root)?.reply()?.children {
        if let Some(window) = find(conn, child, pid_atom, pid)? {
            return Ok(Some(window));
        }
    }
    Ok(None)
}
fn launch() -> Result<(App, RustConnection, Window)> {
    launch_binary(std::path::Path::new(env!("CARGO_BIN_EXE_ox")))
}
fn launch_binary(binary: &std::path::Path) -> Result<(App, RustConnection, Window)> {
    let workspace = fixture_directory("workspace")?;
    std::fs::write(workspace.join("sentinel"), b"user content")?;
    launch_in_workspace(binary, &workspace)
}
fn fixture_directory(label: &str) -> Result<std::path::PathBuf> {
    let serial = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)?
        .as_nanos();
    let path =
        std::env::temp_dir().join(format!("oxnative-{label}-{}-{serial}", std::process::id()));
    std::fs::create_dir(&path)?;
    Ok(path)
}
fn launch_in_workspace(
    binary: &std::path::Path,
    workspace: &std::path::Path,
) -> Result<(App, RustConnection, Window)> {
    launch_with_state(binary, workspace, fixture_directory("state")?)
}
/// Launches with an isolated XDG state directory the caller may have seeded.
fn launch_with_state(
    binary: &std::path::Path,
    workspace: &std::path::Path,
    state: std::path::PathBuf,
) -> Result<(App, RustConnection, Window)> {
    use std::os::unix::fs::PermissionsExt as _;
    let fixture_bin = state.join("bin");
    std::fs::create_dir(&fixture_bin)?;
    let picker = fixture_bin.join("zenity");
    // Only the optional dialog provider is doubled. Native input, recovery,
    // canonical project validation, producer and verification stay real.
    std::fs::write(
        &picker,
        b"#!/bin/sh\nprintf invoked > \"$OX_NATIVE_PICKER_MARKER\"\nexit 2\n",
    )?;
    std::fs::set_permissions(&picker, std::fs::Permissions::from_mode(0o700))?;
    let path = std::env::join_paths(std::iter::once(fixture_bin).chain(std::env::split_paths(
        &std::env::var_os("PATH").unwrap_or_default(),
    )))?;
    let (conn, screen) = x11rb::connect(None)?;
    let root = conn.setup().roots[screen].root;
    let atom = conn.intern_atom(false, b"_NET_WM_PID")?.reply()?.atom;
    let mut app = App(
        Command::new(binary)
            .env_remove("WAYLAND_DISPLAY")
            .env("XDG_STATE_HOME", &state)
            .env("PATH", path)
            .env("OX_NATIVE_PICKER_MARKER", state.join("picker-invoked"))
            .current_dir(std::env::temp_dir())
            .spawn()?,
        workspace.canonicalize()?,
        state,
    );
    let mut window = None;
    wait_until(|| {
        if let Some(status) = app.0.try_wait()? {
            return Err(format!("app exited before window: {status}").into());
        }
        window = find(&conn, root, atom, app.0.id())?;
        Ok(window.is_some())
    })?;
    eprintln!(
        "Owned workspace {}, isolated XDG state {}",
        app.1.display(),
        app.2.display()
    );
    Ok((app, conn, window.ok_or("missing window")?))
}
fn title(conn: &RustConnection, window: Window) -> Result<String> {
    let atom = conn.intern_atom(false, b"_NET_WM_NAME")?.reply()?.atom;
    let value = conn
        .get_property(false, window, atom, AtomEnum::ANY, 0, 1024)?
        .reply()?
        .value;
    Ok(String::from_utf8(value)?)
}
fn click(conn: &RustConnection, window: Window, x: i16, y: i16) -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;
    let root = conn.get_geometry(window)?.reply()?.root;
    let pointer = conn.query_pointer(root)?.reply()?;
    conn.set_input_focus(InputFocus::POINTER_ROOT, window, x11rb::CURRENT_TIME)?
        .check()?;
    conn.configure_window(
        window,
        &ConfigureWindowAux::new().stack_mode(StackMode::ABOVE),
    )?
    .check()?;
    // Use the same XTEST input path for motion and clicks under XWayland.
    let target = conn.translate_coordinates(window, root, x, y)?.reply()?;
    let placement = wait_until(|| {
        conn.xtest_fake_input(
            MOTION_NOTIFY_EVENT,
            0,
            0,
            root,
            target.dst_x,
            target.dst_y,
            0,
        )?
        .check()?;
        conn.flush()?;
        thread::sleep(Duration::from_millis(80));
        let actual = conn.query_pointer(window)?.reply()?;
        Ok(actual.win_x == x && actual.win_y == y)
    });
    let actual = conn.query_pointer(window)?.reply()?;
    eprintln!(
        "pointer target=({x},{y}), actual=({},{}), same_screen={}",
        actual.win_x, actual.win_y, actual.same_screen
    );
    if placement.is_err() || actual.win_x != x || actual.win_y != y {
        conn.xtest_fake_input(
            MOTION_NOTIFY_EVENT,
            0,
            0,
            root,
            pointer.root_x,
            pointer.root_y,
            0,
        )?
        .check()?;
        return Err(
            "graphical session did not honor pointer placement; cannot validate button input"
                .into(),
        );
    }
    conn.xtest_fake_input(BUTTON_PRESS_EVENT, 1, 0, x11rb::NONE, 0, 0, 0)?
        .check()?;
    conn.flush()?;
    thread::sleep(Duration::from_millis(100));
    conn.xtest_fake_input(BUTTON_RELEASE_EVENT, 1, 0, x11rb::NONE, 0, 0, 0)?
        .check()?;
    conn.flush()?;
    thread::sleep(Duration::from_millis(80));
    conn.xtest_fake_input(
        MOTION_NOTIFY_EVENT,
        0,
        0,
        root,
        pointer.root_x,
        pointer.root_y,
        0,
    )?
    .check()?;
    conn.flush()?;
    Ok(())
}
fn capture(conn: &RustConnection, window: Window, name: &str) -> Result<Vec<u8>> {
    let geometry = conn.get_geometry(window)?.reply()?;
    let reply = conn
        .get_image(
            ImageFormat::Z_PIXMAP,
            window,
            0,
            0,
            geometry.width,
            geometry.height,
            u32::MAX,
        )?
        .reply()?;
    save_frame(conn, &geometry, reply.depth, &reply.data, name)?;
    Ok(reply.data)
}
fn save_frame(
    conn: &RustConnection,
    geometry: &GetGeometryReply,
    depth: u8,
    pixels: &[u8],
    name: &str,
) -> Result {
    if let Ok(directory) = std::env::var("OX_DESKTOP_CAPTURE_DIR") {
        // This harness supports the observed little-endian 24-bit X11 framebuffer only.
        if depth != 24
            || conn.setup().image_byte_order != ImageOrder::LSB_FIRST
            || pixels.len() != usize::from(geometry.width) * usize::from(geometry.height) * 4
        {
            return Err("unsupported screenshot pixel layout".into());
        }
        let mut ppm = format!("P6\n{} {}\n255\n", geometry.width, geometry.height).into_bytes();
        for pixel in pixels.as_chunks::<4>().0 {
            ppm.extend_from_slice(&[pixel[2], pixel[1], pixel[0]]);
        }
        std::fs::write(
            std::path::Path::new(&directory).join(format!(
                "{}--{name}.ppm",
                thread::current()
                    .name()
                    .unwrap_or("unnamed")
                    .replace("::", "--")
            )),
            ppm,
        )?;
    }
    Ok(())
}
fn successful_exit(app: &mut App) -> Result {
    wait_until(|| match app.0.try_wait()? {
        Some(status) if status.success() => Ok(true),
        Some(status) => Err(format!("shutdown failed: {status}").into()),
        None => Ok(false),
    })
}
fn scaled_dimension(logical: u16, scale: f32) -> Result<u16> {
    let scaled = (f32::from(logical) * scale).trunc();
    if !scaled.is_finite() || !(1.0..=f32::from(u16::MAX)).contains(&scaled) {
        return Err("scaled X11 dimension outside [1, 65535]".into());
    }
    #[expect(
        clippy::cast_possible_truncation,
        clippy::cast_sign_loss,
        reason = "Finite, integral, positive value checked against u16 bounds above"
    )]
    let pixels = scaled as u16;
    Ok(pixels)
}

fn type_ascii(conn: &RustConnection, value: &str) -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;
    let setup = conn.setup();
    let mapping = conn
        .get_keyboard_mapping(setup.min_keycode, setup.max_keycode - setup.min_keycode + 1)?
        .reply()?;
    for byte in value.bytes() {
        let index = mapping
            .keysyms
            .chunks(usize::from(mapping.keysyms_per_keycode))
            .position(|symbols| symbols.first() == Some(&u32::from(byte)))
            .ok_or("ASCII key unavailable in unshifted mapping")?;
        let key = setup.min_keycode + u8::try_from(index)?;
        conn.xtest_fake_input(KEY_PRESS_EVENT, key, 0, x11rb::NONE, 0, 0, 0)?
            .check()?;
        conn.xtest_fake_input(KEY_RELEASE_EVENT, key, 0, x11rb::NONE, 0, 0, 0)?
            .check()?;
        conn.flush()?;
        thread::sleep(Duration::from_millis(15));
    }
    Ok(())
}

fn key(conn: &RustConnection, keysym: u32) -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;
    let setup = conn.setup();
    let mapping = conn
        .get_keyboard_mapping(setup.min_keycode, setup.max_keycode - setup.min_keycode + 1)?
        .reply()?;
    let index = mapping
        .keysyms
        .chunks(usize::from(mapping.keysyms_per_keycode))
        .position(|symbols| symbols.first() == Some(&keysym))
        .ok_or("keysym unavailable")?;
    let code = setup.min_keycode + u8::try_from(index)?;
    for event in [KEY_PRESS_EVENT, KEY_RELEASE_EVENT] {
        conn.xtest_fake_input(event, code, 0, x11rb::NONE, 0, 0, 0)?
            .check()?;
    }
    conn.flush()?;
    Ok(())
}

fn window_pixels(conn: &RustConnection, window: Window) -> Result<Vec<u8>> {
    let g = conn.get_geometry(window)?.reply()?;
    Ok(conn
        .get_image(
            ImageFormat::Z_PIXMAP,
            window,
            0,
            0,
            g.width,
            g.height,
            u32::MAX,
        )?
        .reply()?
        .data)
}
fn wait_render_change(conn: &RustConnection, window: Window, before: &[u8]) -> Result {
    wait_until(|| Ok(window_pixels(conn, window)? != before))?;
    // Acknowledgement is pixel-based; this settling interval is driver-only,
    // never included in response samples.
    thread::sleep(Duration::from_millis(120));
    Ok(())
}
fn stable_content_pixels(conn: &RustConnection, window: Window) -> Result<Vec<u8>> {
    let scale = std::env::var("WINIT_X11_SCALE_FACTOR")
        .ok()
        .and_then(|value| value.parse::<f32>().ok())
        .unwrap_or(1.0);
    let geometry = conn.get_geometry(window)?.reply()?;
    let x = scaled_dimension(240, scale)?;
    let y = scaled_dimension(160, scale)?;
    let width = geometry
        .width
        .checked_sub(x + scaled_dimension(16, scale)?)
        .ok_or("stable content width")?;
    let height = geometry
        .height
        .checked_sub(y + scaled_dimension(64, scale)?)
        .ok_or("stable content height")?;
    Ok(conn
        .get_image(
            ImageFormat::Z_PIXMAP,
            window,
            i16::try_from(x)?,
            i16::try_from(y)?,
            width,
            height,
            u32::MAX,
        )?
        .reply()?
        .data)
}
fn scroll_to_observed_top(conn: &RustConnection, window: Window) -> Result<Vec<u8>> {
    let mut before = stable_content_pixels(conn, window)?;
    let mut unchanged = 0;
    for step in 0..20 {
        key(conn, 0xff55)?;
        thread::sleep(Duration::from_millis(120));
        let after = stable_content_pixels(conn, window)?;
        unchanged = if before == after { unchanged + 1 } else { 0 };
        if unchanged == 2 {
            eprintln!(
                "OX_NATIVE_SCROLL_TOP page_up_steps={} stable_content=true",
                step + 1
            );
            return Ok(after);
        }
        before = after;
    }
    Err("PageUp did not reach stable visible content within 20 inputs".into())
}
fn capture_scrolled_details(conn: &RustConnection, window: Window, label: &str) -> Result {
    let before = scroll_to_observed_top(conn, window)?;
    let mut prior = before.clone();
    let mut observed_movement = false;
    capture(conn, window, &format!("{label}-top"))?;
    for page in 1..=3 {
        key(conn, 0xff56)?; // PageDown; supplementary captures, outside timing.
        thread::sleep(Duration::from_millis(120));
        let current = stable_content_pixels(conn, window)?;
        observed_movement |= current != prior;
        eprintln!(
            "OX_NATIVE_SCROLL page={page} content_changed={}",
            current != prior
        );
        capture(conn, window, &format!("{label}-page-down-{page}"))?;
        prior = current;
    }
    assert!(
        observed_movement,
        "PageDown must move the actual stable content"
    );
    let restored = scroll_to_observed_top(conn, window)?;
    capture(conn, window, &format!("{label}-scroll-restored"))?;
    eprintln!(
        "OX_NATIVE_SCROLL_RESTORED observed_top=true content_matches_initial={}",
        before == restored
    );
    Ok(())
}
fn visible_key(conn: &RustConnection, window: Window, keysym: u32) -> Result {
    let before = window_pixels(conn, window)?;
    key(conn, keysym)?;
    wait_render_change(conn, window, &before)
}
fn file_anchor(conn: &RustConnection, window: Window) -> Result {
    let before = window_pixels(conn, window)?;
    click(conn, window, 220, 24)?;
    wait_render_change(conn, window, &before)?;
    visible_key(conn, window, 0xff1b)
}
fn key_state(conn: &RustConnection, keysym: u32, pressed: bool) -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;
    if let Some(socket) = std::env::var_os("OX_NATIVE_MODIFIER_SOCKET")
        && let Some(modifier) = match keysym {
            0xffe1 | 0xffe2 => Some("shift"),
            0xffe3 | 0xffe4 => Some("control"),
            _ => None,
        }
    {
        use std::io::{Read as _, Write as _};
        let mut bridge = std::os::unix::net::UnixStream::connect(socket)?;
        bridge.set_read_timeout(Some(Duration::from_secs(2)))?;
        bridge.set_write_timeout(Some(Duration::from_secs(2)))?;
        let state = if pressed { "down" } else { "up" };
        bridge.write_all(format!("{modifier} {state}\n").as_bytes())?;
        let mut acknowledgement = [0_u8; 3];
        bridge.read_exact(&mut acknowledgement)?;
        if acknowledgement != *b"ok\n" {
            return Err("native modifier bridge did not acknowledge the input".into());
        }
        eprintln!("OX_NATIVE_MODIFIER_BRIDGE modifier={modifier} state={state} acknowledged=true");
        return Ok(());
    }
    let setup = conn.setup();
    let mapping = conn
        .get_keyboard_mapping(setup.min_keycode, setup.max_keycode - setup.min_keycode + 1)?
        .reply()?;
    let index = mapping
        .keysyms
        .chunks(usize::from(mapping.keysyms_per_keycode))
        .position(|symbols| symbols.first() == Some(&keysym))
        .ok_or("keysym unavailable")?;
    let code = setup.min_keycode + u8::try_from(index)?;
    conn.xtest_fake_input(
        if pressed {
            KEY_PRESS_EVENT
        } else {
            KEY_RELEASE_EVENT
        },
        code,
        0,
        x11rb::NONE,
        0,
        0,
        0,
    )?
    .check()?;
    conn.flush()?;
    Ok(())
}
fn modifier_mask(conn: &RustConnection, modifier: u32) -> Result<KeyButMask> {
    let setup = conn.setup();
    let keys = conn
        .get_keyboard_mapping(setup.min_keycode, setup.max_keycode - setup.min_keycode + 1)?
        .reply()?;
    let index = keys
        .keysyms
        .chunks(usize::from(keys.keysyms_per_keycode))
        .position(|symbols| symbols.first() == Some(&modifier))
        .ok_or("modifier keysym unavailable")?;
    let code = setup.min_keycode + u8::try_from(index)?;
    let mapping = conn.get_modifier_mapping()?.reply()?;
    let per_modifier = mapping.keycodes.len() / 8;
    if per_modifier == 0 {
        return Err("empty modifier mapping".into());
    }
    let slot = mapping
        .keycodes
        .iter()
        .position(|key| *key == code)
        .ok_or("keycode is not mapped to a modifier")?
        / per_modifier;
    let mask = 1_u16 << slot;
    eprintln!(
        "OX_NATIVE_MODIFIER_MAP keysym={modifier:#x} keycode={code} slot={slot} mask={mask:#x}"
    );
    Ok(KeyButMask::from(mask))
}
fn chord(conn: &RustConnection, modifier: u32, letter: u32) -> Result {
    let window = conn.get_input_focus()?.reply()?.focus;
    let expected = modifier_mask(conn, modifier)?;
    let before = window_pixels(conn, window)?;
    let pressed = key_state(conn, modifier, true);
    let action = pressed.and_then(|()| {
        wait_until(|| Ok(conn.query_pointer(window)?.reply()?.mask.contains(expected)))?;
        eprintln!(
            "OX_NATIVE_MODIFIER_HELD keysym={modifier:#x} actual={:?} expected={expected:?}",
            conn.query_pointer(window)?.reply()?.mask
        );
        key(conn, letter)?;
        // Keep the modifier held through an observed application response.
        wait_render_change(conn, window, &before)
    });
    let released = key_state(conn, modifier, false);
    action?;
    released?;
    wait_until(|| Ok(!conn.query_pointer(window)?.reply()?.mask.contains(expected)))?;
    eprintln!(
        "OX_NATIVE_MODIFIER_RELEASED keysym={modifier:#x} actual={:?}",
        conn.query_pointer(window)?.reply()?.mask
    );
    Ok(())
}
fn tabs(conn: &RustConnection, count: usize, backwards: bool) -> Result {
    let window = conn.get_input_focus()?.reply()?.focus;
    let before = window_pixels(conn, window)?;
    for _ in 0..count {
        if backwards {
            chord(conn, 0xffe1, 0xff09)?;
        } else {
            key(conn, 0xff09)?;
        }
        thread::sleep(Duration::from_millis(15));
    }
    if count > 0 {
        wait_render_change(conn, window, &before)?;
    }
    Ok(())
}
fn open_fixture_project(app: &App, conn: &RustConnection, window: Window) -> Result {
    wait_until(
        || Ok(conn.get_window_attributes(window)?.reply()?.map_state == MapState::VIEWABLE),
    )?;
    conn.set_input_focus(InputFocus::POINTER_ROOT, window, x11rb::CURRENT_TIME)?
        .check()?;
    conn.flush()?;
    // Welcome traversal starts at Preferences, New project, then Open folder.
    thread::sleep(Duration::from_millis(250));
    tabs(conn, 3, false)?;
    key(conn, 0xff0d)?;
    wait_until(|| Ok(app.2.join("picker-invoked").is_file()))?;
    thread::sleep(Duration::from_millis(150));
    capture(conn, window, "manual-recovery-focused")?;
    type_ascii(conn, app.1.to_str().ok_or("fixture path is not UTF-8")?)?;
    key(conn, 0xff0d)?;
    let project = app
        .1
        .file_name()
        .and_then(|name| name.to_str())
        .ok_or("missing project identity")?;
    let expected = format!("Tarefas — {project} — Ox");
    wait_until(|| Ok(title(conn, window)?.starts_with(&expected)))?;
    thread::sleep(Duration::from_millis(100));
    assert_eq!(std::fs::read(app.1.join("sentinel"))?, b"user content");
    Ok(())
}
fn navigate(conn: &RustConnection, window: Window, code: &str, expected: &str) -> Result {
    // Public menu traversal provides a stable anchor even when a text input
    // intentionally captures shortcuts: File -> Escape -> View -> Tools -> Go to.
    file_anchor(conn, window)?;
    tabs(conn, 3, false)?;
    visible_key(conn, window, 0xff0d)?;
    type_ascii(conn, code)?;
    visible_key(conn, window, 0xff0d)?;
    wait_until(|| Ok(title(conn, window)?.starts_with(expected)))?;
    thread::sleep(Duration::from_millis(100));
    Ok(())
}
fn task_action(conn: &RustConnection, window: Window, action: usize) -> Result {
    use ox_ui::workbench::Surface;
    navigate(conn, window, "s04", "Tarefas — ")?;
    // Driver selector: public destination metadata defines sidebar traversal.
    let sidebar = Surface::ALL
        .iter()
        .filter(|s| {
            !matches!(
                s,
                Surface::Start
                    | Surface::NewProject
                    | Surface::Settings
                    | Surface::Appearance
                    | Surface::Problems
                    | Surface::Tests
                    | Surface::Trace
                    | Surface::Terminal
            )
        })
        .count();
    let offset = match action {
        4..=7 => action - 3,
        9 => 5,
        10 => 6,
        _ => return Err("unsupported task action".into()),
    };
    tabs(conn, 3 + sidebar + 2 + offset, false)?;
    capture(conn, window, &format!("task-action-{action}-focused"))?;
    key(conn, 0xff0d)
}
fn toggle_details(conn: &RustConnection, window: Window) -> Result {
    navigate(conn, window, "s04", "Tarefas — ")?;
    // Actual Exibir menu in the maintained IDE chrome.
    let before = window_pixels(conn, window)?;
    click(conn, window, 312, 24)?;
    wait_render_change(conn, window, &before)?;
    tabs(conn, 6, false)?;
    visible_key(conn, window, 0xff0d)?;
    navigate(conn, window, "s04", "Tarefas — ")
}
fn quit_action(conn: &RustConnection, window: Window) -> Result {
    file_anchor(conn, window)?;
    visible_key(conn, window, 0xff0d)?; // Keyboard activation of the actual File trigger.
    tabs(conn, 3, false)?; // Central, New, Open, Quit.
    key(conn, 0xff0d)
}
fn native_close(conn: &RustConnection, window: Window) -> Result {
    let protocols = conn.intern_atom(false, b"WM_PROTOCOLS")?.reply()?.atom;
    let delete = conn.intern_atom(false, b"WM_DELETE_WINDOW")?.reply()?.atom;
    conn.send_event(
        false,
        window,
        EventMask::NO_EVENT,
        ClientMessageEvent::new(32, window, protocols, [delete, 0, 0, 0, 0]),
    )?
    .check()?;
    conn.flush()?;
    Ok(())
}
fn attempt(workspace: &std::path::Path) -> Result<std::path::PathBuf> {
    let mut result = None;
    wait_until(|| {
        result = std::fs::read_dir(workspace)?
            .filter_map(std::result::Result::ok)
            .map(|p| p.path())
            .find(|p| p.join("result.txt").is_file());
        Ok(result.is_some())
    })?;
    result.ok_or_else(|| "missing attempt".into())
}
fn oracle_pid(attempt: &std::path::Path) -> Result<u32> {
    let mut pid = None;
    wait_until(|| {
        pid = std::fs::read_to_string(attempt.join("oracle-ready"))
            .ok()
            .and_then(|p| p.parse().ok());
        Ok(pid.is_some())
    })?;
    pid.ok_or_else(|| "missing supervised oracle pid".into())
}
fn cancel_action(conn: &RustConnection, window: Window) -> Result {
    navigate(conn, window, "s04", "Tarefas — ")?;
    tabs(conn, 4, false)?; // Global Cancel follows Preferences while busy.
    key(conn, 0xff0d)
}
fn owned_producers(app: &App) -> Result<Vec<u32>> {
    let mut children = Vec::new();
    for task in std::fs::read_dir(format!("/proc/{}/task", app.0.id()))? {
        let task = task?;
        if let Ok(ids) = std::fs::read_to_string(task.path().join("children")) {
            for child in ids.split_whitespace() {
                if let Ok(cmd) = std::fs::read(format!("/proc/{child}/cmdline"))
                    && cmd
                        .split(|b| *b == 0)
                        .next()
                        .is_some_and(|arg| arg.ends_with(b"/local-task"))
                {
                    children.push(child.parse()?);
                }
            }
        }
    }
    children.sort_unstable();
    children.dedup();
    Ok(children)
}

#[test]
#[ignore = "requires a dedicated X11 graphical session; explicit desktop acceptance run"]
fn explorer_replaces_the_active_document_heading() -> Result {
    let scale = std::env::var("WINIT_X11_SCALE_FACTOR")
        .ok()
        .and_then(|value| value.parse::<f32>().ok())
        .unwrap_or(1.0);
    let (mut app, conn, window) = launch()?;
    wait_until(
        || Ok(conn.get_window_attributes(window)?.reply()?.map_state == MapState::VIEWABLE),
    )?;
    wait_until(|| {
        Ok(window_pixels(&conn, window)?
            .as_chunks::<4>()
            .0
            .iter()
            .any(|pixel| pixel[..3] != [0, 0, 0]))
    })?;
    capture(&conn, window, "welcome")?;
    open_fixture_project(&app, &conn, window)?;
    capture(&conn, window, "tasks-before")?;
    let heading = || -> Result<Vec<u8>> {
        Ok(conn
            .get_image(
                ImageFormat::Z_PIXMAP,
                window,
                i16::try_from(scaled_dimension(264, scale)?)?,
                i16::try_from(scaled_dimension(48, scale)?)?,
                scaled_dimension(460, scale)?,
                scaled_dimension(30, scale)?,
                u32::MAX,
            )?
            .reply()?
            .data)
    };
    let before = heading()?;
    for (y, name, frame, returns_to_tasks) in [
        (148, "Visão do projeto", "project", false),
        (222, "Tarefas", "tasks-after", true),
    ] {
        click(
            &conn,
            window,
            i16::try_from(scaled_dimension(64, scale)?)?,
            i16::try_from(scaled_dimension(y, scale)?)?,
        )?;
        wait_until(|| Ok(title(&conn, window)?.starts_with(name)))?;
        // The window title can arrive before the frame carrying its heading.
        wait_until(|| Ok((heading()? == before) == returns_to_tasks))?;
        capture(&conn, window, frame)?;
    }
    native_close(&conn, window)?;
    successful_exit(&mut app)
}
#[test]
#[ignore = "requires a dedicated X11 graphical session; explicit desktop acceptance run"]
fn real_window_toggle_and_exit_button() -> Result {
    let (mut app, conn, window) = launch()?;
    open_fixture_project(&app, &conn, window)?;
    navigate(&conn, window, "s04", "Tarefas — ")?;
    let identity = title(&conn, window)?;
    let before = capture(&conn, window, "collapsed")?;
    toggle_details(&conn, window)?;
    let expanded = capture(&conn, window, "expanded")?;
    assert_ne!(
        before, expanded,
        "details action must change actual rendered pixels"
    );
    assert_eq!(
        title(&conn, window)?,
        identity,
        "details are not project/window identity"
    );
    toggle_details(&conn, window)?;
    let restored = capture(&conn, window, "recollapsed")?;
    assert_ne!(
        expanded, restored,
        "second action must collapse the detail content"
    );
    quit_action(&conn, window)?;
    successful_exit(&mut app)
}
#[test]
#[ignore = "requires a dedicated X11 graphical session; explicit desktop acceptance run"]
fn native_close_returns_success() -> Result {
    let (mut app, conn, window) = launch()?;
    native_close(&conn, window)?;
    successful_exit(&mut app)
}
#[test]
#[ignore = "requires dedicated X11 keyboard input and visual focus inspection"]
fn keyboard_focus_activation_and_exit() -> Result {
    let (mut app, conn, window) = launch()?;
    open_fixture_project(&app, &conn, window)?;
    file_anchor(&conn, window)?;
    let before = capture(&conn, window, "keyboard-before-focus")?;
    tabs(&conn, 1, false)?; // File -> View by actual keyboard traversal.
    thread::sleep(Duration::from_millis(100));
    let focused = capture(&conn, window, "keyboard-view-focus")?;
    assert_ne!(
        before, focused,
        "native keyboard traversal must render its focus"
    );
    tabs(&conn, 1, true)?; // Shift+Tab must restore View -> File.
    thread::sleep(Duration::from_millis(100));
    let backward = capture(&conn, window, "keyboard-file-focus-backward")?;
    assert!(
        before == backward,
        "Shift+Tab must restore the stable rendered File focus"
    );
    tabs(&conn, 1, false)?;
    thread::sleep(Duration::from_millis(100));
    let restored = capture(&conn, window, "keyboard-view-focus-restored")?;
    assert!(
        focused == restored,
        "Tab after Shift+Tab must restore the rendered View focus before Return"
    );
    visible_key(&conn, window, 0xff0d)?;
    let opened = capture(&conn, window, "keyboard-view-menu")?;
    assert_ne!(focused, opened, "Return must activate the focused menu");
    visible_key(&conn, window, 0xff1b)?;
    quit_action(&conn, window)?;
    successful_exit(&mut app)
}

#[test]
#[ignore = "requires a dedicated X11 session at scale 1 and native pixel capture"]
fn command_menu_hover_changes_only_the_pointed_row() -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;

    let (mut app, conn, window) = launch()?;
    open_fixture_project(&app, &conn, window)?;
    let geometry = conn.get_geometry(window)?.reply()?;
    let root = geometry.root;
    let stride = usize::from(geometry.width) * 4;
    let move_pointer = |x, y| -> Result {
        let target = conn.translate_coordinates(window, root, x, y)?.reply()?;
        conn.xtest_fake_input(
            MOTION_NOTIFY_EVENT,
            0,
            0,
            root,
            target.dst_x,
            target.dst_y,
            0,
        )?
        .check()?;
        conn.flush()?;
        wait_until(|| {
            let pointer = conn.query_pointer(window)?.reply()?;
            Ok(pointer.win_x == x && pointer.win_y == y)
        })
    };

    let mut trigger_width = None;
    for (menu, trigger_x, second_top) in [("file", 220, 84), ("view", 312, 84), ("tools", 410, 92)]
    {
        let before_open = window_pixels(&conn, window)?;
        click(&conn, window, trigger_x, 24)?;
        wait_render_change(&conn, window, &before_open)?;
        move_pointer(475, 360)?;
        thread::sleep(Duration::from_millis(120));
        let rest = capture(&conn, window, &format!("{menu}-rest"))?;
        // Sample the header away from the text and the rounded corners.
        let header = rest[13 * stride..14 * stride].as_chunks::<4>().0;
        let center = usize::try_from(trigger_x)?;
        let (left, right) = (
            header[..center]
                .iter()
                .rposition(|pixel| *pixel != header[center])
                .ok_or("missing left button edge")?
                + 1,
            center
                + header[center..]
                    .iter()
                    .position(|pixel| *pixel != header[center])
                    .ok_or("missing right button edge")?,
        );
        assert_eq!(
            right - left,
            *trigger_width.get_or_insert(right - left),
            "{menu} trigger width differs"
        );
        let dropdown_left = rest[56 * stride..57 * stride]
            .as_chunks::<4>()
            .0
            .iter()
            .zip(before_open[56 * stride..57 * stride].as_chunks::<4>().0)
            .position(|(open, closed)| open != closed);
        assert_eq!(dropdown_left, Some(left), "{menu} dropdown is misaligned");

        let item_x = ((left + 4) * 4)..((left + 320 - 4) * 4);
        let mut previous = rest.clone();
        for (item, row_top) in [("first", 52), ("second", second_top)] {
            move_pointer(475, i16::try_from(row_top + 14)?)?;
            wait_render_change(&conn, window, &previous)?;
            let hovered = capture(&conn, window, &format!("{menu}-{item}-hover"))?;
            assert!(rest != hovered, "{menu} hover must highlight {item}");
            assert!(
                rest.iter()
                    .zip(&hovered)
                    .enumerate()
                    .all(|(i, (base, hovered))| {
                        base == hovered
                            || ((row_top..row_top + 28).contains(&(i / stride))
                                && item_x.contains(&(i % stride)))
                    }),
                "{menu} hover changed pixels outside {item}"
            );
            move_pointer(465, i16::try_from(row_top + 14)?)?;
            thread::sleep(Duration::from_millis(120));
            let held = capture(&conn, window, &format!("{menu}-{item}-hold"))?;
            assert!(
                hovered == held,
                "{menu} hovered {item} changed during motion within its row"
            );
            previous = held;
        }
        move_pointer(475, 360)?;
        wait_render_change(&conn, window, &previous)?;
        let exited = capture(&conn, window, &format!("{menu}-exit"))?;
        assert!(rest == exited, "{menu} changed after leaving its dropdown");
        visible_key(&conn, window, 0xff1b)?;
    }

    quit_action(&conn, window)?;
    successful_exit(&mut app)
}

#[test]
#[ignore = "requires a dedicated X11 graphical session at scale 1"]
#[expect(
    clippy::too_many_lines,
    reason = "one native acceptance journey kept in a single sequence"
)]
fn navigation_keeps_icon_positions_and_dismisses_tooltips() -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;

    let (mut app, conn, window) = launch()?;
    open_fixture_project(&app, &conn, window)?;
    let geometry = conn.get_geometry(window)?.reply()?;
    let stride = usize::from(geometry.width) * 4;
    let root = geometry.root;
    let move_pointer = |x, y| -> Result {
        let point = conn.translate_coordinates(window, root, x, y)?.reply()?;
        conn.xtest_fake_input(MOTION_NOTIFY_EVENT, 0, 0, root, point.dst_x, point.dst_y, 0)?
            .check()?;
        wait_until(|| {
            let pointer = conn.query_pointer(window)?.reply()?;
            Ok((pointer.win_x, pointer.win_y) == (x, y))
        })
    };
    let toggle = || chord(&conn, 0xffe3, u32::from(b'b'));
    let press_navigation = || -> Result {
        for event in [BUTTON_PRESS_EVENT, BUTTON_RELEASE_EVENT] {
            conn.xtest_fake_input(event, 1, 0, root, 0, 0, 0)?.check()?;
        }
        Ok(())
    };
    let capture_frame = |name: &str| capture(&conn, window, name);
    let region = |frame: &[u8], x: usize, y: usize, width: usize, height: usize| -> Vec<u8> {
        (y..y + height)
            .flat_map(|row| &frame[row * stride + x * 4..row * stride + (x + width) * 4])
            .copied()
            .collect()
    };
    let chrome_label = |frame: &[u8]| region(frame, 8, 48, 245, 35);
    let rail_label = |frame: &[u8]| region(frame, 55, 201, 140, 44);
    // At this height the white document begins directly after the sidebar and divider.
    let document_edge = |frame: &[u8]| {
        region(frame, 0, 95, 430, 1)
            .as_chunks::<4>()
            .0
            .iter()
            .position(|pixel| pixel[..3] == [255, 255, 255])
    };
    // Exact opaque pixels from both Light navigation icon roles. Separators,
    // scrollbars, labels and selection/focus markers are outside this mask.
    let icon_positions = |frame: &[u8]| -> Vec<usize> {
        region(frame, 19, 94, 17, usize::from(geometry.height) - 135)
            .as_chunks::<4>()
            .0
            .iter()
            .enumerate()
            .filter(|(_, pixel)| matches!(pixel[..3], [110, 86, 67] | [72, 53, 38]))
            .map(|(index, _)| index)
            .collect()
    };
    let observe_motion = |name: &str, from: usize, to: usize, icons: &[usize]| -> Result {
        let mut widths = vec![from];
        let mut captures = Vec::new();
        let start = Instant::now();
        while start.elapsed() < Duration::from_secs(2) {
            let frame = window_pixels(&conn, window)?;
            let edge = document_edge(&frame).ok_or("missing document edge during animation")?;
            let last = *widths.last().ok_or("missing starting edge")?;
            if last != edge {
                assert!(
                    if from < to {
                        (last..=to).contains(&edge)
                    } else {
                        (to..=last).contains(&edge)
                    },
                    "{name} changed direction or overshot: {edge} after {last}"
                );
                assert!(icon_positions(&frame) == icons, "icons moved during {name}");
                widths.push(edge);
                // Keep capture encoding and disk I/O out of the sampling loop.
                if captures.len() < 4 || edge == to {
                    captures.push((edge, frame));
                }
                if edge == to {
                    break;
                }
            }
            thread::sleep(Duration::from_millis(5));
        }
        eprintln!("navigation {name}: document edges {widths:?}");
        assert_eq!(widths.last(), Some(&to), "{name} did not settle");
        assert!(
            widths.len() >= 4,
            "{name} needs at least two intermediate widths"
        );
        for (edge, frame) in captures {
            save_frame(
                &conn,
                &geometry,
                geometry.depth,
                &frame,
                &format!("motion-{name}-{edge:03}"),
            )?;
        }
        Ok(())
    };

    move_pointer(900, 350)?;
    let expanded = capture_frame("expanded")?;
    let positions = icon_positions(&expanded);
    assert!(positions.len() > 150, "missing navigation icons");
    assert_eq!(document_edge(&expanded), Some(262));
    move_pointer(25, 148)?;
    wait_render_change(&conn, window, &expanded)?;
    let expanded_hover = capture_frame("expanded-hover")?;
    assert_eq!(
        region(&expanded, 256, 125, 210, 45),
        region(&expanded_hover, 256, 125, 210, 45),
        "expanded navigation displayed an overlay"
    );
    move_pointer(28, 24)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) != chrome_label(&expanded)))?;
    capture_frame("chrome-hover")?;
    move_pointer(900, 350)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) == chrome_label(&expanded)))?;

    move_pointer(28, 24)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) != chrome_label(&expanded)))?;
    key(&conn, 0xff1b)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) == chrome_label(&expanded)))?;
    move_pointer(27, 24)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) != chrome_label(&expanded)))?;
    let control = 0xffe3;
    let control_mask = modifier_mask(&conn, control)?;
    key_state(&conn, control, true)?;
    let collapse = (|| {
        wait_until(|| {
            Ok(conn
                .query_pointer(window)?
                .reply()?
                .mask
                .contains(control_mask))
        })?;
        key(&conn, u32::from(b'b'))?;
        observe_motion("collapse", 262, 53, &positions)
    })();
    let release = key_state(&conn, control, false);
    collapse?;
    release?;
    let collapsed_under_pointer = capture_frame("collapsed-after-shortcut")?;
    move_pointer(900, 350)?;
    let collapsed = capture_frame("collapsed")?;
    assert_eq!(
        chrome_label(&collapsed_under_pointer),
        chrome_label(&collapsed)
    );
    assert!(
        positions == icon_positions(&collapsed),
        "icons moved after collapse"
    );

    move_pointer(25, 222)?;
    wait_until(|| Ok(rail_label(&window_pixels(&conn, window)?) != rail_label(&collapsed)))?;
    capture_frame("collapsed-hover")?;
    move_pointer(900, 350)?;
    wait_until(|| Ok(rail_label(&window_pixels(&conn, window)?) == rail_label(&collapsed)))?;
    capture_frame("collapsed-hover-exit")?;

    // Tab until the selected row also has the independent keyboard focus outline.
    let tasks_focused = |frame: &[u8]| frame[206 * stride + 25 * 4..][..3] == [159, 103, 40];
    let mut focused = collapsed.clone();
    for _ in 0..32 {
        tabs(&conn, 1, false)?;
        focused = window_pixels(&conn, window)?;
        if tasks_focused(&focused) {
            break;
        }
    }
    assert!(tasks_focused(&focused), "Tab did not reach Tarefas");
    assert_ne!(rail_label(&focused), rail_label(&collapsed));
    capture_frame("collapsed-keyboard-focus")?;
    move_pointer(899, 350)?;
    wait_until(|| Ok(rail_label(&window_pixels(&conn, window)?) == rail_label(&collapsed)))?;
    assert!(tasks_focused(&window_pixels(&conn, window)?));

    move_pointer(28, 24)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) != chrome_label(&collapsed)))?;
    press_navigation()?;
    observe_motion("expand", 53, 262, &positions)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) == chrome_label(&expanded)))?;
    let expanded_focused = capture_frame("expanded-keyboard-focus")?;
    assert!(tasks_focused(&expanded_focused));
    assert_eq!(
        region(&expanded_focused, 256, 201, 210, 44),
        region(&expanded, 256, 201, 210, 44),
        "expanded keyboard focus displayed an overlay"
    );

    move_pointer(25, 500)?;
    conn.xtest_fake_input(BUTTON_PRESS_EVENT, 5, 0, root, 0, 0, 0)?
        .check()?;
    conn.xtest_fake_input(BUTTON_RELEASE_EVENT, 5, 0, root, 0, 0, 0)?
        .check()?;
    wait_until(|| Ok(icon_positions(&window_pixels(&conn, window)?) != positions))?;
    move_pointer(900, 350)?;
    let expanded_scrolled = capture_frame("expanded-scrolled")?;
    let before_toggle = icon_positions(&expanded_scrolled);
    toggle()?;
    wait_until(|| Ok(document_edge(&window_pixels(&conn, window)?) == Some(53)))?;
    let collapsed_scrolled = capture_frame("collapsed-scrolled")?;
    assert!(
        before_toggle == icon_positions(&collapsed_scrolled),
        "scroll changed after collapse"
    );
    toggle()?;
    wait_until(|| Ok(document_edge(&window_pixels(&conn, window)?) == Some(262)))?;
    let reopened = capture_frame("expanded-reopened")?;
    assert!(
        before_toggle == icon_positions(&reopened),
        "scroll changed after expansion"
    );
    assert!(title(&conn, window)?.starts_with("Tarefas"));

    move_pointer(28, 24)?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) != chrome_label(&reopened)))?;
    conn.set_input_focus(InputFocus::POINTER_ROOT, root, x11rb::CURRENT_TIME)?
        .check()?;
    wait_until(|| Ok(chrome_label(&window_pixels(&conn, window)?) == chrome_label(&reopened)))?;

    click(&conn, window, 312, 24)?;
    tabs(&conn, 6, false)?; // From Navegação to Movimento reduzido in Exibir.
    capture_frame("reduced-motion-command")?;
    visible_key(&conn, window, 0xff0d)?;
    move_pointer(28, 24)?;
    for (from, to) in [(262, 53), (53, 262)] {
        press_navigation()?;
        wait_until(|| {
            let edge = document_edge(&window_pixels(&conn, window)?);
            if edge == Some(from) {
                return Ok(false);
            }
            assert_eq!(
                edge,
                Some(to),
                "reduced motion rendered an intermediate width"
            );
            Ok(true)
        })?;
    }
    native_close(&conn, window)?;
    successful_exit(&mut app)
}

/// Resizes through the logical size matrix and checks keyboard scrolling.
fn window_size_matrix(conn: &RustConnection, window: Window, scale: f32) -> Result {
    for (logical_width, logical_height) in [(640_u16, 480_u16), (900, 700)] {
        let width = u32::from(scaled_dimension(logical_width, scale)?);
        let height = u32::from(scaled_dimension(logical_height, scale)?);
        conn.configure_window(
            window,
            &ConfigureWindowAux::new().width(width).height(height),
        )?
        .check()?;
        conn.flush()?;
        wait_until(|| {
            let g = conn.get_geometry(window)?.reply()?;
            Ok(u32::from(g.width) == width && u32::from(g.height) == height)
        })?;
        thread::sleep(Duration::from_millis(200));
        capture(conn, window, &format!("size-{width}-{height}"))?;
        let before = capture(conn, window, &format!("scroll-before-{width}-{height}"))?;
        key(conn, 0xff56)?;
        thread::sleep(Duration::from_millis(100));
        let after = capture(conn, window, &format!("scroll-after-{width}-{height}"))?;
        if logical_height == 480 {
            assert!(
                before != after,
                "keyboard scrolling must expose hidden content"
            );
        }
        key(conn, 0xff55)?;
        thread::sleep(Duration::from_millis(100));
    }
    Ok(())
}
/// Reports process status and one second of idle CPU accounting.
fn report_process_idle(app: &App) -> Result {
    eprintln!(
        "GUI_PROC_STATUS_BEGIN\n{}GUI_PROC_STATUS_END",
        std::fs::read_to_string(format!("/proc/{}/status", app.0.id()))?
    );
    let idle_before = std::fs::read_to_string(format!("/proc/{}/stat", app.0.id()))?;
    let idle_start = Instant::now();
    thread::sleep(Duration::from_secs(1));
    let idle_after = std::fs::read_to_string(format!("/proc/{}/stat", app.0.id()))?;
    eprintln!(
        "GUI_IDLE_SECONDS={}\nGUI_STAT_BEFORE={}\nGUI_STAT_AFTER={}",
        idle_start.elapsed().as_secs_f64(),
        idle_before.trim(),
        idle_after.trim()
    );
    Ok(())
}
#[test]
#[ignore = "requires dedicated X11; measures input-to-observed-pixel response, not compositor presentation"]
fn visual_response_and_window_matrix() -> Result {
    let scale: f32 = std::env::var("WINIT_X11_SCALE_FACTOR")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(1.0);
    let (mut app, conn, window) = launch()?;
    open_fixture_project(&app, &conn, window)?;
    navigate(&conn, window, "s04", "Tarefas — ")?;
    let pixels = || -> Result<Vec<u8>> {
        Ok(conn
            .get_image(
                ImageFormat::Z_PIXMAP,
                window,
                0,
                0,
                scaled_dimension(400, scale)?,
                scaled_dimension(200, scale)?,
                u32::MAX,
            )?
            .reply()?
            .data)
    };
    let root_window = conn.get_geometry(window)?.reply()?.root;
    let target = conn
        .translate_coordinates(window, root_window, 28, 24)?
        .reply()?;
    {
        use x11rb::protocol::xtest::ConnectionExt as _;
        conn.xtest_fake_input(
            MOTION_NOTIFY_EVENT,
            0,
            0,
            root_window,
            target.dst_x,
            target.dst_y,
            0,
        )?
        .check()?;
        conn.flush()?;
    }
    wait_until(|| {
        let pointer = conn.query_pointer(window)?.reply()?;
        Ok(pointer.win_x == 28 && pointer.win_y == 24)
    })?;
    thread::sleep(Duration::from_millis(200));
    for iteration in 0..23 {
        let before = pixels()?;
        let start = Instant::now();
        {
            use x11rb::protocol::xtest::ConnectionExt as _;
            conn.xtest_fake_input(BUTTON_PRESS_EVENT, 1, 0, root_window, 0, 0, 0)?
                .check()?;
            conn.xtest_fake_input(BUTTON_RELEASE_EVENT, 1, 0, root_window, 0, 0, 0)?
                .check()?;
            conn.flush()?;
        }
        loop {
            if pixels()? != before {
                break;
            }
            if start.elapsed() > Duration::from_secs(2) {
                return Err("no rendered response".into());
            }
            thread::sleep(Duration::from_millis(2));
        }
        assert!(
            start.elapsed() <= Duration::from_secs(2),
            "observed response exceeded two seconds"
        );
        if iteration >= 3 {
            eprintln!(
                "VISUAL_RESPONSE_MS={:.6}",
                start.elapsed().as_secs_f64() * 1000.0
            );
        }
        thread::sleep(Duration::from_millis(30));
    }
    window_size_matrix(&conn, window, scale)?;
    report_process_idle(&app)?;
    quit_action(&conn, window)?;
    successful_exit(&mut app)
}
#[test]
#[ignore = "requires dedicated X11 and built held-task-oracle fixture"]
fn cancel_verification_observes_oracle_exit_in_ui() -> Result {
    let workspace = fixture_directory("held")?;
    std::fs::write(workspace.join("sentinel"), b"user content")?;
    let bins = workspace.join("bins");
    std::fs::create_dir(&bins)?;
    let built = std::path::Path::new(env!("CARGO_BIN_EXE_ox"))
        .parent()
        .ok_or("bin parent")?;
    for (source, target) in [
        ("ox", "ox"),
        ("local-task", "local-task"),
        ("held-task-oracle", "task-oracle"),
    ] {
        std::fs::copy(built.join(source), bins.join(target))?;
    }
    let (mut app, conn, window) = launch_in_workspace(&bins.join("ox"), &workspace)?;
    open_fixture_project(&app, &conn, window)?;
    task_action(&conn, window, 4)?;
    let attempt = attempt(&workspace)?;
    thread::sleep(Duration::from_millis(150));
    task_action(&conn, window, 9)?;
    let pid = oracle_pid(&attempt)?;
    assert!(
        std::path::Path::new(&format!("/proc/{pid}")).exists(),
        "held oracle must be alive before UI interaction"
    );
    navigate(&conn, window, "s04", "Tarefas — ")?;
    let before = capture(&conn, window, "held-before-responsive")?;
    toggle_details(&conn, window)?;
    let after = capture(&conn, window, "held-verification-responsive")?;
    assert_ne!(
        before, after,
        "rendered UI must respond while verification is held"
    );
    assert!(
        std::path::Path::new(&format!("/proc/{pid}")).exists(),
        "responsiveness must be observed before oracle termination"
    );
    cancel_action(&conn, window)?;
    wait_until(|| Ok(!std::path::Path::new(&format!("/proc/{pid}")).exists()))?;
    thread::sleep(Duration::from_millis(150));
    capture(&conn, window, "cancelled-verification")?;
    capture_scrolled_details(&conn, window, "cancelled-verification-details")?;
    std::fs::remove_file(attempt.join("oracle-ready"))?;
    task_action(&conn, window, 9)?;
    let second = oracle_pid(&attempt)?;
    assert!(
        std::path::Path::new(&format!("/proc/{second}")).exists(),
        "second held oracle must be alive immediately before native close"
    );
    native_close(&conn, window)?;
    successful_exit(&mut app)?;
    assert!(!std::path::Path::new(&format!("/proc/{second}")).exists());
    assert_eq!(std::fs::read(workspace.join("sentinel"))?, b"user content");
    Ok(())
}
#[test]
#[ignore = "requires dedicated X11 input and visual review of captured frames"]
fn local_task_rendered_flow() -> Result {
    let (mut app, conn, window) = launch()?;
    open_fixture_project(&app, &conn, window)?;
    task_action(&conn, window, 4)?;
    let attempt = attempt(&app.1)?;
    let mut expected = std::fs::read(attempt.join("request.txt"))?;
    expected.extend_from_slice(b"result=42\n");
    assert_eq!(std::fs::read(attempt.join("result.txt"))?, expected);
    thread::sleep(Duration::from_millis(150));
    task_action(&conn, window, 9)?;
    thread::sleep(Duration::from_millis(300));
    capture(&conn, window, "correct-verdict")?;
    capture_scrolled_details(&conn, window, "correct-verdict-details")?;
    std::fs::write(attempt.join("result.txt"), b"incorrect controlled result")?;
    task_action(&conn, window, 10)?;
    thread::sleep(Duration::from_millis(200));
    capture(&conn, window, "stale-verdict")?;
    capture_scrolled_details(&conn, window, "stale-verdict-details")?;
    task_action(&conn, window, 9)?;
    thread::sleep(Duration::from_millis(200));
    capture(&conn, window, "incorrect-verdict")?;
    capture_scrolled_details(&conn, window, "incorrect-verdict-details")?;
    let prior_attempts = std::fs::read_dir(&app.1)?
        .filter_map(std::result::Result::ok)
        .map(|entry| entry.path())
        .collect::<Vec<_>>();
    task_action(&conn, window, 6)?;
    let mut failed_attempt = None;
    wait_until(|| {
        failed_attempt = std::fs::read_dir(&app.1)?
            .filter_map(std::result::Result::ok)
            .map(|entry| entry.path())
            .find(|path| !prior_attempts.contains(path) && path.join("request.txt").is_file());
        Ok(failed_attempt.is_some())
    })?;
    let failed_attempt = failed_attempt.ok_or("missing failed attempt request")?;
    let first_request = std::fs::read_to_string(attempt.join("request.txt"))?;
    let identity_prefix = first_request
        .trim_end()
        .rsplit_once(':')
        .ok_or("invalid first attempt identity")?
        .0;
    assert_eq!(
        std::fs::read_to_string(failed_attempt.join("request.txt"))?,
        format!("{identity_prefix}:2\n")
    );
    thread::sleep(Duration::from_millis(200));
    wait_until(|| Ok(owned_producers(&app)?.is_empty()))?;
    assert!(!failed_attempt.join("result.txt").exists());
    capture(&conn, window, "process-failure-terminal-expected-exit-17")?;
    capture_scrolled_details(
        &conn,
        window,
        "process-failure-terminal-expected-exit-17-details",
    )?;
    eprintln!(
        "OX_NATIVE_PROCESS_FAILURE request_identity=attempt2 result_absent=true owned_producers_absent=true expected_exit=17 terminal_code_oracle=rendered_capture attempt={}",
        failed_attempt.display()
    );
    task_action(&conn, window, 7)?;
    let mut producers = Vec::new();
    wait_until(|| {
        producers = owned_producers(&app)?;
        Ok(!producers.is_empty())
    })?;
    navigate(&conn, window, "s04", "Tarefas — ")?;
    let before = capture(&conn, window, "before-responsive-during-task")?;
    assert!(
        producers
            .iter()
            .all(|pid| std::path::Path::new(&format!("/proc/{pid}")).exists())
    );
    toggle_details(&conn, window)?;
    let responsive = capture(&conn, window, "responsive-during-task")?;
    assert_ne!(
        before, responsive,
        "rendered content must respond during active execution"
    );
    assert!(
        producers
            .iter()
            .all(|pid| std::path::Path::new(&format!("/proc/{pid}")).exists())
    );
    native_close(&conn, window)?;
    successful_exit(&mut app)?;
    assert!(
        producers
            .iter()
            .all(|pid| !std::path::Path::new(&format!("/proc/{pid}")).exists())
    );
    assert_eq!(std::fs::read(app.1.join("sentinel"))?, b"user content");
    Ok(())
}

/// Writes a format-2 recent-projects snapshot (most recent first) into an
/// isolated state directory: path, opening time (0 = unknown) and pin.
fn seed_recents(state: &std::path::Path, entries: &[(&std::path::Path, u64, bool)]) -> Result {
    let directory = state.join("ox");
    std::fs::create_dir_all(&directory)?;
    let mut bytes = b"OXRECENT".to_vec();
    bytes.extend_from_slice(&2_u32.to_le_bytes());
    bytes.extend_from_slice(&u32::try_from(entries.len())?.to_le_bytes());
    for (path, opened, pinned) in entries {
        let text = path.to_str().ok_or("fixture path is UTF-8")?;
        bytes.extend_from_slice(&u32::try_from(text.len())?.to_le_bytes());
        bytes.extend_from_slice(text.as_bytes());
        bytes.extend_from_slice(&opened.to_le_bytes());
        bytes.push(u8::from(*pinned));
    }
    std::fs::write(directory.join("recent-projects.v1"), bytes)?;
    Ok(())
}
/// Small real projects: languages by file size and an optional Git branch.
fn redesign_projects(root: &std::path::Path) -> Result<Vec<std::path::PathBuf>> {
    let write = |relative: &str, bytes: usize| -> Result {
        let path = root.join(relative);
        std::fs::create_dir_all(path.parent().ok_or("fixture parent")?)?;
        std::fs::write(path, "x".repeat(bytes))?;
        Ok(())
    };
    write("ox-demo/src/main.rs", 9_000)?;
    write("ox-demo/src/lib.rs", 4_000)?;
    write("ox-demo/README.md", 2_000)?;
    write("ox-demo/Cargo.toml", 600)?;
    write("ox-demo/scripts/build.py", 1_400)?;
    write("ox-demo/target/debug/ignored.rs", 50_000)?;
    write("site/src/app.ts", 6_000)?;
    write("site/src/style.css", 2_500)?;
    write("site/package.json", 700)?;
    write("notes/index.md", 3_000)?;
    std::fs::create_dir_all(root.join("ox-demo/.git"))?;
    std::fs::write(
        root.join("ox-demo/.git/HEAD"),
        b"ref: refs/heads/development\n",
    )?;
    std::fs::create_dir_all(root.join("site/.git"))?;
    std::fs::write(root.join("site/.git/HEAD"), b"ref: refs/heads/main\n")?;
    Ok(["ox-demo", "site", "notes"]
        .iter()
        .map(|name| root.join(name))
        .collect())
}
fn press(conn: &RustConnection, keysym: u32, count: usize) -> Result {
    for _ in 0..count {
        key(conn, keysym)?;
        thread::sleep(Duration::from_millis(60));
    }
    thread::sleep(Duration::from_millis(250));
    Ok(())
}
fn resize(conn: &RustConnection, window: Window, width: u32, height: u32) -> Result {
    conn.configure_window(
        window,
        &ConfigureWindowAux::new().width(width).height(height),
    )?
    .check()?;
    conn.flush()?;
    wait_until(|| {
        let g = conn.get_geometry(window)?.reply()?;
        Ok(u32::from(g.width) == width && u32::from(g.height) == height)
    })?;
    thread::sleep(Duration::from_millis(400));
    Ok(())
}
/// Moves the pointer onto the context bar so hover never selects a row and
/// the inspector follows keyboard focus only.
fn park_pointer(conn: &RustConnection, window: Window) -> Result {
    park_pointer_at(conn, window, 320, 20)
}
fn park_pointer_at(conn: &RustConnection, window: Window, x: i16, y: i16) -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;
    let root = conn.get_geometry(window)?.reply()?.root;
    let target = conn.translate_coordinates(window, root, x, y)?.reply()?;
    conn.xtest_fake_input(
        MOTION_NOTIFY_EVENT,
        0,
        0,
        root,
        target.dst_x,
        target.dst_y,
        0,
    )?
    .check()?;
    conn.flush()?;
    thread::sleep(Duration::from_millis(150));
    Ok(())
}
const TAB: u32 = 0xff09;
const ENTER: u32 = 0xff0d;
const ESCAPE: u32 = 0xff1b;
/// REDESIGN-DESKTOP-20261212: S01, S12 and S13 in each theme and size,
/// driven only by keyboard so focus order is exercised as rendered.
#[test]
#[ignore = "requires a dedicated X11 session at scale 1 and native pixel capture"]
#[expect(
    clippy::too_many_lines,
    reason = "one native acceptance journey kept in a single sequence"
)]
fn redesigned_surfaces_rendered_by_keyboard() -> Result {
    // The pointer starts over the window; park it on the context bar before
    // any launch so hover never selects a row (windows open at the origin).
    {
        use x11rb::protocol::xtest::ConnectionExt as _;
        let (conn, screen) = x11rb::connect(None)?;
        let root = conn.setup().roots[screen].root;
        conn.xtest_fake_input(MOTION_NOTIFY_EVENT, 0, 0, root, 320, 20, 0)?
            .check()?;
        conn.flush()?;
    }
    let projects = fixture_directory("redesign-projects")?;
    let paths = redesign_projects(&projects)?;
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)?
        .as_secs();
    let missing = projects.join("removed-project");
    for (width, height) in [(1600_u32, 1000_u32), (1024, 768)] {
        for (theme, label) in [(0_usize, "claro"), (1, "escuro"), (2, "alto-contraste")] {
            let state = fixture_directory("redesign-state")?;
            // Only readable projects here: whichever row the pointer hovers,
            // the controls stay the same; the unavailable folder is observed
            // by keyboard in the focus session below.
            seed_recents(
                &state,
                &[
                    (&paths[0], now - 300, true),
                    (&paths[1], now - 2 * 86_400, false),
                    (&paths[2], now - 40 * 86_400, false),
                ],
            )?;
            let workspace = fixture_directory("redesign-workspace")?;
            let (mut app, conn, window) = launch_with_state(
                std::path::Path::new(env!("CARGO_BIN_EXE_ox")),
                &workspace,
                state,
            )?;
            wait_until(|| {
                Ok(conn.get_window_attributes(window)?.reply()?.map_state == MapState::VIEWABLE)
            })?;
            resize(&conn, window, width, height)?;
            conn.set_input_focus(InputFocus::POINTER_ROOT, window, x11rb::CURRENT_TIME)?
                .check()?;
            park_pointer(&conn, window)?;
            thread::sleep(Duration::from_millis(1_200));
            let size = format!("{width}x{height}");
            // Unset start focus: Plugins, Settings.
            press(&conn, TAB, 2)?;
            press(&conn, ENTER, 1)?;
            if theme > 0 {
                // Focus opens on Geral e aparência; six tree entries follow.
                press(&conn, TAB, 7 + theme)?;
                press(&conn, ENTER, 1)?;
                capture(&conn, window, &format!("{size}-{label}-s13-preview"))?;
                // Remaining cards, density x2, motion, Cancel, then Aplicar:
                // the window stays, Aplicar leaves the order and focus goes to OK.
                press(&conn, TAB, 7 - theme)?;
                capture(&conn, window, &format!("{size}-{label}-s13-foco-aplicar"))?;
                press(&conn, ENTER, 1)?;
                capture(&conn, window, &format!("{size}-{label}-s13-aplicado"))?;
                // OK (activated below) keeps the applied theme and returns
                // to the start screen.
            } else {
                // Preview the dark theme, then Cancelar (five stops later:
                // high-contrast card, density x2, motion, Cancelar) discards it;
                // the S01 capture below must still be light.
                press(&conn, TAB, 8)?;
                press(&conn, ENTER, 1)?;
                capture(
                    &conn,
                    window,
                    &format!("{size}-{label}-s13-cancelar-previa"),
                )?;
                press(&conn, TAB, 5)?;
                capture(&conn, window, &format!("{size}-{label}-s13-foco-cancelar"))?;
            }
            press(&conn, ENTER, 1)?;
            // Back on S01; focus is on Abrir pasta (273).
            capture(&conn, window, &format!("{size}-{label}-s01"))?;
            // Abrir projeto (285) shows the primary focus ring.
            press(&conn, TAB, 1)?;
            capture(&conn, window, &format!("{size}-{label}-s01-foco-abrir"))?;
            // 286, 275, then Settings.
            press(&conn, TAB, 3)?;
            press(&conn, ENTER, 1)?;
            capture(&conn, window, &format!("{size}-{label}-s13-geral"))?;
            press(&conn, TAB, 1)?;
            press(&conn, ENTER, 1)?;
            capture(&conn, window, &format!("{size}-{label}-s13-teclado"))?;
            for page in ["modelos", "agentes", "permissoes", "execucao"] {
                press(&conn, TAB, 1)?;
                press(&conn, ENTER, 1)?;
                capture(&conn, window, &format!("{size}-{label}-s13-{page}"))?;
            }
            press(&conn, ESCAPE, 1)?;
            // Back on S01 at Abrir pasta: 285, 286, then Plugins.
            press(&conn, TAB, 3)?;
            press(&conn, ENTER, 1)?;
            thread::sleep(Duration::from_millis(400));
            capture(&conn, window, &format!("{size}-{label}-s12"))?;
            // From the navigation button, 29 stops reach the last plugin tab
            // (PLUGIN_TAB_STOPS in ox-ui), revealed when the layout scrolls.
            press(&conn, TAB, 29)?;
            thread::sleep(Duration::from_millis(400));
            capture(&conn, window, &format!("{size}-{label}-s12-foco-aba"))?;
            native_close(&conn, window)?;
            successful_exit(&mut app)?;
        }
    }
    // Keyboard focus on the first recent row, from a fresh window.
    for (width, height) in [(1600_u32, 1000_u32), (1024, 768)] {
        let state = fixture_directory("redesign-state")?;
        seed_recents(
            &state,
            &[
                (&paths[0], now - 300, true),
                (&paths[1], now - 2 * 86_400, false),
                (&paths[2], now - 40 * 86_400, false),
                (&missing, 0, false),
            ],
        )?;
        let workspace = fixture_directory("redesign-workspace")?;
        let (mut app, conn, window) = launch_with_state(
            std::path::Path::new(env!("CARGO_BIN_EXE_ox")),
            &workspace,
            state,
        )?;
        wait_until(|| {
            Ok(conn.get_window_attributes(window)?.reply()?.map_state == MapState::VIEWABLE)
        })?;
        resize(&conn, window, width, height)?;
        conn.set_input_focus(InputFocus::POINTER_ROOT, window, x11rb::CURRENT_TIME)?
            .check()?;
        park_pointer(&conn, window)?;
        thread::sleep(Duration::from_millis(1_200));
        // Plugins, Settings, filter, then the first (pinned) row.
        press(&conn, TAB, 4)?;
        capture(
            &conn,
            window,
            &format!("{width}x{height}-claro-s01-row-focus"),
        )?;
        // Nine more stops reach the unavailable folder's row (open, pin and
        // remove for each earlier row); its inspector explains the failure.
        press(&conn, TAB, 9)?;
        thread::sleep(Duration::from_millis(600));
        capture(
            &conn,
            window,
            &format!("{width}x{height}-claro-s01-indisponivel"),
        )?;
        native_close(&conn, window)?;
        successful_exit(&mut app)?;
    }
    // Empty history: honest empty states at both sizes.
    for (width, height) in [(1600_u32, 1000_u32), (1024, 768)] {
        let (mut app, conn, window) = launch()?;
        wait_until(|| {
            Ok(conn.get_window_attributes(window)?.reply()?.map_state == MapState::VIEWABLE)
        })?;
        resize(&conn, window, width, height)?;
        thread::sleep(Duration::from_millis(600));
        capture(&conn, window, &format!("{width}x{height}-claro-s01-vazio"))?;
        native_close(&conn, window)?;
        successful_exit(&mut app)?;
    }
    Ok(())
}

/// `tema:<escuro|contraste>`: from Settings (focus on Geral e aparência),
/// applies the theme by keyboard, captures S13 and S12 in it and returns to
/// S01 through the go-to field.
fn capture_theme(
    conn: &RustConnection,
    window: Window,
    size: &str,
    variant: &str,
    height: u32,
) -> Result {
    // Focus opens on Geral e aparência (710): six tree entries, then
    // the theme cards; Aplicar keeps Settings open with focus on OK.
    let card = match variant {
        "escuro" => 1,
        "contraste" => 2,
        other => return Err(format!("unknown theme variant {other}").into()),
    };
    press(conn, TAB, 7 + card)?;
    press(conn, ENTER, 1)?;
    press(conn, TAB, 2 - card + 5)?;
    press(conn, ENTER, 1)?;
    thread::sleep(Duration::from_millis(400));
    park_pointer_at(
        conn,
        window,
        900,
        i16::try_from(height.saturating_sub(10)).unwrap_or(600),
    )?;
    thread::sleep(Duration::from_millis(300));
    capture(conn, window, &format!("{size}-s13-{variant}"))?;
    // From OK, Tab wraps through close, search and the tree to
    // Plugins (718), which opens S12 keeping the applied theme.
    press(conn, TAB, 9)?;
    press(conn, ENTER, 1)?;
    thread::sleep(Duration::from_millis(600));
    park_pointer_at(
        conn,
        window,
        900,
        i16::try_from(height.saturating_sub(10)).unwrap_or(600),
    )?;
    thread::sleep(Duration::from_millis(300));
    capture(conn, window, &format!("{size}-s12-{variant}"))?;
    // The tool panel and S02 in the same theme, through the go-to field.
    for (code, name) in [("problemas", "s12-dock"), ("s02", "s02")] {
        press(conn, ENTER, 1)?;
        thread::sleep(Duration::from_millis(300));
        type_ascii(conn, code)?;
        press(conn, ENTER, 1)?;
        thread::sleep(Duration::from_millis(600));
        park_pointer_at(
            conn,
            window,
            900,
            i16::try_from(height.saturating_sub(10)).unwrap_or(600),
        )?;
        thread::sleep(Duration::from_millis(300));
        capture(conn, window, &format!("{size}-{name}-{variant}"))?;
    }
    // S02 keeps focus in its name field, where typed codes would land:
    // Escape returns to S01 instead.
    press(conn, ESCAPE, 1)?;
    thread::sleep(Duration::from_millis(600));
    Ok(())
}

/// REDESIGN-CANVAS-20261212: one capture per surface, reached through the
/// go-to palette (Ctrl+K, code, Enter) from a fresh window, for side-by-side
/// comparison with the canvas renders. `OX_CANVAS_SCENES` (comma-separated
/// codes, default `s01,s02,s12,s13`) and `OX_CANVAS_SIZE` (default
/// `1600x1000`) select the scenes; `OX_DEMO` passes through to the app.
#[test]
#[ignore = "requires a dedicated X11 session at scale 1 and native pixel capture"]
fn canvas_scenes_rendered() -> Result {
    {
        use x11rb::protocol::xtest::ConnectionExt as _;
        let (conn, screen) = x11rb::connect(None)?;
        let root = conn.setup().roots[screen].root;
        conn.xtest_fake_input(MOTION_NOTIFY_EVENT, 0, 0, root, 320, 20, 0)?
            .check()?;
        conn.flush()?;
    }
    let scenes = std::env::var("OX_CANVAS_SCENES").unwrap_or_else(|_| "s01,s02,s12,s13".into());
    let size = std::env::var("OX_CANVAS_SIZE").unwrap_or_else(|_| "1600x1000".into());
    let (width, height) = size.split_once('x').ok_or("OX_CANVAS_SIZE is WxH")?;
    let (width, height): (u32, u32) = (width.parse()?, height.parse()?);
    let projects = fixture_directory("canvas-projects")?;
    let paths = redesign_projects(&projects)?;
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)?
        .as_secs();
    for scene in scenes.split(',').map(str::trim).filter(|s| !s.is_empty()) {
        let (code, variant) = scene.split_once(':').unwrap_or((scene, ""));
        let state = fixture_directory("canvas-state")?;
        if variant != "vazio" {
            seed_recents(
                &state,
                &[
                    (&paths[0], now - 300, true),
                    (&paths[1], now - 2 * 86_400, false),
                    (&paths[2], now - 40 * 86_400, false),
                ],
            )?;
        }
        let workspace = fixture_directory("canvas-workspace")?;
        let (mut app, conn, window) = launch_with_state(
            std::path::Path::new(env!("CARGO_BIN_EXE_ox")),
            &workspace,
            state,
        )?;
        wait_until(|| {
            Ok(conn.get_window_attributes(window)?.reply()?.map_state == MapState::VIEWABLE)
        })?;
        resize(&conn, window, width, height)?;
        conn.set_input_focus(InputFocus::POINTER_ROOT, window, x11rb::CURRENT_TIME)?
            .check()?;
        park_pointer(&conn, window)?;
        thread::sleep(Duration::from_millis(1_200));
        if code != "s01" {
            if std::env::var_os("OX_CANVAS_BASELINE").is_some() {
                // Pre-redesign start screen: Plugins, then Settings.
                press(&conn, TAB, if code == "s13" { 2 } else { 1 })?;
            } else {
                // The hub's first control is the go-to field: Enter opens the
                // palette, which takes the surface code.
                press(&conn, TAB, 1)?;
                press(&conn, ENTER, 1)?;
                thread::sleep(Duration::from_millis(300));
                // `tema:<variante>` starts in Settings to apply the theme.
                type_ascii(&conn, if code == "tema" { "s13" } else { code })?;
            }
            press(&conn, ENTER, 1)?;
            thread::sleep(Duration::from_millis(600));
        }
        if variant == "dock" {
            // After the palette the focus rests on the go-to field again.
            press(&conn, ENTER, 1)?;
            thread::sleep(Duration::from_millis(300));
            type_ascii(&conn, "problemas")?;
            press(&conn, ENTER, 1)?;
            thread::sleep(Duration::from_millis(400));
        }
        // Settings pages: focus opens on the tree entry of Geral e aparência;
        // the next pages follow in tree order (teclado, modelos, agentes,
        // permissoes, execucao).
        if let Some(steps) = ["teclado", "modelos", "agentes", "permissoes", "execucao"]
            .iter()
            .position(|page| *page == variant)
        {
            press(&conn, TAB, steps + 1)?;
            press(&conn, ENTER, 1)?;
            thread::sleep(Duration::from_millis(400));
        }
        if code == "tema" {
            capture_theme(&conn, window, &size, variant, height)?;
        }
        if code == "s01" && variant != "vazio" {
            // The canvas inspects the first (pinned) row: hovering it undoes
            // any selection made while the window was resized under the
            // pointer, before the pointer rests on the status bar.
            park_pointer_at(&conn, window, 300, 270)?;
            thread::sleep(Duration::from_millis(300));
        }
        // Rest the pointer on the passive status bar so no hover shows.
        park_pointer_at(
            &conn,
            window,
            i16::try_from(width / 2).unwrap_or(400),
            i16::try_from(height.saturating_sub(10)).unwrap_or(600),
        )?;
        thread::sleep(Duration::from_millis(300));
        let name = if variant.is_empty() {
            format!("{size}-{code}")
        } else {
            format!("{size}-{code}-{variant}")
        };
        capture(&conn, window, &name)?;
        native_close(&conn, window)?;
        successful_exit(&mut app)?;
    }
    Ok(())
}
