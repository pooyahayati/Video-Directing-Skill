# Board to image, movement and edit

## Build a board the user can read

For every sequence, identify its turning point. In edit order give each necessary shot a stable ID, approximate screen interval, purpose, source/method and an understandable panel. Place the subject in one instant, specifying pose, framing, key direction and the relevant surroundings. Add a middle or end panel if a single still cannot show the action or a join depends on its endpoint. For dialogue, mark eyelines and which character owns the reaction. In a full workflow, deliver and open the [visual storyboard](visual-storyboard.md) and ask the filmmaker to approve its revision. Keep a text-only request or a pending-image handoff clearly labeled. A storyboard thumbnail, an approved generation reference and a finished take can be different artifacts.

Pick the proof shot first when identity, hand-object contact, a novel look or an uncertain model behavior determines several later shots. Give the filmmaker one test card naming the file, slot, duration, motion and visible pass condition. The filmmaker runs it in their video tool. If they return the result, use it to refine dependent shots.

## Choose a method

For the pivotal unsettled event, [compare two stagings](creative-review.md#stage-one-difficult-shot). Weigh what each reveals, the risk and any extra input. Use the selected staging alone in the final prompt. A locked shot can still change through performance, occlusion or a moving reflection.

Use the [production handoff decisions](production-handoff.md) to record the reason, input inventory and cut dependency once. The [editable record](production-record.md) produces the full sequence table, timed JSON and copy-ready operator instructions after board approval.

| Material and requirement | Use | Hand off |
|---|---|---|
| An existing take already shows the event | Real footage or trim | Source file, observed range, destination and cut check. Omit a generation prompt unless requested as an alternative. |
| A new static composition establishes the shot | Text-to-image or a reference edit | Reference roles, one instant, pose, light, framing, texture, format setting, features that must match. |
| A selected image already fixes composition | Image-to-video | Start file, principal action or deliberate stillness, subject/scene motion, camera path or lock, timing and end pose. Avoid restyling the input by habit. |
| No binding first image and a simple action | Text-to-video | Establish who, where and initial composition before the action. Add the camera relationship, change and landing. |
| A precise start **and** landing matter | Supported first-and-last-frame mode | Attach two compatible images to their actual slots. Describe one physically plausible path and the detail that must survive the transition. |
| Identity or a setting must recur from a new angle | Supported subject or environment reference mode | Name the reference and the features it owns. The new shot gets its own entry framing. |
| Existing motion needs another surface treatment | Video-to-video or compositing | Original clip, protected timing and movement, permissible visual changes and check. |
| Exact typography or an official mark | Real asset and editor/composite | Exact approved file/text and layout area. Keep an editor instruction separate from generator prose. |

Give **one recommended method per shot**, with its reason and the required input roles. Mix methods within a sequence. For a continuous action in the same view, hand off the last clean frame of the selected take to the next start or use a supported extension. For a cut to a new angle, match the phase of the action, object state, screen travel, eyeline and set-relative light. Re-anchor to the original approved subject or environment when repeated generations drift. Do not promise that two keyframes will maintain identity or eliminate a cut. If an endpoint control is unavailable, choose a start frame and a motivated cut, a separate insert or real coverage.

Before asking for an end image, locate the edit's exit inside the raw take. If the editor needs only the first impact from an eight-second take, the approved starting image and an instruction to cut during the impact may be enough. Leave the optional end slot empty. When the following shot needs an exact stopping position, a compatible second image can anchor it. Prompt the action to arrive in time for the planned edit and hold. After generation, judge the actual cut frames and record the observed source interval.

## Direct an image

Confirm the output canvas before making any additional frame. Use [production design](production-design.md) for a missing room, background or story prop. Decide what the viewer must recognize in this frame. Choose only the useful axes from the [bank](bank-guide.md). When a face carries the beat, specify a physical cue and eyeline. When an object carries it, specify which side, material or state matters. Define where subjects stand relative to fixed landmarks. Describe the light by its source, direction, shadow and protected detail. Add a composition or lens cue only if it changes the frame. Reserve caption space only if requested. Never assume every image needs an equipment brand or a numerical camera setting.

**Still prompt.** “Overhead view of the working table in the source photograph. The folded red kite occupies the left half, and the spool rests on the right. A loose thread connects them. Preserve the reference folds, matte paper and daylight from the left. Keep both objects clear in the tall frame.”

**User action.** Attach the actual kite photo as the subject reference. Check the fold pattern and where the line meets the spool. If the photo already has this composition, use it directly as the starting frame.

## Direct video

Use one dominant action per short take when independent movements would overload the chosen method. Say **who moves relative to what**, where the action starts, how it develops and where it stops. For a moving camera give its path and landing. For a locked camera place the motion in the subject or environment. Preserve the approved frame's visible facts. If one action reveals an unseen critical side, obtain a reference, constrain the path or split coverage.

For each important shot, consult the light and camera choices in the bank. Choose a motivated source or a deliberate steady light. Choose a camera move **or an intentional lock**. In the director's notes keep the chosen IDs, what the audience must notice and a check at a particular moment. In the paste-ready text express the cue in physical terms. Describe the starting relationship, action, change in light or shadow when relevant, camera path and landing, and the final readable state. Avoid competing moves and repeating the starting photo's details. Text-to-video also needs the initial place, subjects, framing and light. Honor the agreed sound route and lip requirements in a supported audio field or the edit sheet.

When the motion direction feels generic, compare two ways to show the same beat. For a sealed envelope sliding out from under a door, a low fixed view lets the envelope cross a strip of hall light and stop at a waiting shoe. A lateral slide can start behind the shoe and travel just far enough for the seal to clear it. Choose the fixed view if the viewer should anticipate the arrival, or the slide if discovering the seal is the point. Consult `motivated-lighting` with `locked-off-shot` or `truck-or-slide`. Give the filmmaker the chosen version in one paragraph. Check that the seal can be read when the envelope stops and that the strip of light stays at the door. If the board already fixes a locked view, preserve that framing and direct the reveal through the subject and the light.

**A reveal in a moving shot.** With an approved photo showing part of a stamp on a clay cup, consult `grazing-light` and `dolly-in`. The point of both is to let the viewer read the stamp. “The potter slowly turns the cup toward the fixed workshop window. A narrow shadow traces the recessed rays of the stamp as it turns. The camera eases closer and settles as the final ray appears. Hold the full mark in view.” Check its shape at entry and when the camera settles. If the mark is unknown, obtain its reference before directing its reveal.

**Image-to-video prompt.** “A hand enters from the right and lifts the spool once. The loose thread gently straightens while the kite stays on the table. The camera holds its overhead position. End on the taut thread.”

**Text-to-video version.** “Overhead view of a wooden worktable in soft light from the left window. A folded red paper kite rests on the left beside a loose thread leading to a spool on the right. A hand enters from the right, picks up the spool once and holds as the thread straightens. Stay above the table and finish on the taut line.”

**Editor instruction.** Cut from the taut thread to the actual upward flight. If the brief allows location sound, bring the courtyard wind in just before the picture cut. Neither the cut nor split audio belongs in a still prompt.

## Neutral packet and provider export

Look up the selected model **and the surface that will run it** in the [video model field guide](video-models.md). Its handoff table maps the approved action to slots, settings and a prompt for the filmmaker. For timed direction, place beats on the raw take timeline and make the required action visible before the edit out. Maintain a separate field for the actual source trim until a take has been reviewed.

Use the model, mode and interface recorded during production setup. Ask only for a missing fact that affects the handoff. For an exploratory one-shot request with no known model, give a portable motion paragraph and label generation controls provisional. JSON is a representation, not a universal model input. If the user names a model, verify its current **specific interface** for available modes, image slot roles, duration, frame shape, audio behavior and documented fields. A web form, app and API may differ. Separate checks, filenames, duration of use in the edit and creative rationale from text pasted into a generation field. Explicitly label unsupported first/last frames, negative prompts, seeds, locks or numeric optics rather than silently promising them. A multi-shot sequence normally contains separate shot packets. Output one generator call for several shots only when the chosen interface supports that level of control and the user wants it.

For a beginner, separate three deliveries. (1) A **directing plan** can keep shot IDs, input roles, generation and edit durations, light/camera decisions, audio route, joins and checks in JSON. (2) In a **manual form**, identify exactly which file goes into which slot, what to select and which plain-language paragraph to paste. (3) For an **API request**, use only the documented fields and types for the chosen endpoint. A file path written inside prose does not attach an image. A model that documents structured shot input can use that exact format. The quality of motion still depends on the direction and the starting material. Support a plain-text-only request without requiring JSON.

[Runway image-to-video prompting](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide) · [Runway API request example](https://docs.dev.runwayml.com/guides/quickstart/) · [Adobe's documented keyframe and camera-control interactions](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-images.html). Check the current selected interface at use time.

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
  "technique_ids": ["locked-off-shot", "window-light"],
  "audio_plan": {"route": "post", "ambience": "courtyard wind at the join", "dialogue": null},
  "generation_duration_s": null,
  "source_range_s": null,
  "provider_settings": null,
  "acceptance": ["One lift", "Thread stays attached", "Red paper folds retain their shape"],
  "edit_note": "Cut to the real flight take on the upward movement."
}
```

A null still prompt here means the available frame already meets the need. If the user requested a full image and video prompt set, identify reused frames clearly and give optional reconstruction text if useful. If the required six seconds are unavailable in one supported generation, choose a longer supported duration with trim handles, divide the action at a motivated cut, use a real pickup or revise the edit timing with the user. Never enlarge an observed source interval by relabeling it.

Before sending a packet, [read the operator text independently](creative-review.md#compare-the-handoff) and find the exact event in the kept interval. Resolve missing or conflicting actions before the user spends a generation.

## Review a take

Compare the critical moment at entry, action, contact, exit and the join. Inspect identity, screen direction, setting, light side, deformation, unintended elements, audio and whether enough of the action survives the trim. Log shot/take ID, real file, observed defect/time, selected usable source range and one change for the next trial. If an issue falls outside the usable interval, trim rather than regenerating. When evidence is limited to a user's description, state the condition that would distinguish likely causes. Give the filmmaker the smallest useful revision and let them decide whether to run another take.
