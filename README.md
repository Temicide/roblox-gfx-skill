# Roblox GFX for Blender

Turn Roblox Studio exports into **posed R6 portraits and team lineups**. Give your agent a username, a pose reference or a roster. Review a Blender preview, adjust the lighting and take home an editable scene and a PNG.

![Team Japan poster with eight faceless Roblox avatars, a Japanese flag and the AVL league logo](docs/team-japan-avl.png)

*Team Japan · AVL* — Eight Studio avatars in two rows, with semi-realistic materials and subtle glow. The flag, lettering and league badge were staged separately in Blender.

[Install](#install) · [Try a portrait](#try-a-portrait) · [Build a lineup](#build-a-lineup) · [More examples](#more-examples) · [Run from the terminal](#run-from-the-terminal)

## Install

```bash
npx skills add Temicide/roblox-gfx-skill
```

1. Choose the agent you use with Roblox Studio. You'll need **Roblox Studio with MCP**, **Blender 5.x** and **Python 3**. Blender MCP enables live review and manual adjustments.
2. Download [Aeresei’s free R6 IK + FK rig v2.5](https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v25/3586405). Keep the rig in a permanent location.
3. In the installed skill folder, copy [LOCAL.example.md](skills/roblox-gfx/LOCAL.example.md) to `LOCAL.md`. Set the Blender executable, rig path and output folder. You can override the last two with `GFX_RIG` and `GFX_OUTPUT`.

## Try a portrait

Attach a reference and replace the username in this prompt.

> Use roblox-gfx to pose ExamplePlayer like this reference. Keep the original R6 proportions and the glasses. Make the head faceless, use warm studio lighting and show me a preview with subtle glow.

If a matching export already exists, the skill can reuse it. Otherwise, save the OBJ when Studio opens **Export Selection**. Keep the MTL and textures beside it. The agent builds the rigged portrait and shows you the camera view before the final render.

![The same R6 avatar in red rim light, warm studio light and blue rim light](docs/r6-studio-lighting.png)

*One pose, three lighting rigs.* From left to right, `poster-red-rim`, `studio-warm` and `poster-blue-rim`.

## Build a lineup

> Put PlayerOne, PlayerTwo and PlayerThree in one scene. Bring PlayerTwo forward. Use the confident pose on the left, keep PlayerThree’s face and make the other two faceless. Use semi-realistic materials and subtle glow.

The roster builder poses each player on a separate rig, then collects the rigid parts in **one Blender scene**. Each player has a named collection and a parent object for repositioning. Accessories follow their assigned body parts. The assembled scene contains editable meshes with packed textures. Keep the pose files if you want to rebuild from the rigs.

For a second row, move players up and back. Check the camera view for hidden faces and overlapping hair. The builder frames the group automatically. Poster backgrounds, type and branding are separate art direction steps.

### Faces and glow

| Request | Setting | What changes |
| --- | --- | --- |
| Keep the original face | `"faceless": false` | Uses the Studio appearance. This is the default. |
| Make everyone faceless | `"faceless": true` | Gives each head its own skin material. Individual players can override it. |
| Reduce the glow | `"glow": "subtle"` | Adds a narrow halo to bright edges. |
| Adjust the intensity | `off`, `subtle`, `medium`, `strong` or a number from 0 to 1 | Changes bloom independently of the lighting and color grade. |

Some faces include a separate mask or a sculpted mouth. Inspect the preview before hiding accessories. The [faceless controls](skills/roblox-gfx/SKILL.md#faceless-controls) explain how to hide a specific overlay, turn the blank side of a head forward or supply a skin color.

## More examples

### After class

![A white-haired Roblox avatar seated against a classroom wall below a chalkboard](docs/after-class.png)

A photograph of **Bobby Fischer** inspired the seated pose and framing. The classroom was built in Blender. The grain comes from Cycles sampling.

### Six finishes

![The same pointing pose rendered in matte, cartoony, shiny, semi-realistic, realistic and toon styles](docs/r6-preset-gallery.png)

| Look | Best for |
| --- | --- |
| `matte` | Soft highlights and readable clothing |
| `cartoony` | Vivid colors and a light bloom |
| `shiny` | Glossy reflections along rounded edges |
| `semi-realistic` | Soft skin shading, fabric sheen and a warm grade |
| `realistic` | Fine surface texture and outdoor lighting |
| `toon` | Flat shading and a sticker outline |

The first five looks use Cycles. Toon uses Eevee. The gallery shows the finishes against backgrounds. The portrait and lineup commands below export transparent PNGs.

## Run from the terminal

Clone the repository and run these commands from its root with Blender on your PATH. Set `GFX_RIG` and `GFX_OUTPUT` in your shell for these commands. Use a fresh output folder for new work. Each player needs a separate Studio export, as shown below.

```text
$GFX_OUTPUT/
  PlayerOne/export/
    gfx_PlayerOne.obj
    gfx_PlayerOne.mtl
    Handle1_diff.png
```

Keep all textures named by the MTL. Different avatars often use identical filenames.

### Single player

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- \
  build PlayerOne pose confident look matte lights studio-warm faceless glow subtle preview save
```

### Multiple players

Copy [roster-example.json](skills/roblox-gfx/presets/roster-example.json) to `team.json`. Replace the usernames with the names of your export folders. Choose a fresh output name for each new build.

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- roster team.json preview save
```

The example writes `Lineup/scene.blend` and a numbered preview under your output folder. To change the glow without rebuilding the roster, reopen the saved scene.

```bash
blender -b "$GFX_OUTPUT/Lineup/scene.blend" --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- glow medium preview save
```

After approval, use `final` for a 16-bit RGBA cutout at 3000 pixels on the long side. For a finished poster with a background, use the scene’s own camera and render settings.

## Resources and license

- [Skill guide](skills/roblox-gfx/SKILL.md) · [Pose and camera research](docs/research.md)
- Tested with Blender 5.3.1. The artwork workflow uses Blender and Roblox Studio. Reference images guide the composition. Original Studio textures stay intact.
- [MIT license](LICENSE) for the code. Aeresei’s rig has separate terms. Avatar items and league branding belong to their respective owners. Use assets you have permission to render.

This independent project is unaffiliated with Roblox Corporation.
