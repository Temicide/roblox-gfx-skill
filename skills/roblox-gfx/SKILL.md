---
name: roblox-gfx
description: Make a Roblox GFX render - a transparent PNG of one player's real avatar, posed on an R6 rig to match a reference image and lit like a showcase/poster (matte soft-plastic look, coloured rims, rounded blocky limbs, contact shadow). Use whenever the user says "make a GFX of my avatar", wants a Roblox avatar render/thumbnail/banner character, gives a username plus a pose reference, or wants to re-pose, re-light or re-export an existing GFX scene. Drives Roblox Studio (avatar export) and Blender (scene, pose, light, render).
---

# Roblox GFX: username + pose reference -> transparent PNG

> Paths and tools live in `LOCAL.md` next to this file (rig .blend, Blender app, output root).
> Read it first. If it is missing, copy `LOCAL.example.md` to `LOCAL.md` and ask the user for the
> paths (or use env vars `GFX_RIG`, `GFX_OUTPUT`).
>
> Needs: Blender 5.x (tested 5.3) with the Blender MCP add-on for live review, Roblox Studio with
> its MCP server, and the Aeresei R6 IK+FK rig (free, not bundled:
> https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v25/3586405).

v2 = **one character per render**, cheat-to-camera posing, five looks. Not yet: group shots, held props/weapons,
background plates, bendy elbows/knees.

## Pipeline (per character)

Outputs: `<output root>/<username>/` -> `export/` (OBJ, MTL, atlas PNG), `scene.blend`,
`preview_NN.png` (+ `_onbg.png` review composite), `final.png`.

1. **Studio: build + export. MCP only - never computer control.** The user fills in the
   save dialog; you wait.
   - Start the watcher FIRST, in the background (Bash `run_in_background`), so its start
     time predates the save:
     `python3 scripts/wait_for_export.py --timeout 900`
     It waits for any new `.obj` (+ its `.mtl`) to finish writing in Documents, Desktop,
     Downloads or the output root (a few folders deep; add `--dir PATH` for elsewhere)
     and prints `EXPORT_OBJ <path>`.
   - Run `scripts/studio_load_avatar.luau` with `execute_luau` (Edit) after replacing
     `USERNAME`. It builds the R6 model with HumanoidRootPart at (0,3,0), strips package
     meshes, selects it and calls `PluginManager():ExportSelection()` deferred. Studio's
     save dialog opens.
   - Tell the user, then **stop and wait**: "The Export Selection dialog is open in
     Studio - type a name (suggestion `gfx_<username>.obj`), pick a folder (suggestion
     `<output root>/<username>/export/`), press Save." Do not poll, take screenshots or
     touch the dialog. The watcher finishing (or the user saying where they saved it)
     is your signal. On TIMEOUT, ask the user for the path.
   - `python3 scripts/collect_export.py <username> <EXPORT_OBJ path>` moves the OBJ,
     its .mtl and the textures the .mtl names (generic names like `Handle1_diff.png`,
     overwritten by the next export into the same folder) into `export/` as
     `gfx_<username>.obj`.
2. **Build the scene** (headless, ~1 s):
   ```
   "<Blender>" -b --disable-autoexec --python-exit-code 1 --python scripts/gfx_cli.py -- build <username> save
   ```
   Opens the rig, hides the rig's own body meshes, imports the OBJ split by group, binds
   the six Studio body parts to the deform bones, attaches accessories to the nearest
   part's control bone, rounds the torso and limbs, and sets legs to FK. Check the printed report: all six body
   parts found, each accessory on a sensible part.
   - For old scenes with a thin inner rectangle, rebuild from the original export in a
     separate output directory. Copy the export folder there under the username and set
     `GFX_OUTPUT` to the new root. Reapply the pose and lighting. Rendering an existing
     scene keeps its old geometry. Preserve manual edits in the original file.
