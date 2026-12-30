def button_icon(button, name):
    """Keep the text visible and show a theme icon even if GTK hides button images."""
    from gi.repository import Gtk

    theme = Gtk.IconTheme.get_default()
    icon = name + "-symbolic"
    if not theme.has_icon(icon):
        if not theme.has_icon(name):
            return button
        icon = name
    if name == "list-add":
        button.set_label(button.get_label().removeprefix("+ "))
    button.set_image(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON))
    button.set_always_show_image(True)
    return button
