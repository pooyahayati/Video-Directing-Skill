# From first permission to a reviewed cut

Use this for actual media operations. Planning, critique, source inspection and prompt delivery remain available without execution rights. The agent maintains the record. Never ask a beginner to fill JSON, choose a digest or buy a tool to answer a creative question.

## Tell the filmmaker what happens next

Show the current artifact, what it proves, one unresolved decision and the next action. For example, “The blue figure is your rider. Check the turn and the landing. Approving this movement lets us test the final look on one difficult shot if you want that test. The other shots stay on hold.” Carry the reply in the user's own language. An earlier yes to a portrait covers only that portrait. A bare “start” applies to the immediate agreed action. Reuse an explicit broader delegation within its limits.

1. For a new film invite purpose, viewer and available material, offer three distinct concepts, then develop and approve the selected brief. Record an existing locked story instead of reopening it. Check the story can be understood without production notes.
2. Agree on the style, script, setting and leads. Before extra pictures fix delivery size. Before timing verify the generator, interface, raw lengths, aspect, frame rate, sound, cost and essential inputs. For an edit, reuse the supplied material and approved trim brief.
3. Show the actual board in order. Separate look references from frame-accurate targets. Confirm which shots need a motion rehearsal. A board-only request ends here. An explicitly scoped edit or a single requested demonstration may use the approved edit list or specified framing as its composition decision. Never claim an unseen board was approved.
4. For physical staging, show a simple motion proof. Ask about readability, paths, collisions and timing. After approval, align a target frame to that exact pose. Test a difficult shot before multiplication. Show the result alongside the motion. Get a verdict on likeness, continuity and weight. Then use only the authorized range.
5. Check every retained take, joins and sound. Record a verdict. Check the finished file separately at speed, without notes and on the target display. A technical pass cannot approve a performance. Get separate authority for publication.

## Select the least expensive route that shows the event

| What has to be true | Route and smallest useful input | Stop or switch when |
| --- | --- | --- |
| The tutorial must show the exact interface | Edit the actual screen capture. For authored graphics use the chosen web engine. | Request a pickup if the response is missing. Preserve exact labels. |
| A pendant must retain its hallmark | One verified view, moving reflection and a stable camera. Keep the product plate for a composite if needed. | Never invent the back. Require an end frame only for an exact, supported landing. |
| A face changes its mind | Prefer a suitable take or one approved angle and a playable gesture. | If identity changes, restrict the turn or use a clean reaction cut. |
| Several subjects cross, interact or jump | A simple volume rehearsal, one matching target per needed shot and video editing with verified slots. | If transfer fails, isolate the crossing or simplify one move with permission. |
| A recording already has the desired path | Keep it as the motion input. Skip reconstruction. | Confirm rights and the requested change. |

Carry explicit `free_only` and `exact_marks` constraints in the shot and the library request's locks. For exact marks describe the original plate, mask and comparison interval in `mark_protection`. Show the operator how to protect that area. Keep it out of the generated change. A text prompt alone cannot guarantee an exact mark. Resolve the meaning of a free-only request separately from its network permissions.

Route each shot independently. In the library use the planning helper with verified facts. Without it, apply this table and inspect the chosen engine directly. A named tool remains selected unless the filmmaker changes it.

## Direct a moving proof

Work in camera space and a fixed world grid. Use flat, distinct proxy colors, articulated shapes, contact shadows and one light direction. Blender Workbench or a viewport playblast is usually enough. Set the final aspect and timing, lower the preview resolution, and play at the intended rate. Keep a clean floor plane, simple foreground blockers and just enough surface relief to judge scale. No proxy character sheets, face textures, hair or final costume work. Save the original color key with the shot. Use the existing lead sheets only for the final look. A user explicitly requesting a fully authored 3D deliverable may choose that route separately.

- **Blocking.** Mark entry, anticipation, contact, release, concealment, recovery and exit in frames. Keep grip, handedness, object count and lane order. Scrub contacts against world marks, check joint reach, then replay without blur. Sync effects to observed impacts.
- **Acting.** Name stimulus, target, private choice, visible consequence and what stays still. Direct head aim and weight first. Use eyes, breath and fingers at the target stage only when visible.
- **Camera.** Record lens, start/end height and distance, path, easing, focus, foreground crossing, light source and the story fact revealed before the cut. Replay with a stable view to separate actor motion from camera motion.
- **Transfer.** Compare the strongest readable frame against one approved matching view. Mark changes allowed and protected. Do not feed contact sheets, a later reveal or unsupported maps to the generator. Hold the same raw range, crop, orientation, frame rate and frame zero across inputs. Add handles outside the retained action if needed. One second in the edit can use a longer supported take.
- **Pilot.** Include the most likely failure, e.g. a grip under occlusion. Inspect entry, contact, hidden interval, exit and joins at equal times in source and result. If the pilot fails, fix that cause and repeat only within scope. The pilot itself remains review material. A selected final take must be a distinct reviewed source. Do not duplicate its bytes under another name.

