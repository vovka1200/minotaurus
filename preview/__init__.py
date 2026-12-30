def button_icon(button, name):
    """Show a theme icon even if GTK hides button images."""
    from gi.repository import Gtk

    theme = Gtk.IconTheme.get_default()
    icon = name + "-symbolic"
    if not theme.lookup_icon(icon, 16, 0):
        if not theme.lookup_icon(name, 16, 0):
            return button
        icon = name
    button.set_image(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON))
    button.set_always_show_image(True)
    return button
