"""Language selection for the GTK app and its build workers."""

import json
import os
from pathlib import Path


def preferred_language(settings, locales):
    if isinstance(settings, dict) and settings.get("language") in ("ru", "en"):
        return settings["language"]
    return "ru" if locales and locales[0].lower().startswith("ru") else "en"


def configure_gui_language():
    # Resolve before importing Gtk and constructing module-level label tables.
    try:
        from gi.repository import GLib
    except ImportError:
        return
    path = Path(GLib.get_user_config_dir()) / "minotaurus" / "settings.json"
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        settings = {}
    code = preferred_language(settings, GLib.get_language_names())
    os.environ["MINOTAURUS_GUI_LANGUAGE"] = code
    os.environ["LANGUAGE"] = code
    global ENGLISH
    ENGLISH = code == "en"


ENGLISH = os.environ.get("MINOTAURUS_GUI_LANGUAGE") == "en"


def tr(ru, en):
    return en if ENGLISH else ru
