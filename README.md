# Chain Parent

A Blender add-on that parents the selected objects **in a chain**: each object becomes the parent of the next one.

```
A → B → C → D
```

Blender's own **Set Parent** (Ctrl+P) makes every selected object a child of the *active* object — a star, not a chain. Chain Parent builds the whole hierarchy in one step, which is handy for tails, cables, tentacles, chains, mechanical linkages, FK-style object rigs and similar setups.

Objects never move: world transforms are preserved exactly, just like *Ctrl+P > Object*.

![Chain Parent in Blender: a leg built from THIGH, SHIN, FOOT and TOE, chained in one step. The Outliner shows the nested hierarchy and the Adjust Last Operation panel shows the options.](media/viewport_screenshot.jpg)

## Requirements

- Blender **4.2** or newer (packaged as a Blender extension)

## Installation

1. Download `chain_parent-<version>.zip` from the **Assets** section of the [latest release](https://github.com/nebula-cd/Chain-Parenting/releases/latest) (or build it yourself, see [Building](#building)).
2. In Blender open **Edit > Preferences > Get Extensions**.
3. Click the **▾** menu in the top-right corner and choose **Install from Disk…**
4. Select the zip file. The add-on is enabled automatically.

To update, remove the old version first (**Preferences > Add-ons**, Chain Parent, **▾ > Uninstall**), install the new zip, then restart Blender.

## Usage

1. Work in **Object Mode** in the 3D Viewport.
2. Select **two or more** objects. If you use the *Nearest* order (default), click the object that should be the root of the chain **last**, so it becomes the active object.
3. Run Chain Parent in one of these ways:
   - Shortcut: **Ctrl+Alt+P** (on macOS: **Ctrl+Option+P**)
   - Menu: **Object > Parent > Chain Parent**
   - Search: press **F3** and type *Chain Parent*
4. Adjust the result in the **Adjust Last Operation** panel (bottom-left of the viewport, or press **F9**).

The chain that was created is printed in the status bar, e.g. `Chain: Bone.001 → Bone.002 → Bone.003`. When finished, the root of the chain is the active object.

## Options

| Option | Description |
| --- | --- |
| **Order** | How the order of the chain is decided (see below). |
| **Reverse** | Reverse the chain: the last object becomes the root. |
| **Clear Parent Inverse** | Store the offset in each child's local transform instead of the parent inverse matrix. Children get "clean" parenting (like *Make Parent without Inverse (Keep Transform)*), so their location/rotation/scale values are expressed relative to the parent. |

### Order modes

| Mode | Behaviour |
| --- | --- |
| **Nearest (from Active)** *(default)* | Starts from the active object and repeatedly links the closest remaining object. Best for objects laid out along a path or curve. |
| **Name** | Alphabetical order of object names (case-insensitive). Ideal for numbered objects such as `Link.001`, `Link.002`, … |
| **X Axis / Y Axis / Z Axis** | Sorted by world position along the chosen axis, from lowest to highest. Combine with **Reverse** to go the other way. |

## Behaviour notes

- **No movement**: world-space positions, rotations and scales are kept.
- **Existing parents**: the root of the chain keeps its current parent, so you can attach a chain to an existing hierarchy. If that parent is itself part of the new chain, it is cleared to avoid a dependency loop.
- **Undo**: the operation can be undone with Ctrl+Z / Cmd+Z.
- The operator is only available in Object Mode with at least two objects selected; otherwise the menu entry is greyed out.

## Changing the shortcut

Open **Edit > Preferences > Keymap**, search for *Chain Parent* (by name), and change or disable the entry under **3D View > Object Mode**.

On Windows, some keyboard layouts treat Ctrl+Alt as AltGr. If Ctrl+Alt+P conflicts with a character on your layout, assign a different key here.

## Building

From the add-on folder, with Blender on your `PATH` (on macOS use `/Applications/Blender.app/Contents/MacOS/Blender`):

```sh
blender --command extension build
blender --command extension validate chain_parent-1.0.0.zip
```

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

© 2026 Nebula Computational Design — [www.nblcd.com](https://www.nblcd.com) — info@nblcd.com
