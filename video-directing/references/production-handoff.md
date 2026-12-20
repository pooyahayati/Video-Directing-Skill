# From an approved board to the production handoff

For a multi-shot production, maintain one shot record per intended edit. The record feeds the overview table, input list, timed JSON and operator prompt. For a single prompt, script-only request or existing edit, deliver only the relevant part. Write the operator instructions in the filmmaker's language. An open idea still needs concept selection and brief approval; an already approved story enters at its first missing decision.

## Choose a method in edit order

| What must be visible at the cut? | Practical route and evidence |
| --- | --- |
| The event or exact interface is already recorded | Inspect the actual source, pick the usable interval and give an edit instruction. A missing demonstration can be recorded directly. Identify what the user must do or capture. |
| The agent can design and animate the event | Use [local production](local-production.md) and an `animation` record. Specify the trigger, timed subject response, camera and light. Show how an actual rendered moment differs from the still board. |
| A simple new event has no binding opening composition | Text-to-video. Establish the initial subject, space and light in the text. No image upload is necessary. |
| The supplied composition establishes the action | Start-frame image-to-video. Use the approved image once. Leave the end slot empty. Direct the movement and when the cut happens. |
| The subject recurs at a new angle | Use an appropriate approved opening or a supported subject-reference mode. Match the action phase, screen direction, light side, object state or eyeline. A board panel for angle B need not be the last frame of angle A. |
| The next take must continue the same view | After reviewing the outgoing take, extract its last **kept** clean frame at the edit boundary and use it as the next opening. For a supported extension use the properly trimmed outgoing clip. Until the take exists, show the dependency and keep independent shots actionable. |
| A specific visible landing is essential to a join, loop, transformation or explicitly requested endpoint | Ask whether one opening and directed action can already produce it. If two compatible boundary images and a supported mode are justified, name the exact detail, the receiving shot or use, and the time it must be readable in the kept interval. If the tool lands at the raw end but the edit cuts earlier, adjust timing, direct an earlier hold and inspect it, or use another method. |
| A useful take already contains the performance or motion | Use it directly, composite a precise element in the edit, or choose video editing when the requested change needs generation. Preserve the observed timing and identify the permitted change. |

Use the [model field guide](video-models.md) for the actual model, surface and mode. No quota of starts, ends, camera moves, generated shots, approval turns or reference pictures applies across films. A sound-led cut may be determined by a beat; a screen tutorial may require exact labels; a documentary claim may require the actual recorded event.

## Decide which assets to make

Inventory files once. In each shot name the exact file, its role, the feature or action it supplies and its destination: generator slot, source/capture, storyboard, visual check or post. Reuse an existing file across shots by ID. Put only necessary inputs in real generator slots. Keep an editor's product detail, timing track or comparison still with its review task. A second storyboard panel can explain an action without becoming an upload.

Before requesting a new picture, name the shot that needs it, the visible feature missing from the available material and how the file will be used. Offer a specific photo request or single-instant still prompt on the confirmed canvas. For an unseen side of a real object, ask for a real view, constrain the angle or label a proposed reconstruction. If a risk such as contact, likeness, legibility or sync affects several shots, choose a representative proof take **before preparing dependent assets in bulk**. Give the filmmaker a test card with a clear pass condition and the smallest correction for failure. They run the test in their tool. Preparations that do not depend on that result can continue.

## Direct what survives the cut

Start from the viewer's question. Use the relevant bank cards to specify the principal action or deliberate stillness, camera path or reason for a lock, and the effect of light on a visible surface as time passes. Reuse a stable light when the performance carries the change. On a screen capture, direct cursor, contrast, scale and reading time. On a dialogue reaction, direct eyeline, expression and sync. Keep card IDs and the reason in the record. Put the visible instruction in the exported text.

For generated shots mark action beats on the raw take timeline, including the moment the edit must keep and any extra head/tail. Record the raw generation length, planned raw in/out, final timeline placement and reviewed source in/out separately. An edit time is never evidence that a take has been generated. If a shot changes, revisit its outgoing and incoming joins and any affected timing or sound.

Use the [handoff comparison](creative-review.md#compare-the-handoff) before calling a shot ready. Where the editable board covers the same shots, link its plan in the [record](production-record.md#compare-an-editable-board). Keep conflicting shots pending and say which fact needs a decision. A technical pass still needs a read of the written instructions and pictures.

## Hand the next step to a beginner

A full handoff consists of a picture storyboard for approval and, after approval or explicit delegation, an offline production page. If the filmmaker asks for an animatic, supply the panel order, hold lengths and sound cues for their editing tool. Deliver the sequence and shot table, then an expandable card with settings, upload slots, material for review/post, raw and edit timing, prompt and acceptance. Give edit or capture instructions for non-generated shots. End the chat turn with one action, the relevant file or missing input and what the filmmaker will check next. For agent production continue from this page to the actual render, sound mix and playback review.

Use [the record format](production-record.md) and `python scripts/production.py production.json production.html` from the installed skill, using paths to the actual project files. Use the dated model profile to choose how to phrase prompts. Treat the copied JSON as a single shot. Keep the editable project source and board beside the page. For a transfer, make a [portable archive](production-record.md#move-or-reopen-a-project) and open it once from another folder before handoff. When the filmmaker uses an API, give them a request example with that interface's documented fields and attachment representation. They submit it. A custom schema pasted into a web text box does not establish frame-accurate control.
