import unittest

import minotaurus as maze


class GuiFieldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import gi
            gi.require_version("Gtk", "3.0")
            from gi.repository import Gtk
        except (ImportError, ValueError):
            raise unittest.SkipTest("GTK 3 unavailable")
        if not Gtk.init_check()[0]:
            raise unittest.SkipTest("Display unavailable")
        cls.Gtk = Gtk

    def test_fortress_stairs_follow_walls_and_restore_choice(self):
        panel, controls = maze._appearance_controls(self.Gtk, None, self.Gtk.Entry(), "Seed")
        self.addCleanup(panel.destroy)
        stairs = controls["stairs"]
        stairs.set_active_id("spruce")
        controls["structure"].set_active_id("dark_fortress")
        self.assertFalse(stairs.get_sensitive())
        self.assertEqual(stairs.get_active_text(), maze.STONE_BLOCKS["nether_bricks"])
        for structure in ("palace", "castle", "dungeon"):
            controls["structure"].set_active_id(structure)
            self.assertTrue(stairs.get_sensitive())
            self.assertEqual(stairs.get_active_text(), maze.WOOD_TYPES["spruce"])

    def test_caption_follows_text_even_after_show_all(self):
        Gtk = self.Gtk
        for entry in (Gtk.Entry(text="A"), Gtk.SearchEntry(text="A")):
            field = maze._entry_field(Gtk, entry, "Name")
            self.addCleanup(field.destroy)
            field.show_all()
            _, caption = field.get_children()
            self.assertFalse(caption.get_visible())
            self.assertEqual(entry.get_accessible().get_name(), "Name")
            entry.set_text("")
            self.assertTrue(caption.get_visible())
            entry.emit("preedit-changed", "x")
            self.assertFalse(caption.get_visible())
            entry.emit("preedit-changed", "")
            self.assertTrue(caption.get_visible())
            entry.set_text("0")
            self.assertFalse(caption.get_visible())

    def test_seed_caption_stays_visible_and_reserves_space(self):
        Gtk = self.Gtk
        for name in ("Seed", "Сид плана", "Plan seed"):
            with self.subTest(name=name):
                seed = Gtk.Entry(text="3")
                field = maze._seed_field(Gtk, seed, name)
                window = Gtk.OffscreenWindow()
                self.addCleanup(window.destroy)
                window.add(field)
                window.show_all()
                _, caption = field.get_children()
                self.assertEqual(caption.get_text(), name)
                for text in ("3", str(2**63 + 1), ""):
                    seed.set_text(text)
                    seed.set_position(-1)
                    self.assertTrue(caption.get_visible())
                    self.assertGreater(seed.get_text_area().x,
                                       caption.get_margin_start() + caption.get_allocated_width())

    def test_plan_toolbar_starts_with_save_and_cancel_then_all_fields_in_one_row(self):
        Gtk = self.Gtk
        dialog = Gtk.Dialog()
        self.addCleanup(dialog.destroy)
        responses = []
        dialog.connect("response", lambda _, code: responses.append(code))
        title, seed = Gtk.Entry(), Gtk.Entry()
        toolbar, selectors = maze._plan_toolbar(Gtk, dialog, title, seed, None)
        dialog.get_content_area().add(toolbar)
        toolbar.show_all()
        rect = toolbar.get_allocation()
        rect.width = toolbar.get_preferred_width().natural_width
        rect.height = toolbar.get_preferred_height().natural_height + 12
        toolbar.size_allocate(rect)
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        toolbar.size_allocate(rect)
        self.assertEqual(toolbar.get_orientation(), Gtk.Orientation.HORIZONTAL)
        save, cancel, load, export, _, fields = toolbar.get_children()
        self.assertTrue(save.get_style_context().has_class(Gtk.STYLE_CLASS_SUGGESTED_ACTION))
        self.assertFalse(cancel.get_style_context().has_class(Gtk.STYLE_CLASS_SUGGESTED_ACTION))
        for button, label in (
            (save, maze.tr("Сохранить", "Save")),
            (cancel, maze.tr("Отмена", "Cancel")),
            (load, maze.tr("Импорт плана", "Import plan")),
            (export, maze.tr("Экспорт плана", "Export plan")),
        ):
            self.assertEqual(button.get_allocated_width(), button.get_allocated_height())
            self.assertEqual(button.get_allocated_height(), rect.height)
            self.assertIsNotNone(button.get_image())
            self.assertFalse(button.get_label())
            self.assertEqual(button.get_tooltip_text(), label)
            self.assertEqual(button.get_accessible().get_name(), label)
            button.clicked()
        self.assertEqual(responses, [Gtk.ResponseType.ACCEPT, Gtk.ResponseType.CANCEL,
                                     Gtk.ResponseType.APPLY, Gtk.ResponseType.YES])
        self.assertEqual(fields.get_orientation(), Gtk.Orientation.HORIZONTAL)
        self.assertEqual([field.get_child() for field in fields.get_children()],
                         [title, seed, *(selectors[key] for key in maze.APPEARANCE_FIELDS)])
        for combo in selectors.values():
            combo.set_active(1)
            self.assertIn(combo.get_active_text(), combo.get_tooltip_text())

    def test_slider_and_entry_share_limits_and_value(self):
        Gtk = self.Gtk
        row, slider, _ = maze._integer_slider(Gtk, Gtk.CssProvider(), "Rooms", 9, 60, 12)
        self.addCleanup(row.destroy)
        _, entry = row.get_children()
        self.assertNotIsInstance(entry, Gtk.SpinButton)
        self.assertEqual(entry.get_text(), "12")
        entry.set_text("45")
        entry.activate()
        self.assertEqual(slider.get_value(), 45)
        slider.set_range(9, 30)
        self.assertEqual(entry.get_text(), "30")
        for text in ("31", "8", "a", ""):
            entry.set_text(text)
            entry.activate()
            self.assertEqual(slider.get_value(), 30)
            self.assertEqual(entry.get_text(), "30")
        slider.set_value(10)
        self.assertEqual(entry.get_text(), "10")

    def test_fill_to_ground_and_back(self):
        Gtk = self.Gtk
        limit = maze.FILL_TO_GROUND
        row, slider, _ = maze._integer_slider(Gtk, Gtk.CssProvider(), "Fill", 0, limit, limit,
                                              upper_label="to ground")
        self.addCleanup(row.destroy)
        _, entry = row.get_children()
        self.assertEqual(entry.get_text(), "to ground")
        entry.set_text(str(limit - 1))
        entry.activate()
        self.assertEqual(slider.get_value(), limit - 1)
        slider.set_value(limit)
        self.assertEqual(entry.get_text(), "to ground")
