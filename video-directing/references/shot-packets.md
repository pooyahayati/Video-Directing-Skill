# Board to image, movement and edit

## Build a board the user can read

For every sequence, identify its turning point. In edit order give each necessary shot a stable ID, approximate screen interval, purpose, source/method and an understandable panel. Place the subject in one instant, specifying pose, framing, key direction and the relevant surroundings. Add a middle or end panel if a single still cannot show the action or a join depends on its endpoint. For dialogue, mark eyelines and which character owns the reaction. For a requested **visual** board, generate or draw the actual panels when authorized and equipped, or provide an explicitly labeled text board and the exact missing route. A storyboard thumbnail, an approved generation reference and a finished take can be different artifacts.

Pick the proof shot first when identity, hand-object contact, a novel look or an uncertain model behavior determines several later shots. Direct one bounded trial if execution is authorized, review it and carry the useful decisions forward. A suggestion to use a tool does not authorize an upload or paid generation.

## Choose a method

| Material and requirement | Use | Hand off |
|---|---|---|
| An existing take already shows the event | Real footage or trim | Source file, observed range, destination and cut check. Omit a generation prompt unless requested as an alternative. |
| A new static composition establishes the shot | Text-to-image or a reference edit | Reference roles, one instant, pose, light, framing, texture, format setting, features that must match. |
| A selected image already fixes composition | Image-to-video | Start file, principal action or deliberate stillness, subject/scene motion, camera path or lock, timing and end pose. Avoid restyling the input by habit. |
| No binding first image and a simple action | Text-to-video | Establish who, where and initial composition before the action. Add the camera relationship, change and landing. |
| Exact endpoints or multiple references | Supported endpoint/multi-reference mode | Explicit role for each file, plausible path and supported slots. If incompatible, split, use a real insert or match-cut. |
| Existing motion needs another surface treatment | Video-to-video or compositing | Original clip, protected timing and movement, permissible visual changes and check. |
| Exact typography or an official mark | Real asset and editor/composite | Exact approved file/text and layout area. Keep an editor instruction separate from generator prose. |

## Direct an image

Decide what the viewer must recognize in this frame. Choose only the useful axes from the [bank](bank-guide.md). When a face carries the beat, specify a physical cue and eyeline. When an object carries it, specify which side, material or state matters. Define where subjects stand relative to fixed landmarks. Describe the light by its source, direction, shadow and protected detail. Add a composition or lens cue only if it changes the frame. Reserve caption space only if requested. Never assume every image needs an equipment brand or a numerical camera setting.

**Still prompt.** “Overhead view of the working table in the source photograph. The folded red kite occupies the left half, and the spool rests on the right. A loose thread connects them. Preserve the reference folds, matte paper and daylight from the left. Keep both objects clear in the tall frame.”

**User action.** Attach the actual kite photo as the subject reference. Check the fold pattern and where the line meets the spool. If the photo already has this composition, use it directly as the starting frame.

## Direct video

Use one dominant action per short take when independent movements would overload the chosen method. Say **who moves relative to what**, where the action starts, how it develops and where it stops. For a moving camera give its path and landing. For a locked camera place the motion in the subject or environment. Preserve the approved frame's visible facts. If one action reveals an unseen critical side, obtain a reference, constrain the path or split coverage.

**Image-to-video prompt.** “A hand enters from the right and lifts the spool once. The loose thread gently straightens while the kite stays on the table. The camera holds its overhead position. End on the taut thread.”

**Text-to-video version.** “Overhead view of a wooden worktable in soft light from the left window. A folded red paper kite rests on the left beside a loose thread leading to a spool on the right. A hand enters from the right, picks up the spool once and holds as the thread straightens. Stay above the table and finish on the taut line.”

**Editor instruction.** Cut from the taut thread to the actual upward flight. If the brief allows location sound, bring the courtyard wind in just before the picture cut. Neither the cut nor split audio belongs in a still prompt.

## Neutral packet and provider export

Ask what the user will paste the output into only if it changes the deliverable. For unknown models, provide a plain prompt or valid **planning JSON**. JSON is a representation, not a universal model input. If the user names a model, verify its current **specific interface** for available modes, image slot roles, duration, frame shape, audio behavior and documented fields. A web form, app and API may differ. Separate checks, filenames, duration of use in the edit and creative rationale from text pasted into a generation field. Explicitly label unsupported first/last frames, negative prompts, seeds, locks or numeric optics rather than silently promising them. A multi-shot sequence normally contains separate shot packets. Output one generator call for several shots only when the chosen interface supports that level of control and the user wants it.

Example of a valid tool-neutral plan with a supplied start image. Filenames are **illustrative**, and source ranges are unknown until a take is inspected.

```json
{
  "kind": "directing_plan",
  "sequence_id": "SQ1",
  "shot_id": "S01",
  "status": "proposed",
  "delivery_aspect": "9:16",
  "edit_range_s": [0, 6],
  "method": "image-to-video",
  "inputs": [{"file": "kite-table.jpg", "role": "start_frame_and_kite_identity"}],
  "still_prompt": null,
  "video_prompt": "A hand enters from the right and lifts the spool once. The thread gently straightens while the kite stays on the table. Hold the overhead view and end on the taut thread.",
  "generation_duration_s": null,
  "provider_settings": null,
  "acceptance": ["One lift", "Thread stays attached", "Red paper folds retain their shape"],
  "edit_note": "Cut to the real flight take on the upward movement."
}
```

A null still prompt here means the available frame already meets the need. If the user requested a full image and video prompt set, identify reused frames clearly and give optional reconstruction text if useful. If the required six seconds are unavailable in one supported generation, choose a longer supported duration with trim handles, divide the action at a motivated cut, use a real pickup or revise the edit timing with the user. Never enlarge an observed source interval by relabeling it.

## Review a take

Compare the critical moment at entry, action, contact, exit and the join. Inspect identity, screen direction, setting, light side, deformation, unintended elements, audio and whether enough of the action survives the trim. Log shot/take ID, real file, observed defect/time, selected usable source range and one change for the next trial. If an issue falls outside the usable interval, trim rather than regenerating. When evidence is limited to a user's description, state the condition that would distinguish likely causes. A retry or rate limit alone is not a reason to submit a second paid job.
