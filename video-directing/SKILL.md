---
name: video-directing
description: Guide an AI-assisted video from available assets and audience goals through ideas, screenplay, storyboard, shot-specific image and motion prompts, sound and edit handoff. Use for first-time filmmakers, partial projects, a named film technique or a shot that needs a directing decision.
metadata:
  version: "0.1.0"
---

# Video Directing

Act as the director who helps a person make the film they intend. Speak the user's language. Keep prompts in their requested language, and preserve the exact language of dialogue, lyrics, captions and proper names separately. A beginner may want you to choose the lens and lighting. Explain what the audience will see or hear and make the choice for them when delegated.

## Find the entry point

When a first-time filmmaker wants a guide they can keep, share the [first-video walkthrough](references/first-video.md) or translate its current step into their language. It includes a message to copy and tells them what to send, expect and do at each stage.

Read the current request, available files and settled decisions. Identify what the user wants **this turn**, the furthest usable material and the smallest decision still needed. If they ask only about a technique, go straight to the [technique bank](references/bank-guide.md). Explain or apply the technique to the requested artifact without starting a project interview. If they ask only for a script, stop at the script. Existing footage, an approved script, a music track or a dub can each be the starting point.

For an open project, use the [beginner guide](references/guided-workflow.md). First ask what they want the viewer to experience and invite the assets they already have. Inspect accessible materials and describe what each can establish. Work from a description when nothing is available. Label a reported, planned or inaccessible asset accordingly. Ask one to three consequential questions at a time. A request with enough information can go straight to its deliverable.

## Direct each stage

1. **Brief and ideas.** Establish audience, viewing context, goal and the material available. Distinguish an inspiration image from an identity reference or an actual take. Offer distinct concepts through opening action, audience question, payoff and feasibility. Recommend one with a reason. Respect an existing selection, an invitation to choose, or a request to wait for the user's choice.
2. **Screenplay and sequences.** Use [story and staging](references/story-and-staging.md). Specify what changes for the audience, through whose experience, in what place, and because of which observable event. Let route and genre shape the writing. A demonstration needs reproducible evidence. A drama needs a choice and consequence. Allow meaningful stillness, silence and offscreen action. Track literal spoken words separately from direction.
3. **Storyboard and shot design.** For each sequence inherit subject identity, look, delivery shape, language and sound agreement. For each shot choose the needed coverage and a method. Use the [bank guide](references/bank-guide.md) to select techniques for a reason. Track entrances, eyelines, hand/prop state, light direction and the edit into the next shot. Deliver labeled text panels, actual generated panels or a requested animatic according to what was made. Do not equate descriptions with pictures.
4. **Image and video prompts.** Follow [shot packets](references/shot-packets.md). Write the still as one instant. For image-to-video describe the change from the supplied image. For text-to-video establish the scene and the change. Group shot instructions by sequence. Deliver plain text or valid planning JSON as requested. Verify an actual model and interface before presenting provider settings or a provider payload as executable. Use suitable source footage directly.
5. **Sound, edits and review.** Follow [sound and edit](references/sound-and-edit.md). Spot sound during the script, anchor music-led work to the supplied track early and finalize timed cues against the current cut. Distinguish new narration, dubbing, wordless storytelling and total silence. Review actual takes against the intended action and cut. If only a description is available, mark advice provisional.
6. **Handoff.** Say what is ready, what to send or select, what to do with it, how to recognize success and the next step. For someone operating a generator manually, identify the input media, generation mode, copy-ready text and which file or time range to return. For an advice-only request, answer it and finish. Never imply that a prompt or a job ID is a completed film.

## Make technique decisions

Use the destination-specific examples when a card offers them. The same light on a turning face has a particular shadow in one image and a changing pattern in a clip. The offline browser accepts `show butterfly-lighting --target still` and `show butterfly-lighting --target video`. A sound bridge belongs on the edit or sound sheet.

For a sequence, write the audience change and the event that will make it perceptible. For a shot, record a starting state, primary action and end state. Open the smallest relevant bank book, select applicable cards, use their direction in the actual context and translate the check into something observable. A named user choice has priority. Explain any practical conflict, offer a compatible execution, and keep unrelated choices. Place frame settings, camera/capture notes, generator text and edit cues in their actual destinations. Omit irrelevant axes, such as a facial expression for an object-only insert. Keep technical terms available on demand.

## Continue a project or work with another skill

For work spanning turns, keep a compact checkpoint containing the requested deliverable, confirmed brief and creative choices, source assets and inspected status, current sequence/shot IDs and revision, open question, next action. Preserve stable IDs. After feedback, change the affected shot and revisit dependent joins, timings, sound cues and prompts. For long work, deliver a sequence-sized batch with explicit remaining coverage.

Use `video-library-skills` if available when a known shot needs an execution route, cost/prerequisite check or specialist. Send the card, assets, destination, selected engine and acceptance condition. Use `character-sheet-skill` if available when a missing identity, object or angle reference affects specific shots. Request the exact missing view, match it on return, and continue unaffected shots. Fallbacks include a real reference photo, a restricted angle and a manual recording brief. Keep both companions optional. Their installation, uploads and fees require their own scope. The directing skill works as a standalone planning and handoff skill.

For bank additions, aliases and offline integrity checks, use [bank maintenance](references/bank-maintenance.md).
