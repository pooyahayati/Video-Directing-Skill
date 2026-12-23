# Direct and deliver a movie locally

Use this route when the user asks the agent to produce a moving proof or a finished video. An explicit handoff, prompt, style analysis, script, storyboard or review request ends at the requested artifact. Preserve the existing editor, approved shots and any explicit tool choice. A project may mix local shots and model shots.

## Agree on a result

Before each operation apply [the production checks](production-gates.md). A staging proof is a distinct deliverable. For proxy-to-final work use a simple viewport pass and a separate matching appearance target. The original board, preview and pilot never enter the final timeline as extra shots.

1. Ask only what changes the next decision. A useful first question is “Would you like the finished video here, or shot instructions for your own tool?” Skip it when answered. For an open topic collect the viewer, outcome and assets, then use the usual concept, brief and picture approvals. Respect any explicit delegation. An existing edit can begin at the cut.
2. Before timing, establish the delivery screen, dimensions, duration, frame rate, sound, language, budget, privacy and allowed source material as needed. For a coded scene work in frames. Ask about generator clip lengths only for actual model shots. Agree on any essential voice, music, lip sync, caption, transparency or color requirements before picking a route.
3. Confirm that the current host can read the assets, write the project, run a renderer and return files. Codex and Claude Code can author scenes and call tools when their host grants that access. A chat name, subscription or mentioned provider is insufficient evidence. Use the user's language to explain what will move and how the movie will be made. If only text is possible, identify the missing capability and provide a resumable project or handoff without claiming delivery.

## Select the source of motion per shot

| What must happen | How to make it | Reject the route if |
| --- | --- | --- |
| A real person performs, a product works, or a screen changes | Inspect and edit a usable take or record an authorized pickup. Keep the actual gesture and screen state. | The footage does not establish the fact. A staged illustration must be identified as one. |
| A designed event unfolds, such as a drawn boat signaling a lighthouse | Build a scene with time-based objects, materials, lighting and a camera. Animate the event in a seekable local composition. | The scene consists of panels on a timer or demands unprovided photographic detail. |
| An orbit reveals an unseen side, contact casts shadows or a character acts in depth | Use a real 3D scene, mesh, rig, camera, motivated light and collisions. Check the hidden surfaces and contact points. | Only a single flat view exists and inventing hidden geometry would change the product or identity. Obtain views, model the object or choose a defensible angle. |
| A realistic performance or location is missing | Use a verified pickup, licensed moving asset or an authorized local or hosted video model. Review the actual take before cutting it in. | The user requires offline work and no capable local route exists. Offer a specific trade-off and wait if it changes the intended result. |
| Titles, motion labels or charts accompany real footage | Animate from events in the footage or data. Keep the action readable beneath the graphic. | The overlay covers the evidence or introduces an unsupported claim. |

For a reference-led piece apply the [reference study](reference-video.md). Choose one primary visual change per beat with the [bank](shot-decisions.md). Make it affect action, framing, light or sound in the scene code or edit. A generator, a rendering engine and an editor serve different parts of the same film.

For an explicit “no slideshow” request, preserve `no_slideshow` in the shot locks. In the bank use `bind procedural-animation` for a traveling reaction, `bind 2d-rigged-animation` for articulated action, `bind 3d-animation` for volume, or `bind cloth-simulation` and `bind fluid-simulation` for a physical response. Fill the returned roles with the actual shot facts. Name the source of the action and what must remain anchored. These patterns guide the filmmaker. The actual engine must still execute the effect.

## Request the minimum working setup

