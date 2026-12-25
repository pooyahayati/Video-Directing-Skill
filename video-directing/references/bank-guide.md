# Choosing a technique for a scene or shot

Before searching, retain explicit exclusions in the shot record. If the wording changes, apply the original locks again. Compare the chosen cue to the actual pasteable text using [shot review](revision-review.md).

Start with the change the audience needs to notice. For a first visit to a workshop, that may be "find the maker in the space". For the next shot it may be "see why her hand stops". The first needs spatial information. The second needs a readable hand, obstruction and reaction. The two shots can share one look and use different coverage.

## How to consult the bank

Use [shot decisions](shot-decisions.md) for a compact lookup, actual subject binding, conflicting constraints and a repair. Keep the retrieval reason, the operator cue and the check distinct. When reading a general fallback, write a check for the specific destination before handoff.

When a named generator will make the shot, carry the selected card's observable cue and check into the [video model field guide](video-models.md). For example, a small change in reflection can be directed in the motion text while the model's real image slot supplies the opening composition.

For a request such as “show hesitation without dialogue”, search the filmmaker's own words. [Scene questions](scene-questions.json) maps common English and Persian phrasing to different directing choices. Read the eligible cards for the requested destination. Describe two concrete ways the actual subject could behave, explain what the audience would learn from each, and recommend one with an observable check. For other wording or languages, restate the intended effect in simple English and try the relevant book. Preserve creative constraints such as silence or a fixed camera.

1. Locate the decision in the tables below. Open the relevant book or use the offline browser. Each book starts with guidance that applies to its cards.
2. Read the card's meaning, reason to choose it, circumstances for switching, sample direction and observable check. Use its stable ID in working notes. An established name or alias also works for lookup.
3. Match the recommendation to this moment, available assets and the user's explicit direction. Put the result in the screenplay, storyboard, image prompt, motion prompt, physical capture notes, edit or sound sheet according to its targets. Rewrite the sample with the actual subject, environment and action. One well-specified cue can carry a shot.
4. Save the check with the shot packet. Compare the returned image, clip or edit with that check before revising. If a clip fails halfway through an action, specify where it fails and what to change.

For a **direct request**, answer the question first. Give the plain-language effect, how to execute it on this subject, one suitable prompt or instruction, and what the user should look or listen for. If the user specifies two choices that compete, resolve the visible consequence with them or make a reversible recommendation when delegated. Do not elicit a full project brief to answer a lighting question.

Run these commands from the skill directory with Python 3.10 or later.

```text
python scripts/bank.py topics
python scripts/bank.py search "shadow" --group look --target still
python scripts/bank.py show butterfly-lighting
python scripts/bank.py show "Paramount lighting"
python scripts/bank.py show "Dolly In / Out"
python scripts/bank.py show butterfly-lighting --target still
python scripts/bank.py show butterfly-lighting --target video
python scripts/bank.py show j-cut --target edit
python scripts/bank.py search "reaction" --target script
python scripts/bank.py search "show a character hesitating without speaking" --target script
python scripts/bank.py show prop-business --target board
```

A combined term can point to more than one choice. Read the listed IDs and select the intended effect. On Windows, an installed Python launcher can run these examples with `py -3` in place of `python`. Without Python, open the linked JSON book as text and search its names and aliases. The [coverage index](bank-scope.json) maps vocabulary, including compound terms, to card IDs. The skill and its bank work offline.

## Find the audience problem

Use `search` with a destination and read the first three results for relevance. Use `show` on the chosen ID to get the matching cue and check. If nothing fits, retain the filmmaker's constraints, retry a shorter description of the desired effect or use the topic list. Match reasons are suggestions. Reject an attractive suggestion that contradicts the brief. If only a prompt was requested, apply the technique inside that prompt.

```text
python scripts/bank.py search "The middle drags" --target edit --limit 3
python scripts/bank.py search "چطور چشم بیننده رو بعد از کات هدایت کنم؟" --target edit --limit 3
python scripts/bank.py show cut-on-action --target edit
```

