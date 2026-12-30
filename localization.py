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
    set_language(preferred_language(settings, GLib.get_language_names()))


_tables = []


def translated_table(factory):
    """Keep imported label dictionaries current, including tables built from other tables."""
    table = factory()
    _tables.append((table, factory))
    return table


def set_language(code):
    os.environ["MINOTAURUS_GUI_LANGUAGE"] = code
    os.environ["LANGUAGE"] = code
    global ENGLISH
    ENGLISH = code == "en"
    for table, factory in _tables:
        table.update(factory())


ENGLISH = os.environ.get("MINOTAURUS_GUI_LANGUAGE") == "en"


def tr(ru, en):
    return en if ENGLISH else ru


class Text(str):
    """A display string that retains both translations for later language changes."""

    def __new__(cls, ru, en):
        text = super().__new__(cls, tr(ru, en))
        text.translations = (ru, en)
        return text

    def current(self):
        return tr(*self.translations)

    def format(self, *args, **kwargs):
        return Text(*(s.format(*args, **kwargs) for s in self.translations))

    def __getnewargs__(self):
        return self.translations


class Bindings:
    """Translations owned by one window. Replacing a status also replaces its translation."""

    def __init__(self):
        self.texts = {}
        self.callbacks = []

    def set(self, widget, prop, text):
        key = (widget, prop)
        if isinstance(text, Text):
            self.texts[key] = text
            text = text.current()
        else:
            self.texts.pop(key, None)
        widget.set_property(prop, text)

    def label(self, text, **kwargs):
        from gi.repository import Gtk

        label = Gtk.Label(**kwargs)
        self.set(label, "label", text)
        return label

    def name(self, widget, text):
        self.set(widget.get_accessible(), "accessible-name", text)

    def tooltip(self, widget, text):
        self.set(widget, "tooltip-text", text)

    def refresh(self):
        for (widget, prop), text in self.texts.items():
            widget.set_property(prop, text.current())
        for callback in self.callbacks:
            callback()