Recommend the [local tools](first-video.md#recommended-tools-for-local-video) in plain language before asking the filmmaker to install anything. On a setup-only request, offer the full guide and stop after the requested checks. For an actual film, explain the choices for the current shot. For example, “For the domino shot, Blender will calculate the collisions and light the scene. Python runs our checks, FFmpeg makes the movie and FFprobe checks its timing. I’ll look for these tools first.” If the host cannot inspect the machine, label the setup unverified and give the relevant installation link or check.

Send `video-library-skills` one stage at a time. Include the project path, approved shot IDs, effect and available inputs, required output, existing engine, size, fps, sound, whether local-only, permissions, budget and acceptance moment. Ask for the exact route, installed versions, missing items, installation scope and a representative proof. Keep installations and child skill selection in the library. Do not copy its catalog.

For an execution request, use its local production guide and `scripts/local_video.py` when available. Run the relevant check. Reuse an existing compatible tool. For gaps, arrange the smallest authorized install through the library or ask the user to approve the named tools, destination, downloads and cost. Then recheck and run a real proof. Never take a URL, a tool recommendation or a request for advice as approval to install. Do not upload private assets, buy credits or replace an engine without authority. If the installed library predates those helpers, use its existing doctor, matching child guide and verified native tools. State any missing operation. Continue independent work.

## Build the proof and the film

1. Preserve sources. Keep editable scene code, a relative asset inventory with permission notes, the board, takes, mix and masters distinct. Use the [shot record](production-record.md). Use `animation` for locally authored motion, `footage` for a selected recording, `capture` for a pickup, `edit` for compositing and the appropriate model method for external shots. Retain the renderer, dependency lock, seed and commands separately from any provider secrets.
2. Identify the hardest visible event. Produce a short moving proof around its trigger, response and settling moment. Inspect before, during and after in sequence at speed. If the user asked only for a proof, stop there. For transfer, obtain preview and pilot acceptance and explicit production scope. Otherwise continue within the approved action only.
3. For code animation evaluate state at absolute frame time. Test seeking a late frame, then an earlier frame twice. Use geometry or articulated parts, weight, contacts, occlusion, changing reflections and shadows as appropriate. For a living subject stage anticipation, weight transfer and follow-through. A static camera is valid. A motivated still hold is valid. A global push across stills, a warp of a generated image, looping particles, captions, dissolves or music alone cannot stand in for the promised action.
4. Ask “If I stabilize the frame and remove titles, what does the viewer see change?” In a camera-led reveal, identify the newly visible geometry or evidence. In abstract motion, identify the evolving shape or relationship. In a documentary, verify the recorded action. Compare the predicted event with the actual pixels. When the evidence fails, rebuild that movement or request the missing material. Render shots and check joins rather than exporting a slideshow.
5. Assemble picture and [sound](sound-and-edit.md). Use real timing for dialogue and sync, review intelligibility, headroom and the last sound decay. Preserve deliberate silence. Review subtitles at final size and check mixed Persian and Latin text. Keep music, fonts, voices and footage cleared for the intended use.
6. For a direct cut of measured takes, use the commands below. For an existing authored timeline, dissolves, retiming or layered sound, render in that engine and check its actual export. Never flatten a sophisticated edit just to use the helper.

## Direct cut interchange

Use paths from the two skill roots. For each selected take record the real file, trim, digest and observation as described under [take review](production-record.md). The first command requires a full cut, numeric fps, dimensions, scoped assembly approval and current accepted review keys for every final take. Use a matching v2 library reader and keep the plan beside the cut. For a mix record the approved WAV digest before exporting. It creates a new file beside the plan. It never runs project code.

```text
python scripts/film.py film/production.json film/cut.json --sound mix
```

From the companion library, point to the same absolute film folder.

```text
python scripts/local_media.py assemble film/cut.json film/movie.mp4 --mix film/mix.wav
```

Choose `--sound original` to retain the synchronized sound in each take or `--sound silent` for an agreed silent export. Omit `--mix` in both cases. Prepare upright, square-pixel SDR shots at the final dimensions and common time base. The interchange uses half-open frame ranges and measured source seconds. Regenerate it after any revision. Keep both skill roots out of the media package. Missing takes stay pending.

## Watch the actual master

- Validate full decoding, frame count, aspect, dimensions, cadence, duration, sound presence and playback compatibility. Check the first and last frames, both sides of each cut, every promised event and any suspicious hold. Watch the film at speed. Listen to the actual mix when sound matters. If an inspection was impossible, say which remains open.
- Inspect the fragile evidence once without notes. Check identity, continuity, exposure, unintended flicker, artifacts, visible text, brand claims and audio sync. Correct the smallest failing segment and recheck adjacent cuts and final audio. Separate predicted audience impact from observed feedback.
- Deliver the playable file, its specifications, what was checked, any remaining limitations and the requested editable sources. Reopen portable work from a second folder and keep relative dependencies complete. The shot page accompanies the film when useful. Publishing, uploading and sharing are separate decisions.
