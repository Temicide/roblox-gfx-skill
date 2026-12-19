# roblox-gfx: an agent skill for Roblox avatar GFX renders

An [Agent Skill](https://skills.sh) that turns **a Roblox username + a pose reference** into a
**transparent PNG render** of that player's real avatar: posed on an R6 rig, cheated to camera,
lit and finished in Blender, with no hand work between steps except saving one export dialog.

![Six looks on one cheated pose](docs/looks.png)

## Install

```bash
npx skills add Temicide/roblox-gfx-skill
```

Pick your agent when asked (Claude Code, Codex, ...). For Claude Code globally:

```bash
npx skills add Temicide/roblox-gfx-skill -g -a claude-code
```

Then copy `LOCAL.example.md` to `LOCAL.md` inside the installed skill folder and fill in your paths
(or set `GFX_RIG` and `GFX_OUTPUT`). The agent asks for them on first run if missing.

## Requirements

- **Blender 5.x** (tested on 5.3), plus the Blender MCP add-on if you want live review in your open Blender.
- **Roblox Studio** with its MCP server (avatar build + OBJ export).
- The free **Aeresei "R6 IK + FK Blender Rig V2.5"**, not bundled:
  <https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v25/3586405>
- Python 3 (for the export watcher), a GPU is recommended (Metal / OptiX / CUDA / HIP / oneAPI are auto-picked).

## What it does

1. **Studio export**: builds the avatar as an R6 model and opens Export Selection; you press Save.
2. **Scene build**: imports the OBJ, binds the six body parts to the rig, attaches accessories,
   and rebuilds each body box as a clean rounded mesh (no "double square" bevel frame).
3. **Pose from reference**: a JSON pose spec in plain terms (`right_arm.forward: 85`).
4. **Cheat to camera**: camera-space moves that look broken from any other angle but read better
   from the render camera, the way animators and layout artists work:
   `slide` (same picture, new depth), `toward` (forced perspective), `screen_move`,
   `screen_rotate`, `unforeshorten`, `face_camera`, `scale`, `reattach`.
   An **audit** measures the shot (stubby foreshortened limbs, visible joint gaps or clipping,
   hidden face, arms lost in the torso silhouette, tangents, twinning, tiny props) and suggests
   fixes. A **witness** render shows the cheat from the side:

   ![Main camera vs witness](docs/witness.png)
5. **Looks** (`matte`, `cartoony`, `shiny`, `semi-realistic`, `realistic`, `toon`) and **light rigs**
   (`studio-warm`, `poster-red-rim`, `poster-blue-rim`, `strip-gloss`, `hdri-soft`, `hdri-outdoor`,
   `toon-key`), combined freely. Finishing (bloom, grade, vignette, sticker outline) happens in
   Blender's compositor and keeps the transparent background.
6. **Review gate, then final**: a 3000 px RGBA PNG with automatic checks (transparent corners,
   nothing cropped, every accessory bound).

## Headless use

```bash
blender -b --disable-autoexec --python-exit-code 1 --python skills/roblox-gfx/scripts/gfx_cli.py -- \
  build <username> pose point look shiny preview witness save
```

See [`skills/roblox-gfx/SKILL.md`](skills/roblox-gfx/SKILL.md) for the full workflow, the pose
and cheat specs, and the traps found building it. [`docs/research.md`](docs/research.md)
summarises the research behind the cheats and looks.

## Notes

- One character per render for now: no group shots, bendy elbows/knees or backgrounds.
- Not affiliated with or endorsed by Roblox Corporation. Render only avatars you have the right to use.

## License

MIT, see [LICENSE](LICENSE). The rig is by Aeresei and is distributed separately under its own terms.