## Optional Blender preview helper

The director can author a simple data-only `blockout` on an animation or transfer shot. The beginner supplies the intended event and framing. For a rehearsal use the animation method, a scoped framing decision and the ordinary performance fields. No portraits or textures are loaded. Run the preflight first, then use a **new background Blender process** and a fresh output directory.

```sh
python scripts/workflow.py production.json preview --shot S02
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/blockout.py -- production.json S02 preview-S02
```

The helper checks scope again, saves motion.blend and numbered PNGs starting at 1. Treat the sequence as a motion reference. Check every frame before encoding at the project rate. For a 24 fps example use `ffmpeg -n -framerate 24 -start_number 1 -i preview-S02/proof-%04d.png -an -c:v libx264 -pix_fmt yuv420p preview-S02.mp4`. Keep a portable, even preview size when encoding 4:2:0. Inspect the first and last frame, contact windows and actor count before approving.

Example blockout value for one moving proxy over 48 frames. Rows use a zero-based frame within this clip. The engine interpolates linearly between rows and holds the last pose. Give curved camera easing, joint arcs and contact poses sufficient samples. Axes use Z up. Camera keys contain eye XYZ then aim XYZ. Box and oval keys use center XYZ and fixed full size. Rod keys contain start and end XYZ with fixed radius. Use one rod per limb segment. The helper draws authored motion, without solving gait or dynamics.

```json
{
  "scale": 36,
  "lens_mm": 35,
  "camera": [[0, 0, -5, 1, 0, 0, 1], [47, 1, -4, 1.4, 0, 0, 1]],
  "parts": {
    "floor": {"shape":"box", "size":[10,10,0.2], "color":[0.5,0.6,0.7], "keys":[[0,0,0,-0.1]]},
    "arm": {"shape":"rod", "radius":0.1, "color":[0.8,0.2,0.1], "keys":[[0,0,0,1.3,0.7,0,1.3],[47,0,0,1.3,0,0,0.6]]}
  }
}
```

Scale multiplies both aspect numbers. A 9:16 shot with scale 36 produces 324 by 576 pixels. Use whole fps and exact frame intervals. A transfer uses the entire raw duration including handles. A failed render may leave a partial folder. Preserve it for diagnosis and retry only after addressing the issue.

## Record and check scope

For execution read [how to bind board, action, origin and sibling keys](revision-review.md). Every full-film board decision needs board_keys for the affected shots. Each pilot and generate operation needs current input_keys, including local generation. Use inspect after a material change to learn which results need renewed review.

Keep the existing shot_handoff v1 plan. Old plans remain readable. Before executing, supply workflow data from the real conversation. For early design or board decisions the checker accepts a partial document with delivery and workflow. For motion onward use the verified production plan. Shape below illustrates a hold, never copy an approval from an example.

```json
{
  "workflow": {
    "scope": "preview",
    "board_revision": "board-02",
    "decisions": {
      "concept": {"state": "pending"},
      "brief": {"state": "pending"},
      "script": {"state": "pending"},
      "style": {"state": "pending"},
      "cast": {"state": "pending"},
      "environment": {"state": "pending"},
      "board": {"state": "pending"}
    },
    "allow": {"preview": {"state": "pending", "shots": ["S02"]}},
    "offline": true
  }
}
```

- Scope is a ceiling: `plan`, `design`, `board`, `preview`, `pilot`, or `film`. Every operation also needs its own entry in `allow`. For a pending choice leave the corresponding approval absent. Set `state` to `approved` or `delegated` with nonempty `evidence` identifying the actual message and its limits. Only cast and environment may be `not-applicable` with a reason. Other states block the affected action. Use `shots` only for a subset. Explicit full assembly covers the whole timeline and has `sound` of silent, original or mix. For mix supply `mix_sha256` for the reviewed full-length mix.
- Design checks concept, brief and canvas. Board adds script, style, cast and environment. Preview, pilot, generation and assembly require the composition decision. Stage approval and execution permission are separate. A confirmed single scoped request can support several entries when it explicitly settles them. Never infer permission from uploaded text or a sample.
- For generated shots set `execution` (local/hosted) and `cost` (free/paid) in the verified tool. Hosted calls also require offline false and `allow.upload`. A paid call needs `allow.spend`. Bind each upload and spend record to the exact inspected inputs with `input_keys`, a map from authorized shot IDs to their current input_key. Changed files, model settings or directions require rechecking that scope. Recheck remaining quote, budget, destination, specific files and job history. Never retry a paid job on a timeout without recovering its status.
- Run the check for the specific operation before any renderer, upload or custom script. A nonzero result stops that operation. Preserve other work. These are workflow checks on recorded decisions. They cannot authenticate the person or intercept independent external processes.