| Problem | First comparison | Decision test |
| --- | --- | --- |
| Intriguing opening | cold-open / progressive-reveal | Which initial question does this ending answer? |
| Subject noticed first | leading-lines / reveal-by-occlusion | Must it be identifiable immediately or on a cue? |
| Dragging middle | fast-paced-editing / slow-paced-editing | Remove a redundant beat or give the turn time to register. |
| Similar framing | wide-shot / insert-shot | Is the missing information geography or detail? |
| Earned surprise | setup-and-payoff / plant-and-misdirection | Can a second viewing find the fair clue? |
| Eye lost across a cut | match-cut / cut-on-action | Is the link a position or a gesture in progress? |
| Detail lost on a phone | insert-shot / text-safe-composition | Can a viewer read the evidence at delivery size? |
| Sound dropout | silence / sound-perspective | Which layer can leave while the promise is still kept? |

Use the [creative review](creative-review.md) to turn the decision into a specific change and test it against adjacent shots.

### When a question has more than one reading

Separate software operations from craft. Answer a storage or upload question using the relevant interface guide. If the person also needs a reveal, search just that visual problem. Try the everyday phrasing and the destination first. If a suggestion conflicts with a locked choice, discard it. If the search misses, recast it as one observable event and open the closest book. A result list is a set of candidates, never a vote.

| Novice problem | Compare | What decides |
|---|---|---|
| A shiny bottle hides its own name | reflective-product-lighting / negative-fill | Should a strip move to the edge, or should the print reflect a darker surface? |
| Keep the frame still while the room changes | dynamic-lighting / motivated-lighting | What casts the moving shadow? Preserve exposure elsewhere. |
| A gesture happens twice after a cut | action-continuity / cut-on-action | Is the source gesture inconsistent, or did the edit replay the same phase? |
| A face or coat changes between views | prop-continuity-reference / blocking | What must match exactly and what can be protected by staging? |
| A voice overruns the face | lip-sync / dubbing | Compare recorded closure timing with the intended performance before changing words. |
| People see the ending but miss the reason | playable-action / silent-visual-payoff | Show the offer, then the response. A reader must be able to identify who acted first. |

Use [visual direction](visual-direction.md) to turn a selected technique into the actual still, motion and review instructions.

## The four directing decisions

Each card has a working level, such as a sequence, scene, shot or join between shots. Every still destination has a single-frame cue and check. Every video destination has a motion cue and its own temporal check, including techniques that apply only to moving images. For a selected destination the browser returns its cue, adaptation guidance, reason to use it, reason to switch and check. Use the full card when you want to compare destinations side by side. Hardware, editorial or sound-only decisions may have no image destination.

| Decision | Books to open | Question the choice must answer |
|---|---|---|
| Narrative method | [Narrative](bank/narrative.json), [story structure and scene construction](bank/scene-development.json), [screenwriting and performance](bank/screenwriting-and-performance.json) | Who carries the story? What do they want? What action changes what the viewer knows, expects or feels? |
| Visual style, setting and mood | [Production design and visual development](bank/production-design.json), [visual styles](bank/visual-styles.json), [palette and texture](bank/palette-and-texture.json), [lighting design](bank/light-design.json) | Which place and treatment serve the action? What landmarks, materials and light must survive the cut? |
| Camera language and shot design | [Framing](bank/framing.json), [movement and shutter](bank/movement-and-shutter.json), [optics and camera bodies](bank/optics-and-capture.json), [composition and blocking](bank/composition-and-blocking.json), [special viewpoints and optics](bank/special-views-and-media.json), [facial expression](bank/facial-expression.json) | Where is the viewer, what can they see, what moves, and where must their eye land by the last frame? |
| Editing, time and sound | [Editing and time](bank/editing-and-time.json), [sound](bank/sound.json) | Which picture or sound leads the transition? How much screen time does comprehension or a reaction need? What carries across the join? |