3. **Pose from the reference.** Look at the reference, write `gfx/<username>/pose.json`
   (schema in `scripts/pose.py`; examples `presets/pose-*.json`), including a `"camera"`
   block matched to the reference angle. Render, compare side by side with the
   reference, correct, repeat. **Show every preview to the user.**
   ```
   ... gfx_cli.py -- pose <path|preset> lights studio-warm preview save
   ```
   Run against the scene: put `"<.../scene.blend>"` right after `-b`, and drop `build`.
4. **Cheat to camera** (see section below): `audit`, add `"cheats"` to pose.json, preview +
   `witness`, show both. Repeat until the audit is clean or the user accepts a flag.
5. **Look + lights** (two axes): `look <name>` = engine, colour management, materials, shadow
   type, compositor post and a default light rig (`presets/look-*.json`): `matte` (default,
   = v1), `cartoony`, `shiny`, `semi-realistic`, `realistic`, `toon`. Then optionally `lights <rig>` to
   change only the light mood: `studio-warm`, `poster-red-rim`, `poster-blue-rim`,
   `strip-gloss`, `hdri-soft`, `hdri-outdoor`, `toon-key`. `lights` alone (no look) still sets
   materials like v1. `noshadow` drops the shadow.
6. **Review gate - STOP.** Open the scene in the user's Blender (MCP:
   `bpy.ops.wm.open_mainfile(filepath=...)`), send the preview, and wait. The user may
   tweak bones/lights/camera by hand or ask in chat.
7. **Final** only when the user says so. From the MCP in the LIVE scene (keeps their edits):
   ```python
   import sys; sys.path.insert(0, "<skill>/scripts")
   import importlib, render; importlib.reload(render)
   result = render.final()        # locks the on-screen pose into keys first
   ```
   Report `check`: `ok` needs RGBA, corner alpha 0, silhouette clear of the frame
   edges (projected meshes), every accessory bound. Send `final.png`.

From the MCP every module works on the live file the same way (`pose.apply_pose`,
`light_presets.apply`, `camera.setup`, `render.preview`). Prefer the live path once the
user is reviewing, so what they see is what renders.

## Cheat to camera (scripts/cheat.py)

The render camera is the only judge: no gap, float or clipping may be VISIBLE from it; anything
it can't see is allowed (pro animation practice: Glitch Productions, Encanto, SFM). Match the
reference honestly first, then cheat. Cheats live in pose.json as intent and run AFTER the
camera, followed by `camera.refit()` (lens + shift only, the camera never moves, so ray-based
cheats stay exact). The CLI `preview` does camera -> cheats -> refit -> audit -> render.

```json
"cheats": [{"op": "unforeshorten", "part": "right_arm", "amount": 0.5},
           {"op": "scale", "part": "right_arm", "s": 1.1},
           {"op": "slide", "part": "left_arm", "depth": 0.4}]
```
Parts: `head torso right_arm left_arm right_leg left_leg prop:<object>`.

| op | params | use |
|---|---|---|
| `slide` | `k` or `depth` | same picture, new depth (homothety about the camera): fix visible clipping, reorder overlaps, make contact |
| `toward` | `studs` | same spot, bigger: forced-perspective fist/foot/prop at the lens |
| `screen_move` | `x`,`y` studs | open negative space, fix tangents |
| `screen_rotate` | `deg` | change the 2D angle only |
| `unforeshorten` | `amount` 0..1 | limb aimed at the lens reads as a stub: tip it toward the picture plane |
| `face_camera` | `deg` | box seen edge-on: turn a face to camera |
| `scale` | `s` | emphasis (1.05-1.2); Positioner bone, so hats/accessories follow |
| `reattach` | - | put a moved joint back on its socket's ray (gap hidden) |