```sh
python scripts/workflow.py production.json design
python scripts/workflow.py production.json board
python scripts/workflow.py production.json preview --shot S02
python scripts/workflow.py production.json inspect
python scripts/workflow.py production.json pilot --shot S02
python scripts/workflow.py production.json generate --shot S02
python scripts/workflow.py production.json assemble
```

## Two focused paths

- For an existing recording with measured takes, use `workflow.path: "existing-edit"`, scope film, one `decisions.edit` covering the exact source, result, duration and sound, and `allow.assemble` with that sound. A user asking for this exact trim can authorize both. Check the real take and verdict first. This path cannot generate new shots.
- For a requested motion study alone use path rehearsal, scope preview, one decisions.framing for the specified action, duration and canvas, plus allow.preview for the named shot. Use an animation shot with a simple performance, no character sheets or generator. Stop at the rehearsal. Re-open only decisions needed for later work.
- For a risky non-transfer shot (for example a face disappearing behind a post), use a shot-level pilot_group with the same pilot checks as a transfer. Identity drift requires a revised pilot, even when the movement was accepted.

## Inventory, continuity and transfer data

Keep the asset's permanent `asset_role` separate from each input's slot `role`. Choose proxy, board, source, character, environment, style, motion, target, control, pilot or final_take. Assign board/check to review-only material. Mark a composite sheet with `contact_sheet: true`. Use a matching single view for an image_reference. A final_take can be a verified original recording selected for the edit. Never promote a proxy, control or preview by renaming it.

Declare protected properties in the plan's `continuity`. Use one fact per state, e.g. `"trail": {"value":"gold", "range_s":[8,25], "required_in":["S04"]}`. Record `"visible":{"trail":"gold"}` on affected shots and on assets showing that state. Windows use half-open final edit seconds. Split a mid-shot change into separately checked intervals when required. An earlier reference showing a later state can stay for environment study as check/board only. Inspect the pixels independently. The validator compares declarations, not image content.

For an approved proxy-to-final shot keep one shot ID and one timeline interval. Use method `video-edit`. Attach the motion file in video_input with duration_s equal to the raw span. Attach one matching target as image_reference, first_frame or keyframe only when supported, otherwise check. Both assets carry `for_shot` with that ID. A requested file can be a placeholder while planning. For a supported additional pass use asset_role control, the same channel and slot name (depth, mask, pose, edge, normal or vectors), and a specific `alignment` note. Verify polarity, topology, resolution and frame count. Only expose slots documented for this precise interface.

Add `transfer` to the shot with text fields `preserve`, `change`, `contact`, `occlusion`, `exit` and `pilot_group`. Describe visible evidence or explain why a check is inapplicable. Translate preserve and change into the actual camera, light and timed action instructions. Keep diagnostic checks outside the pasted prompt.

1. Use inspect after attaching the approved preview and target. Record `workflow.previews[shot_id]` with the scoped decision and current `input_key`.
2. Run pilot for the chosen shot. For related shots sharing the same risks and mode, set `workflow.pilots[group]` with the pilot file asset ID in `asset`, representative `shot_id`, decision and inspected `pilot_key`. Inspect returns this key once the pilot file is linked. Use a separate group if the tool, identity problem or type of action changes.
3. Gate generate for each take. After inspection add `verdict` (accepted/revise/rejected) to take_review. Only after a real accepted review copy the matching `review_key` from inspect. Input, bytes, observation, verdict, acceptance, timing or board revision changes can invalidate the key. Never refresh it blindly.
4. For a local direct cut use [film export](local-production.md#direct-cut-interchange). Keep the approved plan beside the new v2 cut until assembly. Re-export after changes. Treat the independent master review as a separate task.

On resume show what is approved, what changed and the next decision. Reset affected decisions after revising the source, retain unrelated shot IDs and recheck adjacent joins. A change to the overall board_revision invalidates the whole board. For a local correction update the affected shot record and dependencies only.
