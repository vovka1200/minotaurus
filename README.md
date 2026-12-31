<p align="center">
  <img src="assets/social-preview-v3.jpg" width="100%" alt="Minotaurus — Minecraft Maze & Dungeon Generator">
</p>

**English** · [Русский](README.ru.md)

<p>
  <a href="https://github.com/vovka1200/minotaurus/releases"><img alt="Minotaurus 0.16" src="https://img.shields.io/badge/Minotaurus-0.16-9c542a"></a>
  <img alt="Minecraft Java 26.4.1" src="https://img.shields.io/badge/Minecraft_Java-26.4.1-387548">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-306998">
  <img alt="Windows &amp; Linux" src="https://img.shields.io/badge/Windows_%7C_Linux-344354">
  <a href="LICENSE"><img alt="GPL-3.0-only" src="https://img.shields.io/badge/License-GPL--3.0--only-675489"></a>
</p>

# Minotaurus 0.16

**Generate a multi-floor castle, desert palace, dungeon or dark fortress for Minecraft Java Edition 26.4.1.** Choose the rooms and mobs on each floor, explore the layout in 3D and install the result as a datapack (format 129).

**[Download the generator (ZIP)](https://github.com/vovka1200/minotaurus/archive/refs/heads/main.zip)** · [Windows](#windows-x64) · [Linux](#linux) · [First maze](#build-your-first-maze) · [Command line](#command-line)

| What you can do | Where to start |
| --- | --- |
| Generate a maze from a seed or design each floor by hand | [Plan editor](#design-a-floor-plan) |
| Locate traps, explore courtyards and inspect chest contents | [3D preview and statistics](#explore-the-preview) |
| Choose materials, furnish rooms and place monsters | [Castle, palace and dungeon settings](#castle-palace-and-dungeon-settings) |
| Build a whole maze or try a single library, courtyard or staircase | [Minecraft commands](#datapack-functions) |

[Troubleshooting](#troubleshooting) · [Development](#development) · [Release notes](#release-notes)

## Ready-to-play mazes

[Example1](dist/demos/Minotaurus-Example1.zip?raw=true) · [Example2](dist/demos/Minotaurus-Example2.zip?raw=true) · [Example3](dist/demos/Minotaurus-Example3.zip?raw=true)

Choose a three-floor castle (Example1), a four-floor castle (Example2) or a five-floor desert palace (Example3). All three datapacks use the built-in plans with monsters enabled.

Download one ZIP and place it unopened in a test world's `datapacks` folder. Use only one Minotaurus pack per world. Skip to step 4 of [Build your first maze](#build-your-first-maze). Building replaces blocks.

## Install and launch

Download and extract the **entire** ZIP. Keep the scripts, `preview`, `books`, `assets`, `localization.py` and other project files together. Alternatively, clone the repository.

```bash
git clone https://github.com/vovka1200/minotaurus.git
cd minotaurus
```

### Windows x64

**Portable build** — sign in to GitHub, open [Windows portable](https://github.com/vovka1200/minotaurus/actions/workflows/windows.yml) and select a successful run. Under **Artifacts**, download `Minotaurus-Windows-x64`. Extract the entire archive to a writable folder and double-click `Minotaurus.exe`. Python and GTK are included. No MSYS2 installation is needed. Use the `Minotaurus (console)` shortcut for diagnostics or run `run.bat` with command-line options.

To build it yourself, select **Run workflow** in GitHub Actions if you have write access. The source ZIP linked above does not include the portable runtime.

**Running from source**

1. Install [MSYS2 x86_64](https://www.msys2.org/) in `C:\msys64`. If you choose another folder, set the `MSYS2_ROOT` environment variable to that folder.
2. Double-click the `Minotaurus` shortcut (`Minotaurus.lnk`) in the project folder. It starts `run.bat`. On the first run, press **Y** and confirm the package manager prompt to download dependencies.
3. For subsequent launches, double-click `run.js` to open the app without a console. If Windows Script Host is disabled or you need diagnostics, use `run.bat`.

The graphical app uses Python from MSYS2 and renders the preview in software with Cairo.

### Linux

Open a terminal in the extracted folder and run the launcher.

```bash
bash run.sh
```

On Ubuntu and Debian, the script can install missing packages with `sudo apt-get`. Press **Y** to accept. On other distributions install Python 3.10 or later, GTK 3, PyGObject with Cairo support and OpenGL. The preview uses OpenGL 3.3 when available and falls back to Cairo.

You can also run the script from your file manager. If the window does not open, check `~/.local/state/minotaurus/run.log` or `$XDG_STATE_HOME/minotaurus/run.log`.

### Interface language

On first launch the app selects Russian for a Russian system locale and English otherwise. Choose **English** (US flag) or **Русский** (Russian flag) in the window header. The interface switches immediately and the app remembers your choice. Your saved plan names, generated books and in-game messages stay unchanged.

## Build your first maze

**Use a test world or make a backup first.** Building replaces existing blocks. Removing the maze cannot restore them. You need permission to run commands in the world.

The toolbar above **Settings** has six buttons, from left to right — **Generate**, **Stop**, **Install**, **Export to ZIP**, **Undo** and **Redo**. Hover over an icon to see its name.

Use **Undo** (`Ctrl+Z`) and **Redo** (`Ctrl+Shift+Z` or `Ctrl+Y`) to step through the last 100 changes on the main panel. Switching modes or selecting another plan counts as one step, including any fields that change automatically. This history is separate from the plan editor and clears when you save, import or delete a plan or close the main window. Undo and redo leave the generated maze unchanged.

1. Choose **Random** and **Castle**. Keep the default floor and room counts. Enter `42` as the seed to reproduce the same layout with the same settings.
2. Click **Generate**. Inspect the result in **3D preview** and **Statistics**. Generation writes the datapack to `dist/minotaurus/`.
3. Click **Install** and select the world folder containing `level.dat`. The app installs the maze shown in the preview. If you change settings, generate again before installing. To save the previewed datapack without selecting a world, click **Export to ZIP**. Place the ZIP file in the world's `datapacks` folder without extracting it.
4. Open the world and run `/reload`. Stand in a clear area, face the direction you want the maze to extend and run the build command.

```mcfunction
/function minotaurus:maze
```

To remove the structure, stand on the original dirt path anchor and face the same direction as when you built it. Keep the same datapack installed until removal is complete.

```mcfunction
/function minotaurus:demaze
```

For manual installation, copy the entire `dist/minotaurus` folder into your world's `datapacks` directory. Create that directory if necessary. The default saves directories are `%APPDATA%\.minecraft\saves` on Windows and `~/.minecraft/saves` on Linux.

## Explore the preview

Hover over an icon in the toolbar above the preview to see its name and function. Turn on **Inside** to enable **Lighting** and **Mobs, traps and chests**.

In **Inside** mode, mobs appear wherever the plan spawns them. Turn on **Mobs, traps and chests** to see their outlines and inspect their equipment. Visible mobs have faint outlines. Mobs behind walls have brighter outlines. With OpenGL, outlines stay visible as you move the camera. With Cairo, they reappear when you stop moving or zooming.

The preview loads textures for glow lichen, decorated pots and other blocks from Minecraft Java 26.4.1 in the default game directory. It uses built-in artwork when textures are unavailable. Game assets stay out of the datapack.

| Control | Action |
| --- | --- |
| Left drag / right drag | Pan / rotate |
| Mouse wheel | Zoom |
| **Reset view** | Return to the initial view |
| **Inside** | Hide nearby walls and look through the ceiling or floor. From directly above, the preview cuts walls two blocks above the floor so you can see windows and doorways. |
| **Lighting** | Show light from windows, torches and lanterns |
| **Solution path** | Show the entrance and exit labels and follow the translucent cyan line between them. It runs just right of centre so you can see both legs of a round trip. Each room or corridor has at most one route arrow. It points out of the turn closest to the centre. On a straight route, it sits one block past the centre. Where the route crosses itself, the later stretch arcs over the earlier one and the room’s route arrow is hidden. If a crawl tunnel is unavoidable, the route leads to a warehouse first. Purple arrows mark the trapdoor chests in pickup order. A warning appears if you cannot reach a trapdoor before the tunnel. Select a floor to see its part of the route. Doors are assumed open. |
| **Highlight rooms** | Locate specific room types |
| **Mobs, traps and chests** | Inspect spawns, trap positions, chest contents and equipment on armor stands |

Select a floor to dim the others. The preview places labels outside rooms when space allows. Each arrow points to the outer corner of the marked block’s top face. The preview checks all four diagonals at 45° to the screen horizontal and chooses the shortest route to the outer edge of the maze with room for the label. When a floor is selected, only that floor counts. Hover over a marker to see details, click to pin the tooltip and press **Esc** to close it. In **Statistics**, search for an item or click a column heading to sort. Counts are grouped by room type across all floors.

## Design a floor plan

In **Random** mode, the **Minimum rooms** slider shows your chosen minimum on the right and the total for the whole maze beside the label. Required rooms can increase the total.

To set floors, minimum rooms or fill depth, drag the slider or type a number on the right and press **Enter**. Leave the seed blank for a fresh result.

In **Plan** mode, click **+** to create a plan, the pencil to edit it or the trash icon to delete it. Choose **Empty** to start with one floor and a straight corridor between the entrance and exit. A single bedroom opens halfway along the corridor. Choose **Use current settings** to use the floor and room counts from **Random** mode. The editor’s top toolbar starts with **Save**, **Cancel**, **Import plan** and **Export plan**. Use the fields to their right to give the plan a unique name and choose its seed, structure and materials.

**Demos and plan files.** Choose **★ Example1** (3 floors, seed 42), **★ Example2** (4 floors, seed 13) or **★ Example3** (5 floors, seed 42) in Plan mode. Edit a demo with the pencil and click **Save** to create a personal copy. Built-in demos cannot be deleted from the list.

Use **Import plan** and **Export plan** below the plan list or next to Save on the editor toolbar. Each JSON file contains one plan. The main panel exports the saved version. The editor exports the current version, including unsaved edits. Import adds a personal plan and appends a number if the name is taken, for example `Example1 (2)`. Save any edits you want to keep before importing in the editor.

**Updating bundled demos.** Run from source, edit a demo and export it from the editor over [Example1.json](assets/plans/Example1.json), [Example2.json](assets/plans/Example2.json) or [Example3.json](assets/plans/Example3.json). Restart to check the result. The filename supplies the demo name. To add another demo, place a new JSON file in `assets/plans/`. Commit the changed files. The Windows build copies the entire folder.

Click **Save** to save the plan and keep editing. The editor remembers the open floor and each visited floor’s viewing angle, centre and zoom. Save confirmations and errors appear briefly over the editor. **Cancel** restores the last saved version, or the initial settings if you haven’t saved since opening the editor. Both buttons keep the window open. When you close the window with a new plan or unsaved changes, choose **Save**, **Close without saving** or **Keep editing**. If saving fails, the editor stays open.

The first four buttons above the tree add a floor, room, staircase or mob. **Copy**, **Paste**, **Delete**, **Undo** and **Redo** follow. Hover over an icon to see its command name.

Use **Undo** (`Ctrl+Z`) and **Redo** (`Ctrl+Shift+Z` or `Ctrl+Y`) above the tree to step through the last 100 edits, including changes to the name, seed, structure and materials. **Save** keeps the history while the editor stays open. **Cancel** clears it. Editing after an undo discards the redo steps.

To build a two-floor castle with a kitchen and a library, follow these steps.

1. Select the first floor in the tree. Click **Add room** and choose **Kitchen** from the menu. The room type is fixed once added. Add a pantry on the same floor. Each pantry needs its own kitchen.
2. Click **Add floor** and add a library there. In the tree, click **Random ▾** to the right of the library name to choose its dimensions. You can also select the row and press **Enter** or click the diagonal arrow at the top of the room outline. Drag the arrow to resize the room while keeping the opposite corner in place. The outline snaps to available sizes. Arched courtyards and courtyards with passages keep their long side in the same direction when resized. Release to apply the size and pin the room. For fixed-size rooms, the ▾ in the tree is disabled and the outline has no diagonal arrow. If there is too little space for the room or its corridors, the editor keeps the previous size and preview and explains why.
3. Add a garden courtyard or a fountain. Once you add a courtyard manually, the generator uses only the courtyards you specify.
4. Select a room, click **Add mob** and choose a mob type from the menu. The type is fixed once added. Expand the mob and click the value **▾** on the right of the weapon, armor or trait row, or select the row and press **Enter**. Use the Armor menu to equip a full set, or expand the Armor row to customize the helmet, chestplate, leggings and boots individually. Select **Attacks** to toggle individual attacks below the tree. Enable **Add mobs** on the main panel. Bedrooms do not summon mobs. Natural spawning still follows Minecraft rules.
5. Choose materials, set a plan seed, save, close the editor and click **Generate**. Changing the seed on the main panel affects one build. Edit the plan to change its saved seed.

**Try another room layout.** Click the shuffle arrows at the bottom of the outline to change the seed of the selected room or courtyard. Passages and interiors can change. Dimensions can change only when set to **Random**. The plan saves the room seed separately from the plan seed.

**Position rooms in the 3D cutaway.** Select a room in the tree or on the model. Double-click it in either place to move the rotation centre to the middle of the room without changing the zoom or viewing angle. Drag it with the left mouse button to pin its X/Z coordinates to the block grid. Click **Top view** to centre the entire floor and fit it in the window, even when a room is selected. The first time you open a floor, it uses the current viewing angle. When you return, the editor restores that floor’s last angle, including **Top view**. Right drag rotates the model, scrolling zooms and dragging empty space moves the rotation centre along the floor at a fixed height. Click **Reset view** to fit the floor or highlighted rooms.

Other floors appear at their actual heights as pale blue 3D models showing only floors, walls and doorways. Select a floor in the tree to edit it. If a move, rotation or resize fails, the editor flashes the obstructing room or blocked passage in red for one second.

**Covered courtyards.** In Plan mode, place a room, corridor or another courtyard above a castle courtyard. Cover the entire maze to keep daylight out, or leave part of it open. Enable **Inside** and **Lighting** to preview the effect. Random generation keeps the clearance above courtyards.

Rooms and stairs start in random positions. Moving a staircase updates both floors. A pantry moves with its kitchen. Each movable object has two position icons in its row. Click the **shuffle arrows** for random placement or the **crosshair** to restore the last manual position, even after saving and reopening the plan. If you have never set a position, the crosshair pins the current one. The active icon is highlighted. Use **Copy** to duplicate floors with their rooms or rooms with their mobs. Copies start unpinned.

The floor editor uses the same controls as the main preview for **Inside**, **Lighting**, **Mobs, traps and chests**, **Highlight rooms** and **Solution path**. The editor remembers these settings across plans and app restarts, even if you click **Cancel**. The main preview keeps its own settings.

**Moving objects.** Turn on **Inside** and **Mobs, traps and chests**. Drag a chest, armor stand or mob with the left mouse button to a free spot in the same room or courtyard. Double chests move as a pair. Spiders and ravagers need a 2×2 space. You can also move the Minotaur within its courtyard. The arena boundaries stay fixed. Click a planned mob to select its tree row, or select the row to highlight the mob in the preview. The selected mob has a white outline and a curved arrow at its lower right. Each press turns the mob 90° clockwise and saves its starting direction. Click the mob again to pin its details. In **Top view**, darker bookshelf tops mark blocked cells. The plan saves positions relative to the room. Use **Ctrl+Z** to undo a move.

The editor previews the selected floor with interiors and normal difficulty. Mob locations can change in the full build. Enable **Add mobs** on the main panel to summon them in the game.

**Doorways.** In both previews, selected rooms show an inward green triangle for an entrance, an outward orange triangle for an exit and a cyan diamond for a two-way passage. The symbols tilt with the selection outline. A room’s only doorway counts as an entrance. Double doors have a single marker in the centre. The entrance corridor leads from outside to the rooms. The exit corridor leads from the rooms to the outside or into the treasury. Each has one entrance and one exit.

**Passages.** Every courtyard has four possible passages, one on each side. The shooting range starts with one open passage. A path beside the fence leads to the far passage when open. Select a room or courtyard and click a passage symbol on the plan to open or close it. You can also use the checkboxes below the tree. Grey diamonds mark closed passages. The first open passage is the entrance and the second is the exit. With three or four passages open, all open passages appear as blue diamonds. The editor reroutes corridors immediately. To move the only entrance, open another passage first. At least one must stay open. The training room starts with all four passages open, one in the middle of each wall. Random generation keeps two passages. A double door counts as one passage. The kitchen and pantry always stay connected.

**Joining courtyards.** Open a passage in each of two facing walls. Drag one courtyard towards the pinned courtyard. The openings snap together within one block and share a single threshold. If you leave 3 to 7 clear blocks between the walls, the editor can connect aligned openings with a short straight corridor. Keep at least one opening from the group to the rest of the floor.

Maze courtyards connect separately. With 3 clear blocks between an ordinary courtyard and a two-door maze, the editor can use a single corridor with side doors to connect offset openings. Keep at least one other opening in the ordinary courtyard.

**Maze entrances and exits.** Changing the open passages or swapping the entrance and exit regenerates the maze inside the courtyard. With the same seed, restoring the previous selection and direction restores the layout. With exactly two passages open, every route to the next floor or the exit goes through the maze courtyard. Under **Passages**, check the compass directions and click **Swap entrance and exit** to reroute the corridors. In the Minotaur’s maze, the button and copper lock switch places too.

With three or four passages open, corridors can bypass the maze and the Minotaur’s courtyard has no locked exit. Door choices are saved in the plan and rotate with the room. With only one opening, a maze courtyard becomes a dead end. You can enter and leave through the same opening. The floor exit is reached by a separate route.

**Rotation.** Select a room, courtyard, staircase, entrance or exit. Click either circular arrow at opposite corners of the outline to turn the object 90° left or right around its centre and pin it in place. Entrance and exit corridors rotate around their centres. An exit with a treasury rotates with the hall. At build time the maze turns to face the entrance towards the player. Clicking the shuffle arrows in the tree restores automatic orientation for the entrance and exit and keeps a regular room’s orientation. A pantry turns with its kitchen.

**Staircases.** Each pair of adjacent floors starts with one staircase. Select any floor except the last and click **Add stairs** to add another route to the next floor, up in a castle or down in a dungeon. Turn on **Solution path** to see each staircase’s destination, such as “Exit to floor 2”. A green triangle marks the passage to the next floor and an orange triangle marks the passage to the previous floor. Stair numbers match on both floors. You can move, rotate or delete a staircase from either floor. At least one staircase must remain between adjacent floors.

**Move the entrance and exit.** Both start in automatic positions. Turn on **Solution path** to show both labels. Drag the green **Entrance** label on the first floor or the orange **Exit** label on the last floor. The treasury moves with the exit. If both passages in the Minotaur’s maze are open, a separate corridor leads from it to the new exit. On intermediate floors the labels move the corresponding staircases. Click the shuffle arrows in the corresponding tree row to restore automatic placement.

After a move or rotation the editor routes corridors around rooms and may reposition unpinned rooms. Drag a room along a straight corridor towards a junction. Within three blocks, the doorway snaps to the opening and the connecting corridor disappears from the preview. Release to pin the room or drag back to undo the snap. Rooms can share a wall. If another room or corridor blocks a window, the editor moves it to a free wall. If there is no suitable spot, it removes only the blocked window. When space becomes available, the seed restores the original windows. The editor leaves seven blocks clear outside barracks and living room windows and one outside kitchen, library and bedroom windows. Keep doorways clear. When the editor rejects a move, it keeps the previous position and orientation. The notification identifies the floor, the cause and the affected area. For stairs, check both floors. A spinner appears above the plan tree during calculations. Click anywhere in the editor to dismiss a notification. If a calculation takes more than 5 seconds, the editor cancels the change and shows a notification. This applies to adding rooms or courtyards, moving, rotating, snapping to a junction and changing the room size, seed or passages. The plan and undo history stay unchanged. Set a seed to reproduce the preview.

**Remove courtyards.** Select a courtyard in the tree or on the model and click **Delete**. This also works for courtyards marked **Auto**. You can delete the last courtyard and save a plan with none. To bring back the full automatic set, select a floor and click **Restore automatic courtyards**. This option is available when there are no manually added courtyards.

**Treasury.** On the last floor, choose **Add room → Treasury**. Each plan can have only one treasury. To remove it, select **Treasury** in the tree or on the model and click **Delete**. The exit remains in the plan. The beacon and its shaft are omitted.

**Corridors.** On a floor with pinned rooms the editor first checks for a short connection. It can link facing doors directly, turn a single corner or connect staggered doors on opposite sides of a cross passage. It ranks candidate routes by total distance between openings, then by turns, footprint and section count.

- **Type 1.** Long straight runs use sections with interior lengths of 3 to 15 blocks. Neighbouring sections differ in length by at most one block.
- **Type 2.** Square junctions have interior sides of 3 to 7 blocks. Rectangular junctions accommodate staggered doors with a short side of 4 to 6 blocks and a long side of up to 10.
- **Type 3.** Both side walls can have several openings. One or both ends can stay closed.
- **Type 4.** At the double doors of living rooms and spiral staircases the editor checks both ends of 6-, 8- and 10-block sections. If none fits, it tries a 4-block section.
- **Type 5.** An L-shaped corridor is 3 to 5 blocks wide. Set each arm independently to 4 to 12 blocks. Each arm must be longer than the width. Both lengths include the shared corner square.

If a doorway is blocked, move the pinned rooms farther apart. Deleting a room selects the next room on the floor, or the previous one at the end of the list.

**Corridor optimization.** The **Optimize corridors** button above the plan tree always searches only the floor shown in the preview. To search the entire plan, click the adjacent arrow and choose **Optimize all floors**. The progress window shows the current floor and elapsed search time. The bar tracks the share of the allotted time used. Each floor gets up to 30 seconds and may finish sooner. It prioritizes removing loops, then reducing total length, turns and section count, then keeping windows. Rooms, courtyards, stairs, their openings and locked corridors stay in place. The editor first tries to connect the nearest free openings of locked corridors, including those next to rooms and stairs. It can remove a detour when a path already runs through these corridors or through courtyards. Required mazes remain on the route.

The editor applies only improvements and reports changes in length, turns and sections. **Cancel** discards the entire search. After completion, **Ctrl+Z** undoes the optimization on all selected floors in one step. If the seed field was blank, the editor fills in the preview seed when it finds an improvement. Save the plan to reproduce the route when reopening or building it. Optimized sections remain automatic. Changing the layout or openings triggers normal routing on the affected floor.

**Bridges.** Choose **Add room → Bridges** and select Bridge 1 or 2 for a width of 3 blocks or Bridge 3 for 5 blocks. Use the size menu to set the length from 5 to 15 blocks. Both ends of a bridge stay open.

**Editing corridors.** Choose a section from **Add room**, or select an existing corridor on the plan. Click the padlock in the corner to lock or release the section. Adding, moving, rotating or resizing a section locks it, as does opening or closing a passage. Click a passage marker or use the checkboxes to change which openings are active. Click the side wall of a selected straight corridor to add an opening, or choose its side and distance in the panel. To move a junction opening, click another spot on the same wall at least two blocks from the corner. Use the size menu of an L-shaped corridor to set its width and both arm lengths. Dragging the corner handle keeps the width. Keep at least one opening. The editor connects the rest of the floor around locked sections. Once released, a section may move, change shape or disappear during recalculation.

With three or four passages open, an **Overgrown** courtyard keeps jump obstacles and has no crawl tunnels. With **Interior** enabled, include a warehouse before the first two-passage **Overgrown** courtyard and between consecutive Overgrown courtyards. A warehouse on an earlier floor also works. Look for the return trapdoor in a warehouse beyond the courtyard. If none is reachable, check the treasury. If you remove the treasury, include a warehouse for the return trip.

### Castle, palace and dungeon settings

- **Desert Palace** (`--structure palace`) uses the castle layout with smooth sandstone walls framed by regular sandstone. Rooms have jungle plank floors. Passage arches and corridor floors use cut sandstone. Sand replaces gravel in the courtyards. The Minotaur’s maze uses chiseled sandstone wherever the castle has cracked stone bricks. Each exposed roof corner has a block flanked by two stairs. Free roofs at least 9×9 blocks across have round domes up to two blocks high. Sandstone stairs and slabs smooth the outer slope, and upside-down stairs round the ceiling inside. The treasury keeps its beacon mechanism under the dome.
- **Castle** builds upwards. Stone brick and cobblestone walls grow patches of moss, mostly in corners and along the bottom of each floor. **Fill** sets the depth of masonry below the anchor. Set it to zero to keep only supports. The **to ground** setting after 32 (`--fill-under ground`) extends each foundation column down to terrain or the seabed, replacing grass and snow. In the preview, the foundation fades out over five blocks below the entrance anchor. Minecraft builds the foundation down to and including the entrance anchor level using `fill`, then extends each active column below the anchor by up to two blocks per tick. At odd depths the last pair may extend one block into the ground. `demaze` does not restore displaced soil. After `demaze`, wait for the foundation to disappear before replacing the datapack. **Roof exit** adds stairs where space permits.
- **Dark Fortress** (`--structure dark_fortress`) follows the Dungeon layout, including the beacon shaft. Walls, floors, ceilings and the Minotaur’s maze use Nether bricks. Indoor stairs and the steps into the treasury always match the walls, regardless of `--stairs`. Fountains flow with lava. With automatic mob selection, 1–5 magma cubes spawn around the basin. Basins 3–4 blocks across have small cubes, 5–8 have medium cubes and 9–11 have large cubes. Blazes replace skeletons, piglin brutes replace zombie villagers, and each zombie is replaced by either a hoglin or a zoglin with equal probability. Both need a clear 2×2 space. Hoglins and piglin brutes stay in their original form in the Overworld. Fences use crimson wood. Dark through corridors have magma blocks in the floor instead of arrow traps. Lit corridors have lava cauldrons set flush with the floor in the corners. Courtyards have Nether wart at all growth stages on soul sand. Exposed ground without plants is netherrack with about 3% bare soul sand. Tree crowns use Nether wart blocks, and mazes mix them with warped wart blocks.
- **Dungeon** places the first floor at the entrance and each subsequent floor seven blocks lower. Leave five blocks below the lowest floor. **The beacon clears a one-block shaft up to Y=319.** Choose a site without buildings above it.
- **Corridor lighting** uses one torch in 26% of corridors and two in 4%. The remaining 70% have no light source of their own. The Dark Fortress uses the same odds for lava cauldrons.
- With **Add mobs** enabled, select **Easy**, **Normal** or **Hard** under **Difficulty** for the whole build, or use `--difficulty easy|normal|hard`. **Easy** makes every summoned mob lazy and gives the Minotaur one phase. **Normal** (default) keeps the usual traits and equipment. **Hard** doubles the Minotaur’s health to 400 HP. Equipped mobs get full iron or diamond armor and 2–3 enchanted items. Weapons are iron or diamond swords or axes. Pillagers keep crossbows and casters keep their attacks.
- **Interior** controls furniture, loot, corridor details and courtyard plants. Turn it off to leave doorways open and keep the paths.
- **Walls**, **Floor**, **Decor wood**, **Stair material** and **Decor color** customize building materials and furnishings. Plans retain their own appearance settings.

## Command line

For a standalone build, Python 3.10 or later is sufficient. On Windows, the portable build includes Python. For a source checkout, install [Python](https://www.python.org/downloads/windows/) and run `.\run.bat --seed 42` in PowerShell. On Linux, run `bash run.sh --seed 42`. You can also call the script directly.

```bash
# Build the default pack without opening the GUI
python3 minotaurus.py --cli

# Generate a three-floor dungeon with mobs
python3 minotaurus.py --structure dungeon --floors 3 --rooms 13 --monsters --seed 42

# Customize a castle
python3 minotaurus.py --wall spruce_planks --floor-block birch_planks --wood cherry --color red --roof-exit

# Generate and install directly into an existing world
python3 minotaurus.py --world "$HOME/.minecraft/saves/Test World" --seed 42
```

Use `--no-interior` to omit furnishings, `--stairs` to set the indoor stair material outside the Dark Fortress and `--fill-under N` to fill gaps below a castle or palace. Run `python3 minotaurus.py --help` for the full option list. Console help is in Russian.

## Datapack functions

You can also build individual structures. For example, run `/function minotaurus:library` in a clear area. Use the same namespace for the other functions.

| Group | Function names |
| --- | --- |
| Full maze | `maze`, `demaze` |
| Living spaces | `bedroom`, `library`, `living_room`, `kitchen` |
| Storage and equipment | `warehouse`, `armory`, `forge`, `barracks`, `laboratory` |
| Connections | `corridor_type1` through `corridor_type5`, `staircase_type1` through `staircase_type3` |
| Courtyards | `courtyard_type1` through `courtyard_type5`, `courtyard_training_hall`, `courtyard_shooting_range` |
| Outdoor mazes | `courtyard_maze_type1` through `courtyard_maze_type5`, `courtyard_minotaur` |

The public maze functions select a rotation from the player's facing direction. Avoid calling the internal direction-specific functions directly.

## Troubleshooting

- **The world picker warns about a missing file.** Select the world folder itself, one level above `datapacks`. Check for `level.dat`.
- **The generator cannot align floors or place rooms.** Click **Continue** to try more layouts while keeping successful ones. If the search stalls, change the seed or reduce the number of rooms on the affected floors.
- **The operation estimate exceeds the limit.** Check both `maze` and `demaze`. Minecraft may interrupt a function above 65,536 operations at the default limit. Set a seed, set **Fill** to zero and generate again. Reduce rooms or floors if necessary.
- **The maze exceeds world height.** Start lower for a castle or palace, or higher for a dungeon. Allow seven blocks per additional floor and check the available space before building.

## Development

Run `python3 utils/build_demos.py` from the repository root to rebuild the playable ZIPs in [dist/demos](dist/demos/) from [assets/plans/Example*.json](assets/plans/). Each datapack uses the current generator version.

Run the parallel test suite from the repository root.

```bash
python3 utils/run_tests.py
```

To validate generated commands against Minecraft's parser, install Minecraft Java 26.4.1 with its libraries and JDK 25. For a small sample, run the following command.

```bash
python3 utils/check_mazes.py --floors 1-3 --seeds 1-2 --rooms 9
```

## Release notes

### 0.16

- Added the Desert Palace with sandstone domes and the underground Dark Fortress with lava fountains and magma floors. Castle walls now have patches of moss.
- Added tools to place, resize and lock corridors and bridges. Click passage icons to open or close doorways. Optimize corridors on one floor or across the whole plan and undo the result in one step.
- Added three built-in plans with matching playable datapacks, JSON import and export, and a prompt to save changes when closing the editor.
- Added individual armor choices for mobs and sped up object and mob highlighting in the 3D preview.
- Added a Windows shortcut for launching the generator from source.
- Fixed unnecessary detours around stairs, locked corridors and connected courtyards.
- Fixed window placement when rooms share a wall. Moving a kitchen window now keeps the pantry door clear.
- Fixed slow edits that could leave the preview out of sync. If routing times out, the editor restores the previous layout and preserves the undo history.

### 0.15

- Added drag-and-drop placement for chests, armor stands and mobs in the floor editor. Turn mobs in 90° steps and inspect armor stand equipment in the 3D preview.
- Added corner handles to resize rooms, individual room seeds and a view of other floors while editing. Double-click a room to centre the camera on it.
- Added undo and redo in the editor and main settings. Save and Cancel now keep the editor open. Switching languages no longer requires a restart.
- Added support for building over courtyards and swapping the entrance and exit of a courtyard maze. The solution path now marks trapdoor chests in pickup order.
- Fixed saving a plan again after renaming it.
- Fixed shortcuts around courtyard mazes and added a check that each maze can be solved.
- Fixed the preview disappearing after a failed resize, removed unnecessary turns from the solution path and corrected label placement, glow lichen and decorated pots.
- Fixed the operation estimate for `maze` to account for foundation depth and the **to ground** option.

### 0.14

- Added a [3D floor editor](#design-a-floor-plan) with a tree of floors, rooms, mobs and their equipment, attacks and traits. Choose a room or mob type directly from the add menu.
- Added dragging and rotation for rooms, courtyards, stairs, the entrance and the exit. **Random position** restores automatic placement. Corridors reroute as you move rooms and favour fewer sections, then shorter total length.
- Added doorway controls and direction markers. You can add extra staircases, remove automatic courtyards and build a maze without a treasury.
- Added **to ground** for castle foundations (`--fill-under ground`). The preview shows the foundation fading below the entrance.
- Fixed a corridor that could keep a room from sliding flush against a junction. Fixed staircases that appeared to climb from both floors. Stair labels now show the destination floor.
- Fixed red brick colours and cobweb rendering. The floor editor now remembers lighting, mobs, the inside view, the solution path and highlighted room types across restarts.

### 0.13.1

- Fixed random layouts that placed Overgrown courtyards before any warehouse was reachable. With interiors enabled, the generator moves these courtyards or replaces extras with type 4 mazes when warehouses are scarce.
- Fixed trapdoor searches across floors in castles and dungeons. The generator now checks earlier floors on the way in and later floors for the return trip. If no warehouse is reachable beyond the courtyard, the return trapdoor goes in the treasury.

### 0.13

- Added Easy, Normal and Hard difficulty settings for summoned mobs and the Minotaur. Use the slider or `--difficulty` with `--monsters`.
- Added **Solution path** to the 3D preview. Follow the route from entrance to exit or inspect one floor at a time.
- Added **Export to ZIP** to save the previewed datapack without selecting a world.
- Added a GitHub Actions workflow to build and test a portable Windows x64 edition with Python and GTK included.
- Fixed clipped text when running the portable edition under Wine.

### 0.12.2

- Fixed the restart prompt so it appears in the newly selected language.
- Fixed courtyard names that appeared in Russian in the English statistics table.
- Translated the interface, plan editor, 3D preview and help into English. The app remembers your language selection.
- Updated both guides and included three ready-to-play examples for Minecraft Java 26.4.1.

### 0.12.1

- Fixed trap placement in dead ends and lit corridors. Light checks now account for nearby rooms, windows and open sky.
- Fixed gaps between floors. Masonry now fills the space above fully covered rooms when the gap is clear. Foundations have inset walls, rounded corners and upside-down stairs along the edges.
- The Minotaur can knock players back with a roar and switch targets in multiplayer. Both happen more often below half health.
- Each room stanza in the Song of the Minotaur ends with a clue about its occupants.

See the Russian documentation for the [layout algorithm](README.ru.md#алгоритм-генерации-плана-лабиринта), [project structure](README.ru.md#структура-проекта) and [version history](README.ru.md#история-изменений).

Minotaurus is distributed under the [GNU General Public License v3.0 only](LICENSE).
