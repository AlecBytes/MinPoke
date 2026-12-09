#!/bin/sh

PAK_DIR=$(CDPATH= cd -- "$(dirname "$0")" && pwd) || exit 1
LOG="$PAK_DIR/MinPoke.log"
if [ -n "${LOGS_PATH:-}" ] && mkdir -p -- "$LOGS_PATH"; then
    LOG="$LOGS_PATH/MinPoke.txt"
fi

run() {
    printf 'MinPoke launcher (platform=%s, model=%s, firmware=%s)\n' \
        "${PLATFORM:-unknown}" "${MY_MODEL:-unknown}" "${MIYOO_VERSION:-unknown}"
    cd -- "$PAK_DIR" || return 1
    export SDL_HIDE_BATTERY=1
    export MINPOKE_DATA_ROOT="$PAK_DIR/data"
    ./minpoke
    status=$?
    printf 'MinPoke exit status: %s\n' "$status"
    return "$status"
}

if { : > "$LOG"; } 2>/dev/null; then
    run >> "$LOG" 2>&1
else
    printf 'MinPoke: unable to write %s\n' "$LOG" >&2
    run
fi
