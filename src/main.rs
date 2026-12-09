mod browse;
mod frame;
mod menu;
mod pack;
mod sdl;

use browse::{Browse, ROWS};
use frame::Frame;
use menu::{Action, Menu};
use pack::Pack;
use sdl::{Event, Video};
use std::path::PathBuf;
use std::process::ExitCode;
use std::time::Instant;

enum Screen {
    Home,
    List,
    Detail,
    Error,
}

fn run() -> Result<(), String> {
    let start = Instant::now();
    let root = std::env::var_os("MINPOKE_DATA_ROOT").map(PathBuf::from);
    let mut id = "firered".to_string();
    // The flag previews the MY285 layout on desktop using the same renderer.
    let miyoo = cfg!(all(target_os = "linux", target_arch = "arm"));
    let mut preview_large = false;
    let mut args = std::env::args();
    args.next();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--560p" if !miyoo => preview_large = true,
            "--pack" => id = args.next().ok_or("--pack requires a pack ID")?,
            _ => return Err(format!("Unknown argument {arg}")),
        }
    }
    let large = if miyoo {
        let enabled = std::env::var_os("USERDATA_PATH")
            .is_some_and(|path| std::path::Path::new(&path).join("enable-560p").is_file());
        enabled
            && std::fs::read_to_string("/sys/class/graphics/fb0/modes")
                .is_ok_and(|modes| modes.contains("752x560p"))
    } else {
        preview_large
    };
    let (width, height) = if large { (752, 560) } else { (640, 480) };
    let version = env!("CARGO_PKG_VERSION");
    eprintln!("MinPoke {version}: requesting {width}x{height}");
    let mut video = Video::open(width, height)?;
    let mut frame = Frame::new(video.dimensions());
    let mut menu = Menu::default();
    let mut screen = Screen::Home;
    let mut browse = None;
    let mut opening = None;
    let mut first_frame = true;
    let mut redraw = true;

    loop {
        if redraw {
            match (&screen, &browse) {
                (Screen::Home, _) => frame.draw(&menu, version, miyoo),
                (Screen::List, Some(list)) => frame.draw_list(list, miyoo),
                (Screen::Detail, Some(list)) => frame.draw_detail(list, miyoo),
                _ => frame.draw_error(miyoo),
            }
            video.present(&mut frame)?;
            if first_frame {
                eprintln!(
                    "Home frame: {:.2} ms",
                    start.elapsed().as_secs_f64() * 1000.0
                );
                first_frame = false;
            }
            if let Some(timer) = opening.take() {
                let timer: Instant = timer;
                eprintln!(
                    "First Pokédex frame: {:.2} ms",
                    timer.elapsed().as_secs_f64() * 1000.0
                );
                if let Ok(status) = std::fs::read_to_string("/proc/self/status") {
                    if let Some(peak) = status.lines().find(|line| line.starts_with("VmHWM:")) {
                        eprintln!("{peak}");
                    }
                }
            }
        }
        redraw = match video.wait(miyoo)? {
            Event::Action(action) => {
                match (&screen, &mut browse, action) {
                    (Screen::Home, cached, Action::Accept) if menu.selected == 0 => {
                        menu.activated = None;
                        if cached.is_none() {
                            let timer = Instant::now();
                            let pack = root
                                .as_deref()
                                .filter(|path| path.is_absolute())
                                .ok_or_else(|| {
                                    "Set MINPOKE_DATA_ROOT to the absolute app data directory"
                                        .into()
                                })
                                .and_then(|path| Pack::load(path, &id));
                            match pack {
                                Ok(pack) => {
                                    *cached = Some(Browse::new(pack));
                                    opening = Some(timer);
                                }
                                Err(error) => eprintln!("Failed to load pack {id:?}: {error}"),
                            }
                        }
                        screen = if cached.is_some() {
                            Screen::List
                        } else {
                            Screen::Error
                        };
                    }
                    (Screen::Home, _, action) => {
                        if menu.apply(action) {
                            return Ok(());
                        }
                    }
                    (Screen::List, Some(list), action) => match action {
                        Action::Up => list.move_by(-1),
                        Action::Down => list.move_by(1),
                        Action::PageUp => list.move_by(-(ROWS as isize)),
                        Action::PageDown => list.move_by(ROWS as isize),
                        Action::Scope => list.cycle_scope(),
                        Action::Order => list.toggle_order(),
                        Action::Accept => screen = Screen::Detail,
                        Action::Back => screen = Screen::Home,
                    },
                    (Screen::Detail, _, Action::Back) => screen = Screen::List,
                    (Screen::Error, _, Action::Back) => screen = Screen::Home,
                    _ => {}
                }
                true
            }
            Event::Redraw => true,
            Event::Quit => return Ok(()),
            Event::Ignored => false,
        };
    }
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("MinPoke: {error}");
            ExitCode::FAILURE
        }
    }
}
