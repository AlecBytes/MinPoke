mod frame;
mod menu;
mod sdl;

use frame::Frame;
use menu::Menu;
use sdl::{Event, Video};
use std::process::ExitCode;

fn run() -> Result<(), String> {
    // The flag previews the MY285 layout on desktop using the same renderer.
    let miyoo = cfg!(all(target_os = "linux", target_arch = "arm"));
    let large = if miyoo {
        let enabled = std::env::var_os("USERDATA_PATH")
            .is_some_and(|path| std::path::Path::new(&path).join("enable-560p").is_file());
        enabled
            && std::fs::read_to_string("/sys/class/graphics/fb0/modes")
                .is_ok_and(|modes| modes.contains("752x560p"))
    } else {
        std::env::args_os().nth(1).as_deref() == Some(std::ffi::OsStr::new("--560p"))
    };
    let (width, height) = if large { (752, 560) } else { (640, 480) };
    let version = env!("CARGO_PKG_VERSION");
    eprintln!("MinPoke {version}: requesting {width}x{height}");
    let mut video = Video::open(width, height)?;
    let mut frame = Frame::new(video.dimensions());
    let mut menu = Menu::default();
    let mut redraw = true;

    loop {
        if redraw {
            frame.draw(&menu, version, miyoo);
            video.present(&mut frame)?;
        }
        redraw = match video.wait(miyoo)? {
            Event::Action(action) => {
                if menu.apply(action) {
                    return Ok(());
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
