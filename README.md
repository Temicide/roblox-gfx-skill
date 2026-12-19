# Roblox GFX from reference images

**Bring a reference image and a Roblox username.** This agent skill uses Roblox Studio and Blender to recreate the parts of the image you care about, from a character’s pose to the framing, lighting and setting of an entire scene.

![A white-haired Roblox avatar sitting beneath a chalkboard in a grainy black-and-white classroom](docs/after-class.png)

*After class* — A photograph of **Bobby Fischer** inspired the seated pose and camera angle. The classroom was built in Blender, and the grain comes from Cycles sampling.

[Install](#install) · [Start with a reference](#start-with-a-reference) · [More examples](#more-examples) · [Run from the terminal](#run-from-the-terminal)

## Start with a reference

Attach a photo, illustration, screenshot or sketch. Tell the agent what you want to keep and what you want to change. For example, you could ask for any of these:

> **Full scene** — Use this photo as the reference for ExamplePlayer. Keep the low camera, the slouched pose and the empty space on the right. Move the scene to a train platform at dusk.

> **Thumbnail** — Match the wide angle and the bike coming toward the camera. Put my avatar on the bike and leave the upper left clear for a title.

> **Transparent portrait** — Use just the pose from this illustration. Keep my avatar’s hair and glasses, add a blue rim light and render on transparency.

The agent reads the composition, finds or exports the avatar, and stages the shot with editable geometry, materials and lights. Reference images guide the work. Their pixels stay out of the render.

The skill keeps the avatar’s original outfit by default. Requested wardrobe changes use real catalog items equipped in Studio. For full scenes, the [review guide](skills/roblox-gfx/references/scene-review.md) covers vehicle placement, hand contact and local signage. Game thumbnails include a small preview so you can judge the title and action at browsing size.

If Studio opens **Export Selection**, save the OBJ with its MTL and textures. The agent can reuse a matching export on later projects. Review the camera preview alongside the reference and ask for adjustments before approving the final PNG and editable Blender scene.

## Install

```bash
npx skills add Temicide/roblox-gfx-skill
```

1. Choose the agent you use with Roblox Studio. You'll need **Roblox Studio with MCP**, **Blender 5.x** and **Python 3**. Blender MCP enables live review and manual adjustments.
2. Download [Aeresei’s free R6 IK + FK rig v2.5](https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v25/3586405). Keep the rig in a permanent location.
3. In the installed skill folder, copy [LOCAL.example.md](skills/roblox-gfx/LOCAL.example.md) to `LOCAL.md`. Set the Blender executable, rig path and output folder. You can override the last two with `GFX_RIG` and `GFX_OUTPUT`.

## More examples

### Portrait lighting

![The same R6 avatar in red rim light, warm studio light and blue rim light](docs/r6-studio-lighting.png)

*One pose, three lighting rigs.* From left to right, `poster-red-rim`, `studio-warm` and `poster-blue-rim`.

### Group poster

![Team Japan poster with eight faceless Roblox avatars, a Japanese flag and the AVL league logo](docs/team-japan-avl.png)

*Team Japan · AVL* — Eight Studio avatars in two rows, with semi-realistic materials and subtle glow. The flag, lettering and league badge were staged separately in Blender.

For scenes with several characters, the optional `roster` helper poses each avatar separately and assembles the cast in one editable scene. Each character has a named collection and a parent object. The assembled meshes keep their textures and accessories. Keep the pose files to rebuild from the rigs.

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

The first five looks use Cycles. Toon uses Eevee. The gallery shows the finishes against backgrounds. The avatar commands below export transparent PNGs.

### Faces and glow

| Request | Setting | What changes |
| --- | --- | --- |
| Keep the original face | `"faceless": false` | Uses the Studio appearance. This is the default. |
| Make everyone faceless | `"faceless": true` | Gives each head its own skin material. Individual avatars can override it. |
| Reduce the glow | `"glow": "subtle"` | Adds a narrow halo to bright edges. |
| Adjust the intensity | `off`, `subtle`, `medium`, `strong` or a number from 0 to 1 | Changes bloom independently of the lighting and color grade. |

Some faces include a separate mask or a sculpted mouth. Inspect the preview before hiding accessories. The [faceless controls](skills/roblox-gfx/SKILL.md#faceless-controls) explain how to hide a specific overlay, turn the blank side of a head forward or supply a skin color.

## Run from the terminal

These commands prepare avatars for a shot. The agent interprets the reference and builds the environment in Blender. The command-line helpers take pose and scene settings as input.

Clone the repository and run these commands from its root with Blender on your PATH. Set `GFX_RIG` and `GFX_OUTPUT` in your shell for these commands. Use a fresh output folder for new work. Each avatar needs a separate Studio export, as shown below.

```text
$GFX_OUTPUT/
  PlayerOne/export/
    gfx_PlayerOne.obj
    gfx_PlayerOne.mtl
    Handle1_diff.png
```

Keep all textures named by the MTL. Different avatars often use identical filenames.

### Single avatar

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- \
  build PlayerOne pose confident look matte lights studio-warm faceless glow subtle preview save
```

### Multiple avatars

Copy [roster-example.json](skills/roblox-gfx/presets/roster-example.json) to `cast.json`. Replace the usernames with the names of your export folders. Choose a fresh output name for each new build.

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- roster cast.json preview save
```

The example writes `Lineup/scene.blend` and a numbered preview under your output folder. To change the glow without rebuilding the roster, reopen the saved scene.

```bash
blender -b "$GFX_OUTPUT/Lineup/scene.blend" --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- glow medium preview save
```

After approval, use `final` for a 16-bit RGBA cutout at 3000 pixels on the long side. For a full scene, use the scene’s own camera and render settings.

## Resources and license

- [Skill guide](skills/roblox-gfx/SKILL.md) · [Pose and camera research](docs/research.md)
- Tested with Blender 5.3.1. The artwork workflow uses Blender and Roblox Studio. Reference images guide the composition. Original Studio textures stay intact.
- [MIT license](LICENSE) for the code. Aeresei’s rig has separate terms. Avatar items and logos belong to their respective owners. Use assets you have permission to render.

This independent project is unaffiliated with Roblox Corporation.
