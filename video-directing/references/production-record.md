# Editable production record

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
- Other methods are `footage`, `capture` and `edit`. Give the person a copyable `instruction` for the editor or camera operator. Use an input with role `source` for existing footage. An editor may work from a title card, an audio file or an empty canvas. Omit generation fields on these shots. For a selected take set `take` to a ready asset ID and `source_range_s` to its observed in/out, measured from that file. Keep that range null or absent until observed. A planned raw interval is optional for non-generated work. For a retime explain the mapping in `retime_note`. For overlapping timelines note the transition in the join.
- `join` records the incoming transition or the first shot's editorial context: `kind` is `cut`, `match-action`, `same-view`, or `independent`, and `note` explains what the viewer sees. For a linked join include the earlier shot ID as `from`. For a generated same-view continuation assign the derived asset to the start slot (or the trimmed source video to extension). A different camera angle uses its own opening or reference and a named phase/eyeline match. Keep a loop's final target and its intended use in the endpoint reason.
- Use bank IDs that exist in the installed catalog. Use `technique_reason` to tell the beginner why the selected camera, light or editorial choice draws attention to this shot's event. Translate it into visible behavior in the prompt or operator instruction.
- Additional supported modes are `last-frame` for an end-only input and `keyframes` for a supported ordered sequence. Assign each ordered image to the `keyframe` slot. Add `at_s` on an input only when the interface accepts that time. A required last-frame slot still needs its endpoint reason. Record the selected mode's actual image count, order and transition limits in its settings.
- All source and edit intervals use an inclusive start and exclusive end. In a three-second edit at 24 fps the last visible frame starts at 2.958 seconds. Place a required landing strictly before the out point and allow time to see it. For a ready same-view opening extracted from an earlier shot, record `source_time_s` from the reviewed take, or `timeline_time_s` when exporting the edited composite. Supply the take's `fps` or the delivery's `fps` respectively when known. A pending extraction remains a written request until it exists.
- Run the page builder again after changing the record. A failed validation preserves the last good page. For older project files keep the approved originals, carry over their known decisions and references, and fill missing reasons or proposed times before using this format. Avoid inventing observed source ranges during migration.