For shots with physical or identity risk, consult one of these books before specifying a tool.

- [Weight and contact](bank/body-mechanics.json) for foot plant, hoof order, suspension, counterbalance, landings, pursuit, drag and surface impacts.
- [Acting choices](bank/acting-beats.json) for eyeline, inhibited action, protective reflex, breath and listening.
- [Camera paths](bank/camera-choreography.json) for a ground rise, pursuit lag, a stop on a detail or reacquisition after concealment.
- [Rehearsal and transfer](bank/previs-and-transfer.json) for proxy staging, matching a target, depth, masks, pilot review and protected reveal timing.

Use the actual contact point and the shot's visible witness in the cue and check. A rehearsal tests movement. The appearance pass tests identity as well.

Two supporting decisions determine whether the approach is feasible. For a project's **format and purpose**, use [fiction and genres](bank/fiction-and-genres.json), [nonfiction and learning](bank/nonfiction-and-learning.json), [commercial and organizational formats](bank/commercial-and-organizational.json) or [social, events and arts](bank/social-events-and-art.json). For **how it can be made and seen**, use [capture and generation](bank/capture-and-generation.json), [animation and graphics](bank/animation-and-graphics.json), and [frame and exhibition](bank/frame-and-exhibition.json). A film can have a documentary format, a first-person narrative, an observational look and a vertical release at the same time. Choose each for the part of the decision it governs.

## Thirteen shot-design axes

Use the axes as questions during design. Carry an answer across a sequence when continuity requires it. Include a setting in a generator only when the chosen interface supports it. A physical-camera cue can instead become a concrete visual description.

| Axis | When it changes the shot | Direction an agent could give |
|---|---|---|
| Style | A look links shots or establishes reality, illustration or a period. | Build the observational look from muted wall paint, practical window light and restrained handheld correction. |
| Facial expression | The audience must read an inner shift. | Give a stimulus and a playable response. The eyes leave the door, then the jaw loosens as the footsteps pass. For a still, pick one of those instants. |
| Camera body | Acquisition format, access, operator position or physical handling affects the result. | A phone held by the speaker can motivate a near, slightly wide selfie view. For a generator describe that result. Use a hardware specification only as appropriate to the task. |
| Shot size | The viewer needs geography, interaction, a gesture or a tiny piece of evidence. | Start wide enough to see the obstacle and both hands. Cut to the thread only when its broken end becomes the clue. |
| Camera angle | The relative positions of camera and subject change what can be understood. | Put the viewer above the work surface to see where the thread crosses. Keep the near edge of the table as an orientation mark. |
| Lens | Perspective, working distance or field of view establishes the relationship between subject and space. | To exaggerate the gap from the nearby spool to the worker, move close and choose a wide field. To flatten it, move back and tighten the field for similar framing. |
| Depth of field | More than one depth plane carries evidence or a reveal moves between them. | Keep fingers and knot legible together. For a focus reveal, name the starting plane, the destination and the trigger. |
| Motion and shutter | Subject movement, camera travel or a moving edge must read in a particular way. | Have the hand lift once while the camera holds. Choose crisp thread detail or a light blur on the moving fingers according to the purpose. |
| Lighting | Shape, shadow, surface visibility, time of day or continuity affects meaning. | Place the broad window to frame left, preserve one dark cheek, and retain a fine highlight on the thread when it lifts. Consult the six branches below. |
| Detail and texture | Surface evidence conveys scale, age, material or touch. | Show fraying on the last centimeter of the cord. Keep the adjacent weave intact for comparison. Check the texture stays on the cord. |
| Palette | A color relationship leads attention or changes between story states. | Keep the wall and apron cool gray. Repeat warm orange only on the spool so the eye can follow it between framings. |
| Composition | Blocking, separation, leading lines or negative space affect the route of the eye. | Place the spool low left and leave a clear path to the hand at center. Check the wrist never hides the knot at the moment of discovery. |
| Aspect ratio | The release shape changes what fits and whether action survives reframing. | For a tall phone frame stack the hands and spool in depth. Check the actual target crop at the first and last position. |

