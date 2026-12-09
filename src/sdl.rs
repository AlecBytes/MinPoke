//! Small SDL 1.2 ABI boundary shared by the MinUI fork and desktop SDL.
use crate::{frame::Frame, menu::Action};
use std::ffi::{c_char, c_int, c_void, CStr};
use std::ptr::{null, null_mut, NonNull};

pub enum Event {
    Action(Action),
    Redraw,
    Quit,
    Ignored,
}

#[repr(C)]
struct Surface {
    // Public SDL_Surface prefix. We never access the rest of the C object.
    flags: u32,
    format: *mut c_void,
    width: c_int,
    height: c_int,
}

#[repr(C)]
#[derive(Clone, Copy)]
struct Keysym {
    scancode: u8,
    sym: c_int,
    modifiers: c_int,
    unicode: u16,
}

#[repr(C)]
#[derive(Clone, Copy)]
struct Keyboard {
    kind: u8,
    device: u8,
    state: u8,
    keysym: Keysym,
}

#[repr(C)]
union RawEvent {
    kind: u8,
    key: Keyboard,
    // SDL_Event's other variants can contain pointers. Reserve at least
    // 32 bytes with pointer alignment (SDL 1.2 is 20 on ARM and 24 on x64).
    storage: [usize; 8],
}

#[cfg_attr(
    all(target_os = "linux", target_arch = "arm"),
    link(name = "libSDL-1.2.so.0", kind = "dylib", modifiers = "+verbatim")
)]
#[cfg_attr(not(all(target_os = "linux", target_arch = "arm")), link(name = "SDL"))]
extern "C" {
    fn SDL_Init(flags: u32) -> c_int;
    fn SDL_Quit();
    fn SDL_GetError() -> *const c_char;
    fn SDL_Linked_Version() -> *const [u8; 3];
    fn SDL_VideoDriverName(name: *mut c_char, length: c_int) -> *mut c_char;
    fn SDL_SetVideoMode(w: c_int, h: c_int, depth: c_int, flags: u32) -> *mut Surface;
    fn SDL_ShowCursor(toggle: c_int) -> c_int;
    fn SDL_WM_SetCaption(title: *const c_char, icon: *const c_char);
    fn SDL_WaitEvent(event: *mut RawEvent) -> c_int;
    fn SDL_CreateRGBSurfaceFrom(
        pixels: *mut c_void,
        w: c_int,
        h: c_int,
        depth: c_int,
        pitch: c_int,
        red: u32,
        green: u32,
        blue: u32,
        alpha: u32,
    ) -> *mut Surface;
    fn SDL_FreeSurface(surface: *mut Surface);
    fn SDL_UpperBlit(
        src: *mut Surface,
        srcrect: *mut c_void,
        dst: *mut Surface,
        dstrect: *mut c_void,
    ) -> c_int;
    fn SDL_Flip(surface: *mut Surface) -> c_int;
}

struct Sdl;

impl Drop for Sdl {
    fn drop(&mut self) {
        // SAFETY: SDL is initialized and all application-owned surfaces are gone.
        unsafe { SDL_Quit() };
    }
}

pub struct Video {
    screen: NonNull<Surface>,
    dimensions: (usize, usize),
    _sdl: Sdl,
}

impl Video {
    pub fn open(width: c_int, height: c_int) -> Result<Self, String> {
        const TIMER_AND_VIDEO: u32 = 0x21;
        // SAFETY: called once on the main thread. The Sdl guard quits on all exits.
        unsafe {
            if SDL_Init(TIMER_AND_VIDEO) != 0 {
                let error = sdl_error("SDL_Init");
                SDL_Quit();
                return Err(error);
            }
            let sdl = Sdl;
            SDL_ShowCursor(0);
            SDL_WM_SetCaption(c"MinPoke".as_ptr(), null());
            let screen = NonNull::new(SDL_SetVideoMode(width, height, 16, 0))
                .ok_or_else(|| sdl_error("SDL_SetVideoMode"))?;
            let dimensions = (screen.as_ref().width, screen.as_ref().height);
            if dimensions != (width, height) {
                return Err(format!("SDL returned unexpected surface {dimensions:?}"));
            }
            let version = *SDL_Linked_Version();
            let mut driver_name = [0; 64];
            let driver = SDL_VideoDriverName(driver_name.as_mut_ptr(), 64);
            let driver = if driver.is_null() {
                "unknown".into()
            } else {
                CStr::from_ptr(driver).to_string_lossy()
            };
            let [major, minor, patch] = version;
            eprintln!("SDL {major}.{minor}.{patch} driver={driver}, surface={width}x{height}");
            Ok(Self {
                screen,
                dimensions: (width as usize, height as usize),
                _sdl: sdl,
            })
        }
    }