`cheat.audit()` flags with measured values + suggested ops: `foreshortening` (screen/true
length < 0.55), `joint_gap` (> 3 px and visible), `visible_clip`, `face` (< 60% visible),
`merged_limb` (> 70% inside the torso silhouette), `tangent` (edges 0-4 px apart), `twinning`,
`prop_size` (< 0.6 of head height). `render.witness()` = main view | 75 deg orbit (shows the
cheat off-camera); `render.silhouette()` = 150 px black mask (icon read).
Amounts (practitioners publish almost none; these are starting points): keep a rigid limb
20-35 deg off the view ray (`unforeshorten` until the audit ratio >= 0.55), near fist/prop
1.1-1.3x, `slide` freely. Encanto's arm cheat was set for an 85 mm lens. A cheat along the ray
mostly shows through its SHADOW: check the contact shadow still lands plausibly.
Needs bendy limbs (not possible on rigid R6): lengthening or tapering one limb, curving the spine.
Lens: 85-135 mm flattens depth (slides invisible, safest for heavy cheats); 24-35 mm close and
low exaggerates near parts by itself; 50-70 mm neutral. Camera extras: `focus` (`bbox`/`head`/
`chest`), `dof` `{"fstop": 2.8, "focus": "head"}` (off by default: blur halos alpha edges).

## Looks (scripts/looks.py)

| look | engine / view | surface | shadow | post |
|---|---|---|---|---|
| matte | Cycles, AgX MHC | rough 0.9, spec 0.15 | catcher | - |
| cartoony | Cycles, AgX Punchy +0.15 EV | rough 0.55, spec 0.35 | catcher | saturation 1.15, light bloom |
| shiny | Cycles, AgX Punchy | rough 0.35, coat 0.8 @ 0.05 | catcher | light bloom |
| semi-realistic | Cycles, AgX Base | rough 0.65, skin SSS 0.15, sheen 0.3 | blob | bloom, warm grade, vignette |
| realistic | Cycles, AgX Base | rough 0.55, skin SSS 0.25, sheen 0.5, bump 0.15 | blob | vignette |
| toon | Eevee, Standard | 3 flat bands (Shader to RGB) | blob | 4 px sticker outline |

Skin SSS uses a skin mask: the head atlas colour under the head's top faces, matched per texel
(one atlas holds skin and clothes). Post is built in `scene.compositing_node_group`; bloom
alpha = max(alpha, glow) so glow survives on the transparent PNG; outline px scales with the
render size.

## Pose spec cheat sheet (degrees; front = +Y, character's right = +X)

| group | keys |
|---|---|
| root (whole body) | `turn` (+ toward its left), `lean_back`, `lean_left`, `offset` [x,y,z] |
| torso (pivots at hips) | `lean_back`, `turn_left`, `lean_left` |
| chest | `fwd`, `side` (studs; 0.5 ~ 18 deg) |
| head | `look_up`, `turn_left`, `tilt_left` |
| right_arm / left_arm | `forward` (raise in front), `out` (raise sideways), `twist` |
| right_leg / left_leg | `forward` (kick forward), `out` (spread), `twist` |
| raw | `{"Bone": {"rot": [x,y,z], "loc": [...]}}` bone-local escape hatch |

Arm `forward: 90` = pointing straight ahead; `forward: 170, out: 10` = arm up beside the
head (hand near the ear, as in a "gun up" pose). Angles compound X->Y->Z.
Camera: `yaw` (+ orbits toward its right), `pitch` (+ looks down), `lens`, `aspect`
(portrait/square/landscape), `margin` (1.15), `roll`.

## Rig facts (measured 2026-12-18, Aeresei R6 IK+FK v2.5, Blender 4.5 and 5.3 identical)

- Two armatures: **pose `__PrimaryArmature`**, never `InternalArmature` (slave, constraint-driven).
- Working controls: `MasterControl`, `LowerTorso-FK`, `UpperTorso-IKTarget` (loc only),
  `Head`, `RightArm_FK`/`LeftArm_FK`, `RightLeg_FK`/`LeftLeg_FK` (only with legs in FK),
  leg IK targets. **Inert:** `Spine`, `Torso_FK`, `UpperTorso-IKTarget` rotation,
  leg FK bones while legs are in IK.
