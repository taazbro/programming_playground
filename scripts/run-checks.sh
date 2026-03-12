#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

FULL_RUN=0

usage() {
    cat <<USAGE
Usage: scripts/run-checks.sh [--full]

Checks performed:
  - Python lint + bytecode compile checks
  - C++ syntax checks (uses Homebrew LLVM when available)
  - XML validation for JavaFX FXML

Optional environment variables:
  CHECK_NETWORK=1  Enable network-dependent runtime checks in --full mode
  CHECK_GUI=1      Enable GUI/interactive runtime checks in --full mode
USAGE
}

for arg in "$@"; do
    case "$arg" in
        --full)
            FULL_RUN=1
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "[error] Unknown argument: $arg" >&2
            usage
            exit 1
            ;;
    esac
done

log() {
    printf '[check] %s\n' "$*"
}

warn() {
    printf '[warn] %s\n' "$*" >&2
}

command_exists() {
    command -v "$1" >/dev/null 2>&1
}

run_python_checks() {
    if ! command_exists python3; then
        echo "[error] python3 is required." >&2
        exit 1
    fi

    if command_exists ruff; then
        log "Running ruff lint checks"
        ruff check python-assignments generated-outputs/data-files/wordPatterns.py
    else
        warn "ruff not found; skipping lint checks"
    fi

    log "Running Python bytecode compile checks"
    python3 -m compileall -q python-assignments generated-outputs/data-files/wordPatterns.py

    if [ "$FULL_RUN" -eq 1 ]; then
        log "Running non-interactive Python runtime smoke tests"
        python3 python-assignments/05-data-visualization/Assignment_4_rain.py >/dev/null
        MPLBACKEND=Agg python3 python-assignments/05-data-visualization/visualizing_data.py >/dev/null
        python3 python-assignments/06-web-apis-and-databases/Discussion_8.py >/dev/null
        python3 python-assignments/09-advanced-cryptography/publicKeyCipher.py >/dev/null

        if [ "${CHECK_NETWORK:-0}" = "1" ]; then
            log "Running network-dependent smoke test"
            python3 python-assignments/06-web-apis-and-databases/Assignment_7.py >/dev/null
        else
            warn "Skipping network-dependent test (set CHECK_NETWORK=1 to enable)"
        fi

        if [ "${CHECK_GUI:-0}" = "1" ]; then
            log "Running GUI/interactive smoke tests"
            printf '4\n' | python3 python-assignments/07-image-processing/Assignment_3_Image_Processing.py >/dev/null
            AUTO_EXIT_SECONDS=2 SDL_VIDEODRIVER=dummy python3 python-assignments/08-game-development/Assignment_9.py >/dev/null
            AUTO_EXIT_SECONDS=2 SDL_VIDEODRIVER=dummy python3 python-assignments/08-game-development/mousebutton.py >/dev/null
        else
            warn "Skipping GUI/interactive tests (set CHECK_GUI=1 to enable)"
        fi
    fi
}

run_cpp_checks() {
    local cxx
    local -a cxx_flags

    if [ -x /opt/homebrew/opt/llvm/bin/clang++ ]; then
        cxx="/opt/homebrew/opt/llvm/bin/clang++"
        cxx_flags=("-std=c++17" "-nostdinc++" "-isystem" "/opt/homebrew/opt/llvm/include/c++/v1")
        log "Using Homebrew LLVM clang++ for C++ checks"
    elif command_exists clang++; then
        cxx="$(command -v clang++)"
        cxx_flags=("-std=c++17")
        warn "Using system clang++ (may fail if CLT C++ headers are incomplete)"
    elif command_exists g++; then
        cxx="$(command -v g++)"
        cxx_flags=("-std=c++17")
        warn "Using system g++ fallback"
    else
        warn "No C++ compiler found; skipping C++ checks"
        return
    fi

    local cpp_files=(
        "cpp-assignments/01-introduction/start.cpp"
        "cpp-assignments/02-encryption-algorithms/A01.cpp"
        "cpp-assignments/02-encryption-algorithms/A01-2.cpp"
        "cpp-assignments/02-encryption-algorithms/A01-3.cpp"
    )

    log "Running C++ syntax checks"
    for file in "${cpp_files[@]}"; do
        "$cxx" "${cxx_flags[@]}" -fsyntax-only "$file"
    done

    log "Running matrix.h include check"
    local tmp_cpp
    tmp_cpp="$(mktemp /tmp/matrix_check.XXXXXX.cpp)"
    cat >"$tmp_cpp" <<'CPP'
#include "cpp-assignments/03-linear-algebra/matrix.h"
int main() {
    int a[3] = {1, 2, 3};
    int b[3] = {4, 5, 6};
    int c[3] = {0, 0, 0};
    return cross(a, b, c) ? 0 : 1;
}
CPP
    "$cxx" "${cxx_flags[@]}" -I. -fsyntax-only "$tmp_cpp"
    rm -f "$tmp_cpp"
}

run_xml_checks() {
    if command_exists xmllint; then
        log "Running XML validation"
        xmllint --noout java-assignments/01-gui-applications/calculator_fxml.txt
    else
        warn "xmllint not found; skipping XML validation"
    fi
}

log "Starting repository checks"
run_python_checks
run_cpp_checks
run_xml_checks
log "All configured checks completed successfully"
