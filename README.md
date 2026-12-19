# Roblox GFX for Blender

Give your agent a Roblox username and a pose reference. Get a posed R6 character in an editable Blender scene and a transparent PNG ready for your thumbnail, banner or player card.

![Three portraits of the same rounded R6 avatar lit with red rim, warm studio and blue rim lights](docs/r6-studio-lighting.png)

*One avatar, three lighting rigs.* From left to right, these portraits use `poster-red-rim`, `studio-warm` and `poster-blue-rim` with the `confident` pose and `matte` finish.

## Start with a reference

Attach a pose image and try a request like this one.

> Render my Roblox avatar in this pose. My username is ExamplePlayer. Use soft matte lighting with a blue rim. Show me the camera view before the final render.

The skill loads the avatar in Roblox Studio and opens **Export Selection**. Save the OBJ when prompted. Blender uses the exported clothing and accessories, rounds the torso and limbs, and binds the character to the R6 rig.

Review the preview and ask for changes to the pose, crop or lighting. With Blender MCP connected, you can also adjust the scene by hand. Once you approve the shot, the skill renders a 16-bit RGBA PNG at 3000 pixels on the long side.

## Choose a finish

![Six Blender renders of the pointing pose, labeled Matte, Cartoony, Shiny, Semi-realistic, Realistic and Toon](docs/r6-preset-gallery.png)

| Preset | What to look for |
| --- | --- |
| `matte` | Soft highlights that keep clothing details clear |
| `cartoony` | Stronger color and a light glow |
| `shiny` | Bright reflections along the rounded edges |
| `semi-realistic` | Soft skin shading, fabric sheen and a warm grade |
| `realistic` | Fine surface texture and outdoor lighting |
| `toon` | Three bands of shading and a sticker outline |

The first five presets use Cycles. Toon uses Eevee. The gallery backgrounds are for display. The render keeps its transparency.

## More examples

These scenes use the skill’s avatar workflow with custom staging in Blender. Both images are direct Cycles renders.

### Team Japan · AVL

![Eight faceless Roblox players in two rows beneath Team Japan lettering, with the Japanese flag above the AVL logo and player names and positions along the bottom](docs/team-japan-avl.png)

The avatar helper handles one player at a time. For this poster, eight Studio exports share one Blender scene. Staggered rows keep every head visible, and soft bloom catches the white frame. The roster splits around the league logo so longer names have room.

### After class

![A white-haired Roblox avatar seated against a classroom wall below a chalkboard in a grainy black-and-white scene](docs/after-class.png)

The low camera puts the viewer near the seated avatar. The chalkboard and empty wall establish the classroom, while soft shadows anchor the rigid legs to the carpet. The grain comes from Cycles sampling.

## Install

```bash
npx skills add Temicide/roblox-gfx-skill
```

Choose your agent, then copy [LOCAL.example.md](skills/roblox-gfx/LOCAL.example.md) to `LOCAL.md` in the installed skill folder. Set the Blender executable, rig file and output folder there. The environment variables `GFX_RIG` and `GFX_OUTPUT` override the last two paths.

You’ll need Blender 5.x, Python 3, Roblox Studio with its MCP server and the free [Aeresei R6 IK + FK rig v2.5](https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v25/3586405). Download the rig separately. The Blender MCP add-on enables live review. The examples here were rendered in Blender 5.3.1.

## Recreate the pointing pose

An arm aimed directly at the lens can look short. The [pose adjustments](docs/point-cheats.json) turn the arm slightly away from the lens and scale it up by 10%. The side view shows how that changes the pose in 3D.

![The pointing pose seen through the render camera and from 75 degrees to the side](docs/r6-camera-views.png)

To run the gallery example without opening Blender, clone this repository and run the following commands from its root. Set the paths for your machine. Place the Studio export in `$GFX_OUTPUT/Roblox/export/` with `gfx_Roblox.obj`, its MTL and the original textures. Use a fresh output folder to preserve any existing scene.

```bash
export GFX_RIG="$HOME/rigs/Aeresei_R6_IKFK_v2.5.blend"
export GFX_OUTPUT="$HOME/roblox-gfx"

blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- \
  build Roblox pose point look matte cheat docs/point-cheats.json preview witness save
```

Open `$GFX_OUTPUT/Roblox/` to find the editable `scene.blend`, the transparent preview and the two-camera comparison. To reproduce the blue-lit portrait above, replace everything after `build Roblox` with `pose confident look matte lights poster-blue-rim preview save` and crop the preview to the upper body.

The [skill guide](skills/roblox-gfx/SKILL.md) covers custom poses, camera controls and render checks. The [research notes](docs/research.md) explain the techniques behind them.

## License

[MIT](LICENSE). The avatar helper builds one R6 character at a time. The examples do not grant rights to the depicted avatar items or league logo. Aeresei distributes the rig under its own terms. This independent project is unaffiliated with Roblox Corporation. Render only avatars you have permission to use.
