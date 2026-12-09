fn main() {
    println!("cargo:rerun-if-env-changed=MINPOKE_SDL_LIB_DIR");
    if let Some(path) = std::env::var_os("MINPOKE_SDL_LIB_DIR") {
        println!("cargo:rustc-link-search=native={}", path.to_string_lossy());
    }
}