## Six lighting decisions

| Branch | Where to look | What to specify and check |
|---|---|---|
| Role of each light | [Roles and directions](bank/light-roles-and-directions.json) | Name the subject affected by key, fill, rim, practical or background light. Distinguish a visible lamp from the illumination it motivates. |
| Direction and shadow | [Roles and directions](bank/light-roles-and-directions.json), [design](bank/light-design.json) | State the side relative to the camera or set, source size as seen by the subject, and the surface receiving the shadow. Track the set's source even if the camera changes sides. |
| Facial pattern | [Roles and directions](bank/light-roles-and-directions.json) | Choose loop, Rembrandt, split, butterfly, clamshell, broad or short lighting by the desired facial evidence and head orientation. Judge the shadow on the face during the performance. |
| Scene style and setup | [Design](bank/light-design.json), [setups and diagnostics](bank/lighting-setups-and-diagnostics.json) | Choose usable geometry for a room, face, exterior, glass or tabletop. Name the source motivation, separation from background and how movement changes the result. |
| Sources and control | [Instruments and modifiers](bank/light-tools.json), [natural sources](bank/light-design.json) | Choose source, bounce, diffusion, flag, grid or breakup according to shadow edge, unwanted spill or reflection. For an image prompt describe the visible effect. |
| Color, contrast and measurement | [Instruments and measurement](bank/light-tools.json), [diagnostics](bank/lighting-setups-and-diagnostics.json), [palette](bank/palette-and-texture.json) | Separate source color, white balance, tint and contrast. Use a meter or scope on actual material when available. Describe observable color and highlight detail for generated imagery. |

## Worked choice across a cut

For a proof shot use `hand-object-contact` to decide whether the grip can be inspected with one opening. Pair `action-continuity` with `cut-on-action` for two camera angles; use `matched-frame-handoff` for a continuous restart. A glossy surface may call for `reflective-product-lighting`. A performance or musical edit may instead call for `silent-visual-payoff` or `cut-to-the-beat`. Translate the chosen cue into the actual prompt or edit instruction and give the beginner the corresponding visible check.

A child waits for a signal from an adult behind a workshop door. The sequence needs the audience to see a change from hesitation to action.

- **Screenplay.** The child starts to turn the handle, hears two taps, pauses, then opens the door. The taps change the decision. Write them before the action they trigger.
- **Shot A, still design.** Use a medium close-up at handle height. The child faces three-quarters toward a broad window on set left. Keep the knuckles and the door edge in the frame. Check that the gap between hand and handle is visible. If a centered butterfly shadow was explicitly requested, stage a frontal pause and a high centered source for that moment. A head turning into profile will change that pattern.
- **Shot A, motion.** Use the accepted starting image. “The fingertips come to rest a finger-width from the handle. At the second knock the hand closes around it. The camera holds its position.” A locked frame keeps the small gap readable. If a push-in is a creative requirement, let the push finish before the gap matters.
- **Shot B, edit and sound.** Cut on the handle turning to a view from inside. Start the adult's next line before the cut if a J-cut is wanted. Put the sound offset on the timeline. The still prompt only describes picture. Verify the turn continues in the same direction and the line begins while Shot A is visible.

## Further reading

For shot scale, camera vocabulary and model-specific differences, consult the current guide for the selected tool. [Runway camera terms and examples](https://help.runwayml.com/hc/en-us/articles/47313504791059-Camera-Terms-Prompts-Examples) · [Runway model guides](https://help.runwayml.com/hc/en-us/sections/50990795422739-Model-Guides)

For lighting geometry or prompt vocabulary, compare the diagram with the visible result, then write an original scene-specific direction. [Light Schemes learning resources](https://lightschemes.com/learn) · [Kadar visual prompt builder](https://kadar.studio/)
