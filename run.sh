#!/usr/bin/env bash
set -e

dir=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ ! -f "$dir/minotaurus.py" ]]; then
    echo "Распакуйте весь ZIP-архив и оставьте run.sh рядом с minotaurus.py." >&2
    exit 1
fi

# Системный Python видит пакеты GTK, установленные дистрибутивом.
find_python() {
    local candidate
    for candidate in /usr/bin/python3 "$(command -v python3 || true)"; do
        if [[ -x "$candidate" ]] && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
            python=$candidate
            return 0
        fi
    done
    return 1
}

check_dependencies() {
    if ! find_python; then
        echo "Нужен Python 3.10 или новее." >&2
        return 1
    fi
    if (( $# == 0 )) && ! "$python" -c 'import gi
gi.require_version("Gtk", "3.0")
gi.require_foreign("cairo")
from gi.repository import Gtk, Pango' 2>/dev/null; then
        echo "Для окна нужны GTK 3, PyGObject и поддержка Cairo. Для запуска без окна выполните bash run.sh --cli." >&2
        return 1
    fi
}

if ! check_dependencies "$@"; then
    command -v apt-get >/dev/null || exit 1
    packages=(python3)
    if (( $# == 0 )); then
        packages+=(python3-gi python3-gi-cairo gir1.2-gtk-3.0 libgl1)
    fi
    echo "Команда установки для Ubuntu и Debian — sudo apt-get install ${packages[*]}" >&2
    [[ -t 0 ]] || exit 1
    read -r -p "Установить сейчас? [д/N] " answer
    [[ $answer == [дДyY] ]] || exit 1
    sudo apt-get install "${packages[@]}"
    check_dependencies "$@"
fi

if (( $# == 0 )); then
    # Терминал может закрыться ещё до запуска дочернего процесса.
    trap '' HUP
    log_dir="${XDG_STATE_HOME:-$HOME/.local/state}/minotaurus"
    mkdir -p "$log_dir"
    setsid "$python" "$dir/minotaurus.py" </dev/null >"$log_dir/run.log" 2>&1 &
    exit 0
fi

exec "$python" "$dir/minotaurus.py" "$@"
