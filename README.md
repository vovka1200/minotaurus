<p align="center">
  <img src="social-preview-v3.jpg" width="100%" alt="Minotaurus — Minecraft Maze & Dungeon Generator">
</p>

**English** · [Русский](README.ru.md)

<p>
  <a href="https://github.com/vovka1200/minotaurus/releases"><img alt="Minotaurus 0.13.1" src="https://img.shields.io/badge/Minotaurus-0.13.1-9c542a"></a>
  <img alt="Minecraft Java 26.4.1" src="https://img.shields.io/badge/Minecraft_Java-26.4.1-387548">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-306998">
  <img alt="Windows &amp; Linux" src="https://img.shields.io/badge/Windows_%7C_Linux-344354">
  <a href="LICENSE"><img alt="GPL-3.0-only" src="https://img.shields.io/badge/License-GPL--3.0--only-675489"></a>
</p>

# Minotaurus 0.13.1

**Generate a multi-floor castle or dungeon for Minecraft Java Edition 26.4.1.** Choose the rooms and mobs on each floor, explore the layout in 3D and install the result as a datapack (format 129).

**[Download the generator (ZIP)](https://github.com/vovka1200/minotaurus/archive/refs/heads/main.zip)** · [Windows](#windows-x64) · [Linux](#linux) · [First maze](#build-your-first-maze) · [Command line](#command-line)

| What you can do | Where to start |
| --- | --- |
| Generate a maze from a seed or design each floor by hand | [Plan editor](#design-a-floor-plan) |
| Locate traps, explore courtyards and inspect chest contents | [3D preview and statistics](#explore-the-preview) |
| Choose materials, furnish rooms and place monsters | [Castle and dungeon settings](#castle-and-dungeon-settings) |
| Build a whole maze or try a single library, courtyard or staircase | [Minecraft commands](#datapack-functions) |

[Troubleshooting](#troubleshooting) · [Development](#development) · [Release notes](#release-notes)

## Ready-to-play mazes

[Castle](dist/demos/Minotaurus-Castle.zip?raw=true) · [Dungeon](dist/demos/Minotaurus-Dungeon.zip?raw=true) · [Challenge](dist/demos/Minotaurus-Challenge.zip?raw=true)

Choose a three-floor castle, a five-floor dungeon or the eight-floor Challenge castle. All three examples were built with Minotaurus 0.12.1 and include mobs.

Download one ZIP and place it unopened in a test world's `datapacks` folder. Use only one Minotaurus pack per world. Skip to step 4 of [Build your first maze](#build-your-first-maze). Building replaces blocks. Dungeon clears a shaft above the beacon up to Y=319.

## Install and launch

Download and extract the **entire** ZIP. Keep the scripts, `preview`, `books`, `localization.py` and other project files together. Alternatively, clone the repository.

```bash
git clone https://github.com/vovka1200/minotaurus.git
cd minotaurus
```

### Windows x64

**Portable build** — sign in to GitHub, open [Windows portable](https://github.com/vovka1200/minotaurus/actions/workflows/windows.yml) and select a successful run. Under **Artifacts**, download `Minotaurus-Windows-x64`. Extract the entire archive to a writable folder and double-click `Minotaurus.exe`. Python and GTK are included. No MSYS2 installation is needed. Use `run.bat` for diagnostics or command-line options.

To build it yourself, select **Run workflow** in GitHub Actions if you have write access. The source ZIP linked above does not include the portable runtime.

**Running from source**

1. Install [MSYS2 x86_64](https://www.msys2.org/) in `C:\msys64`. If you choose another folder, set the `MSYS2_ROOT` environment variable to that folder.
2. Double-click `run.bat`. On the first run, press **Y** and confirm the package manager prompt to download dependencies.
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

On first launch the app selects Russian for a Russian system locale and English otherwise. Choose **English** or **Русский** in the window header, then close and reopen the app to apply your choice. The setting persists across launches. Your saved plan names, generated books and in-game messages stay unchanged.

## Build your first maze

**Use a test world or make a backup first.** Building replaces existing blocks. Removing the maze cannot restore them. You need permission to run commands in the world.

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

| Control | Action |
| --- | --- |
| Left drag / right drag | Pan / rotate |
| Mouse wheel | Zoom |
| **Reset view** | Return to the initial view |
| **Inside** | Hide nearby walls and look through the ceiling or floor |
| **Lighting** | Show light from windows, torches and lanterns |
| **Solution path** | Follow the cyan dots from entrance to exit. Select a floor to see just its part of the route. Doors are assumed open. |
| **Highlight rooms** | Locate specific room types |
| **Mobs, traps and chests** | Inspect spawns, trap positions and chest contents |

Select a floor to dim the others. Hover over a marker to see details, click to pin the tooltip and press **Esc** to close it. In **Statistics**, search for an item or click a column heading to sort. Counts are grouped by room type across all floors.

## Design a floor plan

In **Random** mode, the room slider sets a minimum for the whole maze. Required rooms can increase the final count. Leave the seed blank for a fresh result.

In **Plan** mode, click **+** to create a plan, the pencil to edit it or the trash icon to delete it. Give the plan a unique name. For example, to build a two-floor castle with a kitchen and a library, follow these steps.

1. Select the first floor and add a kitchen. Add a pantry on the same floor. Each pantry needs its own kitchen.
2. Add a second floor and place a library there. Select the room to set its dimensions or leave the size random.
3. Add a garden courtyard or a fountain. When the plan specifies courtyards, the generator uses only those entries. Otherwise it places courtyards automatically.
4. Select a room to add mobs and choose their weapons, armor, traits and attacks. Enable **Add mobs** on the main panel. Bedrooms do not summon mobs. Natural spawning still follows Minecraft rules.
5. Choose materials, set a plan seed, save and generate. Changing the seed on the main panel affects one build. Edit the plan to change its saved seed.

Use **Copy** to duplicate floors with their rooms or rooms with their mobs. Each copy can be edited independently.

With **Interior** enabled, include a warehouse before the first **Overgrown** courtyard and between consecutive Overgrown courtyards. A warehouse on an earlier floor also works. Look for the return trapdoor in a warehouse beyond the courtyard or, if none is reachable, in the treasury.

### Castle and dungeon settings

- **Castle** builds upwards. **Fill** sets the depth of masonry below the anchor. Set it to zero to keep only supports. The **to ground** setting after 32 (`--fill-under ground`) extends each foundation column down to terrain or the seabed, replacing grass and snow. In the preview, the foundation fades out over five blocks below the entrance anchor. Minecraft builds the foundation down to and including the entrance anchor level using `fill`, then extends each active column below the anchor by up to two blocks per tick. At odd depths the last pair may extend one block into the ground. `demaze` does not restore displaced soil. After `demaze`, wait for the foundation to disappear before replacing the datapack. **Roof exit** adds stairs where space permits.
- **Dungeon** places the first floor at the entrance and each subsequent floor seven blocks lower. Leave five blocks below the lowest floor. **The beacon clears a one-block shaft up to Y=319.** Choose a site without buildings above it.
- With **Add mobs** enabled, set **Difficulty** for the whole build with the slider or `--difficulty easy|normal|hard`. **Easy** makes every summoned mob lazy and gives the Minotaur one phase. **Normal** (default) keeps the usual traits and equipment. **Hard** doubles the Minotaur’s health to 400 HP. Equipped mobs get full iron or diamond armor and 2–3 enchanted items. Weapons are iron or diamond swords or axes. Pillagers keep crossbows and casters keep their attacks.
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

Use `--no-interior` to omit furnishings, `--stairs` to set the indoor stair material and `--fill-under N` to fill gaps below a castle. Run `python3 minotaurus.py --help` for the full option list. Console help is in Russian.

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
- **The maze exceeds world height.** Start lower for a castle or higher for a dungeon. Allow seven blocks per additional floor and check the available space before building.

## Development

Run the parallel test suite from the repository root.

```bash
python3 utils/run_tests.py
```

To validate generated commands against Minecraft's parser, install Minecraft Java 26.4.1 with its libraries and JDK 25. For a small sample, run the following command.

```bash
python3 utils/check_mazes.py --floors 1-3 --seeds 1-2 --rooms 9
```

## Release notes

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
