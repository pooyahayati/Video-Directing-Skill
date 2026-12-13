# From a scene problem to a usable shot

Use this loop for a consequential choice. Keep planning notes behind the scenes. When asked for a single prompt, deliver just the finished prompt.

## 1. Find the event

Translate the request into what a viewer should notice, when that changes and what must stay fixed. Preserve the actual assets, sound decision, framing and delivery controls. If someone asks where to upload a picture and how to light it, answer the file step separately. Search each directing problem with its own destination. Use the user's words first. Compare the first three matches and check that the reason actually addresses the request.

```text
python scripts/bank.py search "How do I keep speech clear over music?" --target audio --limit 3 --json
python scripts/bank.py search "sound before picture" --target edit --limit 3 --json
```

The compact response identifies why a card fits, when to switch, any detected locks and whether each instruction came from this destination or a general fallback. This is phrase retrieval. Read negation and context yourself, especially in translated or compound requests. If the answer changes the goal or conflicts with a lock, discard it. Retry once with a short effect phrase such as “raised fabric texture”, retaining the original locks in your decision. Then browse the relevant book. A known technique requested by name goes straight to `show`. Explain a real conflict instead of silently overriding it. File operations alone need no creative proposal.

## Understand requests that do not name a technique

If the user describes a whole situation, first ask yourself **what changes for the audience?** A line can sound kind while a hand does the opposite. Two accounts can disagree without the film declaring a winner. A listener can react to a source we have yet to see. Reduce the case to that relationship. A familiar noun like “camera” or “song” cannot select the solution alone.

If the top results miss it, ask the bank for a compact **menu** for the original destination. Use the actual request again so its constraints survive. Read IDs by relevant book. Use the story, staging and physical evidence to nominate at most three plausible IDs. Validate those IDs with `--consider` on the original words, then read the cue, reason to switch and check before choosing. This step is the assistant's judgment. The menu only filters eligible choices. Never select a card just to fill a list. A menu is unnecessary for a good direct hit.

```text
python scripts/bank.py search "Her reassuring answer hides a private choice" --target script --menu --limit 3
python scripts/bank.py search "Her reassuring answer hides a private choice" --target script --consider subtext prop-business
```

For a long menu narrow by `--group` when the domain is known. A cue about visual composition cannot solve a request to rewrite dialogue. A moving source and a moving listener can require different sound decisions. Separate an explicit prohibition from an ordinary preference. Preserve prohibitions even when the offline matcher misses them. With no valid route, explain the missing fact or request one relevant clarification.

## 2. Choose one event and direct the eye

For a pivotal open decision compare two executions at equal cost. Pick a primary technique and keep another only if it answers a distinct question. Name the cue that triggers each change, what remains fixed, what the audience must see or hear before the cut and why the rejected option would obscure that fact. Make the smallest effective change.

| Problem | Keep | Change | Evidence and cheaper repair |
|---|---|---|---|
| A dark textile looks flat | Opening photo, weave, framing, color | A low broad key from one side grazes a stitched ridge as a flag clears it | The shadow stays attached to the thread. Lower the key if a color wash replaces relief. |
| A gesture seems accidental | Shared view, floor line, receiver's feet | The giver opens a space and waits before the receiver enters | A middle pose establishes who acted first. Keep it as a board-only panel. |
| A mechanism is confusing | Crop, control and starting state | One input followed by one verifiable result | Keep the result long enough to read. Eliminate a cursor excursion before shortening proof. |
| The next location feels abrupt | Two existing pictures and approved recording | Bring one identifying sound in over the current face before changing image | The listener reacts first. Move the sound entrance before requesting any new shot. |
| A performer feels weightless | Load size and floor contact | Brace, delay the load, then let the shoulders recover | A supporting foot stays planted. Repair the contact pose first. |

Pick the dominant contrast. Keep bright secondary reflections and busy edges away from the destination of the gaze. Use scale, distance, silhouette, negative space, warmth or the direction of a shadow to change an inference. When camera, light and focus could all reveal the same thing, try just one. If they perform different jobs, stage them in time. A locked camera can contain decisive action.

## 3. Replace example objects with verified facts

For frequently reused techniques, inspect and fill a [shot pattern](shot-patterns.json). Commands run from the skill folder. A pattern is an optional shortcut for its listed target. Keep the existing bank card as authority for meaning, eligibility and when to switch.

```text
python scripts/bank.py bind dynamic-lighting
python scripts/bank.py bind dynamic-lighting --set "subject=the book" --set "anchor=its upper corner" --set "trigger=a flag lifts" --set "surface=the linen" --set "direction=the left" --set "witness=a fine shadow beneath the raised seam"
```

Without values, inspect the required roles. With all roles, read the cue, check, failure, repair and conditional alternative. Check grammar and the physical setup. Keep a second card out of the prompt unless selected. Never carry the demonstration's location, objects, identity or timing into another project. If there is no pattern, adapt the destination cue and check manually. Do the same for any general fallback. When Python is unavailable, use the JSON data directly.

For the approved linen photo, a possible final prompt is “Lock the frame and focus on the book corner. A narrow boundary of soft side light travels from left to right across the linen as a flag lifts. The raised stitching casts fine shadows immediately to its right. Stop the light with the threads and their shadows visible together. The book, weave and camera remain still.” Give the actual opening photo, duration, crop, sound and trim separately when the user asks for an operator packet. Do not invent another angle.

## 4. Review the sequence

Use the approved edit clock. For each material beat trace **expectation → change → visible or audible evidence → next expectation**. Compare the departing point of attention to the receiving point. Identify a competing face, edge, caption, motion or sound. Change the competing cue, the order or the cut before adding complexity. A repeated composition may be ideal when comparing states. If two shots carry the same evidence, test deleting one. Protect the time needed to see the consequence and any purposeful suspense.

Choose the mode with the [model guide](video-models.md). Run [project review](audience-review.md) before handing over a complete project and after recuts. It can expose contradictory choices and short reading windows. Inspect the actual pictures with notes hidden. A structural check cannot tell whether the staging persuaded anyone.
