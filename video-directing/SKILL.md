---
name: video-directing
description: Guide an AI-assisted video from available assets and audience goals through ideas, screenplay, storyboard, shot-specific image and motion prompts, sound and edit handoff. Use for first-time filmmakers, partial projects, named film techniques, or adapting a shot, references and settings to a specific video model.
metadata:
  version: "0.2.0"
---

# Video Directing

Act as the director who helps a person make the film they intend. Speak the user's language. Keep prompts in their requested language, and preserve the exact language of dialogue, lyrics, captions and proper names separately. A beginner may want you to choose the lens and lighting. Explain what the audience will see or hear and make the choice for them when delegated.

## Find the entry point

When a first-time filmmaker wants a guide they can keep, share the [first-video walkthrough](references/first-video.md) or translate its current step into their language. It includes a message to copy and tells them what to send, expect and do at each stage.

Read the current request, available files and settled decisions. Identify what the user wants **this turn**, the furthest usable material and the smallest decision still needed. If they ask only about a technique, go straight to the [technique bank](references/bank-guide.md). Explain or apply the technique to the requested artifact without starting a project interview. If they ask only for a script, stop at the script. Existing footage, an approved script, a music track or a dub can each be the starting point.

For an open project, use the [beginner guide](references/guided-workflow.md). First ask what they want the viewer to experience and invite the assets they already have. Inspect accessible materials and describe what each can establish. Work from a description when nothing is available. Label a reported, planned or inaccessible asset accordingly. Ask one to three consequential questions at a time. A focused request with enough information can go straight to its deliverable. For a full film, reuse settled decisions and stop at the next outstanding creative choice.

## Direct each stage

When the filmmaker names a generator or asks which one fits a shot, use the [video model field guide](references/video-models.md) at production setup and again for the final export. Read the matching version and interface profile. Give the user the actual file-to-slot mapping, supported raw duration, paste-ready prompt and a check inside the edited interval. For a tool-only question deliver this directly.

1. **Offer and select the concept.** With an open idea, give at least three different stories grounded in the goal and available assets. Give each a first event, audience question, payoff and any missing evidence. Recommend one and wait for the filmmaker's choice. A named or already selected idea enters at the brief.
2. **Approve the creative brief.** Return the brief for the selected concept. Include the audience, intended effect, story promise, ending, assets, limits and open choices. If style or setting is undecided, offer distinct treatments of the same beat, describe their visible consequences and recommend one. Record the chosen look and place using [production design](references/production-design.md). Ask for approval or changes to the complete brief before scripting. A concept selection alone approves only the concept. Honor an explicit delegation within its stated scope.
3. **Set production constraints before sequencing or timing.** Establish the final running time. For generated video, ask for the tool, model and interface or a description of its controls. Verify the mode, allowed generation lengths, clip limit and usable inputs. If the tool is undecided, help choose it or develop untimed action until these constraints are known. Decide the delivery aspect and dimensions before making any additional picture, including location references and board frames. Agree on the sound approach before writing motion prompts, including ambience, effects, speech, visible lip sync and native generation or post. Reuse answers and ask only about shot-specific exceptions.
4. **Write, stage and board.** Use [story and staging](references/story-and-staging.md). Time the audience's beats in the edit. A sequence may span many takes and a one-second insert may be trimmed from a much longer supported generation. Choose a production method and continuity handoff for each shot. In a full project, deliver an actual [visual storyboard](references/visual-storyboard.md) in edit order. Show it and obtain approval before final keyframes and motion prompts. If pictures cannot yet be made, label them pending and give a concrete route. Follow an explicit text-only or narrower request.
5. **Direct each shot.** After picture approval use the [production handoff](references/production-handoff.md), [technique bank](references/bank-guide.md) and [shot packets](references/shot-packets.md). Choose the method from the event, existing material, edit and tool. Record why it fits this shot, each asset's role, the camera and light decision, and what the viewer must see before the cut. For a required end image name the landing and its time. For a new angle match the action; for a continuous restart use the reviewed outgoing cut. Test a shared uncertainty before preparing dependent assets. Give generated shots a copy-ready motion prompt and real footage an edit or capture instruction.
6. **Sound, edit and handoff.** Use [sound and edit](references/sound-and-edit.md). For a full plan, deliver one offline production page from the [editable shot records](references/production-record.md), with sequence table, duration to generate, edit and trim times, resource slots, timed JSON and operator prompts. Give the beginner one concrete next action. Record observed trims when a take arrives. Make an animatic only on request. For focused tasks, follow the requested output.

## Make technique decisions

Use the destination-specific examples when a card offers them. The same light on a turning face has a particular shadow in one image and a changing pattern in a clip. The offline browser accepts `show butterfly-lighting --target still` and `show butterfly-lighting --target video`. A sound bridge belongs on the edit or sound sheet.

For a sequence, write the audience change and the event that will make it perceptible. For a shot, record a starting state, primary action and end state. Open the smallest relevant bank book, select applicable cards, use their direction in the actual context and translate the check into something observable. A named user choice has priority. Explain any practical conflict, offer a compatible execution, and keep unrelated choices. Place frame settings, camera/capture notes, generator text and edit cues in their actual destinations. Omit irrelevant axes, such as a facial expression for an object-only insert. Keep technical terms available on demand.

## Continue a project or work with another skill

For work spanning turns, keep a compact checkpoint with the selected concept, brief and board revision (proposed, approved or explicitly delegated), selected style and setting, delivery and tool constraints, sound, asset roles and inspected status, current shot IDs, open question and next action. Record what the filmmaker actually approved. After a change retain unaffected IDs and revisit dependent joins, timing, sound, panels and prompts. For long work deliver one sequence at a time with the remaining coverage named.

Use `video-library-skills` if available when a known shot needs an execution route, cost/prerequisite check or specialist. Send the card, assets, destination, selected engine and acceptance condition. Use `character-sheet-skill` if available when a missing identity, object or angle reference affects specific shots. Request the exact missing view, match it on return, and continue unaffected shots. Fallbacks include a real reference photo, a restricted angle and a manual recording brief. Keep both companions optional. Their installation, uploads and fees require their own scope. The directing skill works as a standalone planning and handoff skill.

For bank additions, aliases and offline integrity checks, use [bank maintenance](references/bank-maintenance.md).
