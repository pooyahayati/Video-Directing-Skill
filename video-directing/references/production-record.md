# Editable production record

For execution or a revision, use [the current approval and media checks](revision-review.md). For key shots add a [story beat, locks and timed technique choices](audience-review.md). For a named model use the [verified mode binding](video-models.md#select-the-guide-offline). Both are optional for older projects. Run `python scripts/review.py film/production.json` before handoff to inspect the cut without rendering a page.

Create one UTF-8 JSON file in the film's folder. Keep reusable media under that folder. From the skill directory run `python scripts/production.py path/to/production.json path/to/production.html`. The output opens offline. A beginner opens a shot to find the required inputs with their exact slots, tool settings and duration, the text to paste, the time to keep and the visible result to check. A missing input is named first. Capture and edit shots show work files and operator instructions. Other references and the expandable directing record stay separate. All views use the same shot record. The HTML embeds the instructions and links to the local assets; keep the media when moving the package. Existing storyboards continue to use [the board assembler](visual-storyboard.md).

## Small working example

```json
{
  "kind": "shot_handoff",
  "version": 1,
  "title": "After the rain",
  "language": "en",
  "delivery": {"aspect_ratio": "16:9", "size": "1280 × 720", "duration_s": 3},
  "assets": {},
  "tools": {
    "pika-text": {
      "label": "Pika 2.5 web / Text to Video", "lengths_s": [5], "slots": {},
      "settings": "Landscape, 720p. Mute generated audio in the edit.",
      "source": "https://pika.art/apps/pika-2-5"
    }
  },
  "shots": [{
    "shot_id": "S01", "sequence_id": "SQ1", "sequence_title": "The rain stops", "title": "Last ripple",
    "method": "text-to-video", "method_reason": "An invented puddle needs no matched opening or character identity.",
    "edit_range_s": [0,3], "generation_duration_s": 5, "planned_source_range_s": [0.5,3.5],
    "source_range_s": null, "tool": "pika-text", "inputs": [],
    "direction": {
      "camera": "Hold a low close view of a shallow puddle against a dark curb.",
      "light": "Let the pale sky reflect between the ripples; the curb stays in shade.",
      "beats": [
        {"raw_s": [0,0.5], "action": "Begin on still water."},
        {"raw_s": [0.5,3.5], "action": "One drop lands. The ring travels outward until it meets the curb."},
        {"raw_s": [3.5,5], "action": "Let the last ripples fade."}
      ]
    },
    "join": {"kind": "cut", "note": "End on the first ring reaching the curb."},
    "technique_ids": ["locked-off-shot"], "technique_reason": "A fixed curb gives the viewer a scale for the expanding ripple.", "audio": "One water tap in post.",
    "acceptance": "The ring meets the curb before the planned cut.",
    "next": "Paste the paragraph, choose five seconds and check where the ring reaches the curb."
  }]
}
```

## Fill the record

- Give every shot a stable ID, sequence ID and title, its own title, reason, edit interval, audio decision, bank IDs, acceptance and a beginner's next action. Use `language` for the operator and optionally `prompt_language` for generator text (default English). Interface labels ship in English and Persian. Set `labels` to translated strings for another language. A `brief` and `proof` can explain the film and name the first test or dependency. Set `directionality` to `rtl` or `ltr` when needed. Use `storyboard_file` to link an existing approved picture board.
- `assets` is a dictionary keyed by a reusable asset ID. A ready asset has `file` (relative local path). A pending asset has `request` explaining exactly what to send or capture and why existing material falls short. Add `still_prompt` when a new generated image is needed. A frame extracted at an edit also carries `from_shot`; use a request until the real outgoing take and trim have been reviewed. When ready, replace the request with its actual file. A possible future file is never a completed upload.
- Each shot's `inputs` is a list of objects with `asset`, `role` and `purpose`. Operator roles are `source` (recording or capture material), `board`, `check`, and `post`. Generator roles are `first_frame`, `last_frame`, `image_reference`, `video_reference`, `audio_reference`, and `video_input`. Include only resources that contribute to this shot. If text alone suffices, use an empty list.
- Each tool entry describes **one model, interface and mode**. Give a label, settings, documentation or user-confirmed evidence (`source`), its accepted slot names, and either discrete `lengths_s` or inclusive `range_s`. Example slots: `{"first_frame":"Start","last_frame":"End"}`. Use separate profiles for incompatible modes. List only the controls confirmed for this project. Replace settings if the user switches tool, then update dependent records.
- Generated methods are `text-to-video`, `image-to-video`, `first-last`, `reference-to-video`, `video-edit` and `extend`. Record a tool ID, raw duration, planned raw interval, and `direction` with camera, light and contiguous timed beats over the raw take. The complete motion text is built from those fields. Include the opening scene for text-to-video; describe change for image-to-video. Use the actual interface reference tags inside the relevant direction. Add `direction.native_audio` for requested native sound. A tool with `timed_text: true` exports explicit time ranges into its prompt; use chronological prose otherwise and describe an important clock cue in the action when needed. Each beat and its timing remain available in the JSON.
- `first-last` also needs `endpoint` with `reason` and `at_s` (when the landing must be readable inside the kept raw range). If the landing is earlier than the raw end, direct the hold through the remaining time. Record the actual result after review.
- Other methods are `footage`, `capture`, `edit` and `animation`. Give the person a copyable `instruction` for the editor or camera operator. Use an input with role `source` for existing footage. An editor may work from a title card, an audio file or an empty canvas. Omit generation fields on these shots. For a selected take set `take` to a ready asset ID and `source_range_s` to its observed in/out, measured from that file. Keep that range null or absent until observed. A planned raw interval is optional for non-generated work. For a retime explain the mapping in `retime_note`. For overlapping timelines note the transition in the join.
- For a locally animated shot include an editable `performance` object. Use seconds on the finished timeline for `cue_s`. Give the trigger and its distinct observable response. Keep the instruction executable in the chosen scene. Supply the actual source files as project assets. An asset link does not automatically package transitive dependencies. Include external assets explicitly and verify them after extraction.

```json
{
  "method": "animation",
  "instruction": "Raise the hull on the crest, then tilt the mast as the stern settles.",
  "performance": {
    "engine": "Local canvas composition",
    "subject": "Hull and mast",
    "trigger": "The crest passes under the bow",
    "response": "The stern rises a moment later and the mast tips forward",
    "camera": "Track at the waterline with space ahead",
    "light": "Let a warm glint travel across the sail",
    "cue_s": 1.5
  }
}
```

This fragment belongs inside a complete shot covering 1.5 s. A planned performance does not establish a rendered take. Inspect, bind and [assemble the movie](local-production.md#direct-cut-interchange) separately.
- `join` records the incoming transition or the first shot's editorial context: `kind` is `cut`, `match-action`, `same-view`, or `independent`, and `note` explains what the viewer sees. For a linked join include the earlier shot ID as `from`. For a generated same-view continuation assign the derived asset to the start slot (or the trimmed source video to extension). A different camera angle uses its own opening or reference and a named phase/eyeline match. Keep a loop's final target and its intended use in the endpoint reason.
- Use bank IDs that exist in the installed catalog. Use `technique_reason` to tell the beginner why the selected camera, light or editorial choice draws attention to this shot's event. Translate it into visible behavior in the prompt or operator instruction.
- Additional supported modes are `last-frame` for an end-only input and `keyframes` for a supported ordered sequence. Assign each ordered image to the `keyframe` slot. Add `at_s` on an input only when the interface accepts that time. A required last-frame slot still needs its endpoint reason. Record the selected mode's actual image count, order and transition limits in its settings.
- All source and edit intervals use an inclusive start and exclusive end. In a three-second edit at 24 fps the last visible frame starts at 2.958 seconds. Place a required landing strictly before the out point and allow time to see it. For a ready same-view opening extracted from an earlier shot, record `source_time_s` from the reviewed take, or `timeline_time_s` when exporting the edited composite. Supply the take's `fps` or the delivery's `fps` respectively when known. A pending extraction remains a written request until it exists.
- Run the page builder again after changing the record. A failed validation preserves the last good page. For older project files keep the approved originals, carry over their known decisions and references, and fill missing reasons or proposed times before using this format. Avoid inventing observed source ranges during migration.

## Compare an editable board

For a new full handoff made from the same editable board, put `"storyboard_plan": "board.json"` beside `"storyboard_file": "board.html"` at the top level. Keep both local to this project. Rebuild the board from that revision before the page. A different filename is fine. Use matching shot coverage for a partial revision. The HTML link alone opens the board. The JSON link enables the comparisons.

The builder compares aspect, ordered shot IDs and edit intervals, imports any board attention notes into the operator's expandable notes, and flags a small set of explicit placeholders in camera, light, action or acceptance. Each available tool input must be a matching panel upload, a reviewed cut derived from an earlier shot or a separately approved input with a nonempty `approved_reference` reason on its shot input. A story or comparison picture cannot silently become an input. First change its purpose on the approved board and rebuild. Each board panel marked `upload` must reach its named slot as the same file or a byte-identical copy. Keep a sketch for a pending or reworked source in `story` or `compare` until the actual input is approved. A failure leaves the prior page intact. For legacy plans, a scanned board or a different scope, keep the old files and compare the selected shots manually.

For a **specific locked event** where omission or reversal would waste a take, a board shot can declare optional `action_cues`. Use exact words from the chosen prompt language or local operator instruction. For example, a turn toward the door might use:

```json
{"action_cues": [["eyes shift", "eyes turn"], ["chin turns", "head turns"], ["to the right", "screen right", "rightward"]]}
```

All groups must match together in one action that overlaps the planned retained interval. Any phrase in a group works. Matching uses complete normalized words, ignoring case and punctuation. Left light, a camera move, a later hold or a discarded handle cannot supply a missing subject cue. For real footage and edit tasks the instruction is checked as one unit. Keep multiple consecutive events in separate beats and anchor just the crucial one. If a valid paraphrase fails, confirm the meaning against the board, then add an alternative. Avoid copying a changed prompt into the board as a shortcut.

This is a wording check. Negation, a contradictory clause, a partly trimmed event, different viewpoints, missing micro-actions and actual takes need the [independent read](creative-review.md#compare-the-handoff). Inspect the visible board, copied text, input roles and actual selected frames. When both files are linked the builder re-renders the board and compares it with the linked HTML, including the actual embedded pixels and all visible notes. This catches stale pages without claiming that the content was approved. With a page link alone it requests manual comparison.

## Keep the cut and evidence together

Before any execution follow [the workflow fields and verdicts](production-gates.md). A legacy review proves an observation only. Old production pages and drafts remain readable. Record current decisions and classify real final takes before generating a new cut. Never backfill approval from a previously exported movie.

- Default `timeline_scope` is `full`. Cover the delivery from zero to the end. For a selected range of an existing film use `partial` and retain its original edit times. In either case, explain deliberate internal gaps or overlaps in the incoming `join.note` and declare the exact positive `gap_s` or `overlap_s` there as a sibling of `note`. Include black at the end as an edit shot.
- Use numeric `source_range_s` as the single source for the reviewed trim. In local instructions write “Use {trim} from the pickup.” The builder inserts the actual interval in the project language (English or Persian). If omitted, it appends the interval. Keep source numbers out of the prose. An edit made from a still uses a source or post input. Reserve `take` for actual timed media. Check the real type and duration yourself.
- Set `audio_mode` on new shots to `silent`, `post`, `native` or `mixed`. Include `direction.native_audio` only for native or mixed generation and only if supported. Put post-production cues in `audio`. Never insert a spoken line into a silent prompt. Give `slot_limits` on a tool as a map of exact role to maximum positive count when known, for example `{"image_reference":1}`. An absent limit is unknown.
- For a required endpoint specify `endpoint.min_frames` with `delivery.fps` when the hold length matters. At 24 fps an arrival at 2.75 seconds leaves six frame starts before a cut at 3. For retimed landings with known fps record the explicit mapped `endpoint.timeline_at_s` in the finished timeline. Frame counts estimate planned display only.
- For a high-cost directional action the board shot can add `"locked_event":{"subject":"lead","action":"turn","screen_side":"right","target":"door"}` alongside `action_cues`. Use a single beat wholly inside the kept interval and split lead-in or follow-through into separate beats. The side is optional for nondirectional actions. This check flags common opposing directions in English and Persian. Confirm any paraphrase and read the complete action independently. A change to a cue list does not change the intended action.
- After actually looking at a selected take, record `take_review` on the shot. Preserve the observed `take` ID, `source_range_s` snapshot, file `sha256`, `evidence_s` interval in that source and a concise `observation` naming the visible result. Obtain the digest with a local SHA-256 file utility and save its lowercase hexadecimal value. Never invent evidence, reuse a sample digest or refresh the snapshot merely to clear a warning. A missing review, changed trim, substituted file or excluded event calls for inspection. Recheck the new cut, nearby joins and sound before relying on them. Review a new first/last frame and any dependent input again. Automatic checks do not decode the video or certify the performance.

## Move or reopen a project

For a newcomer, deliver the project together and tell them to extract it before opening `production.html`. Build a fresh archive alongside the usual page with:

```sh
python scripts/production.py film/production.json film/production.html --bundle film/portable.zip
```

The archive contains `production.json`, `production.html`, the linked board, its editable plan and panels when supplied, and assets used by the shots. Use ordinary local paths with forward slashes beneath the project root. Include dependencies explicitly. Separate HTML files with external resources still need their own supporting assets. Review permission to share any media or notes before sending a bundle. Existing archives are preserved.

Rebuild from the **project** file of kind `shot_handoff` version 1. The copied **single shot** is a `directing_plan` with `scope: shot`. The **operator text** goes to the chosen prompt field or editor. Do not paste the whole project into a generator. For a legacy multi-shot directing plan, retain the original, move its asset paths under the project root, copy the approved brief, timing, input roles and actual observations, then supply any missing proposed trims, beats, methods and checks. Mark partial coverage explicitly. Inspect the result beside the original before continuing.