- IK/FK switches are custom props on the settings EMPTIES (`Right Leg`, `Left Leg`,
  `Right Arm`, ...: `"IK/FK"`, 0.0 = FK). Ships arms FK, legs IK. build_scene sets legs
  FK and keys it.
- `ArmatureAction` (289 F-curves, rest at frame 0) overwrites un-keyed poses at render.
  The GFX pose is keyed at **frame 1**; `render` re-keys the on-screen pose first.
- Rig body meshes' `hide_render` is **driven** by the BodyType setting: exclude their
  collections instead (build_scene does).
- Embedded scripts (RigBootstrap/Events/Utilities/Settings/Selector) were reviewed:
  UI panels, appearance save/load to the Blender config dir, sync handlers. No network,
  no subprocess. They load fine in 5.3. No "Cautioned" add-on is referenced.

## Traps found building this

1. **Studio packs body, face, clothing and accessories into ONE atlas whose layout
   changes per avatar.** The rig's "Choose Rig Texture" only fits the atlas it was made
   with. Use Studio's own body meshes (their UVs match) bound to the rig's bones.
2. **The "double square" giveaway.** Roblox's own R6 meshes are a flat box with a ~0.065-stud
   45 deg chamfer and hardened normals: a flat panel in a thin frame. Copying that (thin bevel +
   harden normals) reads as a raw export, and viewers spot it as automated. Subdivision on
   Studio's triangulated boxes pinches into ovals. `build_scene.rounded_body` rebuilds each body
   box as a quad grid with a wide 8-segment bevel (0.15 limbs, 0.18 torso), sets EXACT normals of
   the ideal rounded box (averaged smooth normals drew an inner rectangle under rim lights), and
   re-projects UVs per side, clamped 1.5 texels inside each island (or edge lines bleed in from
   the atlas neighbour). Reserve the bevel width before spacing grid cuts. Otherwise
   Blender clamps the bevel to one cell and the normals draw an inset frame. Inspect the
   chest and arms under rim light. If a line remains, compare with a plain material on a
   temporary copy to distinguish shading from painted shirt borders.
3. **Gloss kills the look.** The references are matte soft plastic. Roughness ~0.9,
   Specular IOR Level ~0.15, big soft area lights, AgX Medium High Contrast. Small hard
   rims + roughness 0.6 + High Contrast read as shiny vinyl.
4. Rim lights behind the character cast long shadows TOWARD the camera: a grey haze over
   the whole floor of the PNG. Only the key casts shadows.
5. A big shadow-catcher plane leaves the corners semi-opaque (world occlusion + noise).
   Use a disk, sized to stay in frame (min 2.4 studs), then `clean_alpha` zeroes the
   isolated 1-3% alpha speckle Cycles scatters on the empty background whenever a
   catcher exists.
6. Area lights are visible to camera rays by default; a big one near the frame edge
   puts faint alpha down a whole edge. Lights get `visible_camera = False`.
7. Judge "nothing cropped" from the projected meshes, not alpha: the contact shadow may
   legitimately reach the frame.
8. First Cycles render on a machine compiles Metal kernels (~2 min); later ones take seconds.
9. Relative render paths resolve against the .blend: everything uses absolute paths.
10. **Scale on this rig:** `*_FK` scale is inert; mesh-object scale pivots at the world origin.
    Scale the `*_Positioner` bones (or `Head`); keys must include `scale` or the action resets it.
11. Copying a scene.blend elsewhere loses its relative texture paths (magenta avatar): copy
    `export/` beside it.
12. HDRI worlds make the Cycles shadow catcher show a hard grey disk (world occlusion): HDRI
    looks use the `blob` shadow. Eevee ignores catchers too; the blob material must be BLENDED
    (DITHERED is noisy).
13. Blender 5.x compositor: vector sockets are 2D, Glare/SetAlpha modes are menu inputs, math
    and mix are `ShaderNodeMath`/`ShaderNodeMix`, the tree is a node group.