    pub fn dimensions(&self) -> (usize, usize) {
        self.dimensions
    }

    pub fn present(&mut self, frame: &mut Frame) -> Result<(), String> {
        let (w, h) = self.dimensions;
        assert_eq!((frame.width, frame.height), (w, h));
        // SAFETY: SDL borrows the RGB565 buffer until we free the temporary
        // source surface. It owns the screen until SDL_Quit. Null rects blit
        // the entire source at the origin, with SDL handling the screen format.
        unsafe {
            let src = NonNull::new(SDL_CreateRGBSurfaceFrom(
                frame.pixels.as_mut_ptr().cast(),
                w as c_int,
                h as c_int,
                16,
                (w * size_of::<u16>()) as c_int,
                0xf800,
                0x07e0,
                0x001f,
                0,
            ))
            .ok_or_else(|| sdl_error("SDL_CreateRGBSurfaceFrom"))?;
            let result = SDL_UpperBlit(src.as_ptr(), null_mut(), self.screen.as_ptr(), null_mut());
            SDL_FreeSurface(src.as_ptr());
            if result != 0 {
                return Err(sdl_error("SDL_BlitSurface"));
            }
            if SDL_Flip(self.screen.as_ptr()) != 0 {
                return Err(sdl_error("SDL_Flip"));
            }
        }
        Ok(())
    }

    pub fn wait(&mut self, miyoo: bool) -> Result<Event, String> {
        const ACTIVE: u8 = 1;
        const KEY_DOWN: u8 = 2;
        const QUIT: u8 = 12;
        const EXPOSE: u8 = 17;

        let mut raw = RawEvent { storage: [0; 8] };
        // SAFETY: storage is aligned for SDL_Event, and its tag identifies
        // when the keyboard member was initialized by SDL.
        unsafe {
            if SDL_WaitEvent(&mut raw) == 0 {
                return Err(sdl_error("SDL_WaitEvent"));
            }
            Ok(match raw.kind {
                KEY_DOWN => match raw.key.keysym.sym {
                    273 => Event::Action(Action::Up),                 // Up
                    274 => Event::Action(Action::Down),               // Down
                    276 => Event::Action(Action::Scope),              // Left
                    275 => Event::Action(Action::Order),              // Right
                    101 if miyoo => Event::Action(Action::PageUp),    // E (L1)
                    116 if miyoo => Event::Action(Action::PageDown),  // T (R1)
                    280 if !miyoo => Event::Action(Action::PageUp),   // Page Up
                    281 if !miyoo => Event::Action(Action::PageDown), // Page Down
                    32 => Event::Action(Action::Accept),              // Space (A)
                    306 if miyoo => Event::Action(Action::Back),      // Left Ctrl (B)
                    13 if !miyoo => Event::Action(Action::Accept),    // Return
                    27 if !miyoo => Event::Action(Action::Back),      // Escape
                    _ => Event::Ignored,
                },
                ACTIVE | EXPOSE => Event::Redraw,
                QUIT => Event::Quit,
                _ => Event::Ignored,
            })
        }
    }
}

fn sdl_error(operation: &str) -> String {
    // SAFETY: SDL_GetError returns SDL's NUL-terminated error buffer.
    let message = unsafe { CStr::from_ptr(SDL_GetError()) };
    format!("{operation}: {}", message.to_string_lossy())
}
