"""Run with the bundled interpreter from the extracted application's directory."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
gi.require_foreign("cairo")
from gi.repository import GdkPixbuf, Gtk

import minotaurus

assert Gtk.init_check()[0]
assert GdkPixbuf.Pixbuf.new_from_file("assets/logo.svg").get_width() > 0
command = [str(Path(sys.executable).with_name("pythonw.exe")),
           str(Path("minotaurus.py").resolve()), "--gui-progress", "--seed", "42", "--floors", "1"]
process, staging = minotaurus._start_gui_build(command)
with staging:
    output, _ = process.communicate(timeout=180)
    if process.returncode or "MINOTAURUS_RESULT " not in output:
        raise RuntimeError(output[-2000:])
    result = json.loads(output.split("MINOTAURUS_RESULT ", 1)[1])
    assert result["blocks"]
    assert (Path(result["path"]) / "pack.mcmeta").is_file()
