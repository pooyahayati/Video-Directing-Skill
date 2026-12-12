# Deliver a visual storyboard

For a full novice project, move from the approved script and output shape to a viewable board. For an explicit text-only shot list, deliver the requested list. Preserve an approved board when the user enters later in production.

1. Stage each shot in delivery aspect. Use a permitted photo, an original scene-specific sketch or a generated panel. Show the character or object, their position relative to a landmark, scale, light side and the action at one instant. Even a rough drawing must let the viewer judge framing and where the subject is. Boxes of prose cannot show this.
2. Give every shot at least one actual picture. Add an end or intermediate picture when a reveal, visible gesture, constrained endpoint or incoming cut depends on it. If two shots share a continuous frame, reuse the **same file** where appropriate. For a change of angle, draw the new view with the matched action or eyeline.
3. Write a short `director_note` for each new shot explaining why its framing, camera position, light or cut helps this action. Include the shot ID, interval, visible action, important sound and join. Add arrows or a second image where the motion is ambiguous. Board thumbnails and final generator inputs may differ. Identify each by its real file and role.
4. Open the board in **Pictures only** and check whether the intended visual action reads in order. Then switch to **Director’s notes** for the framing rationale, timing and each image’s use. For a sound-led beat, separate what the pictures establish from what the sound will add. Ask which panel to revise or whether this specific board revision is approved. A camera, setting or timing change can also affect an adjacent panel. Only proceed to final generation inputs after approval or explicit delegation.
5. If image generation is unavailable, use authorized existing images or draw actual rough panels locally. If no visual route is available, mark the board **pictures pending**, name the affected shots and the missing route, and provide their panel directions. A request to wait for approval remains active.

## Optional review notes

At a decisive cut give the shot an `attention` object with three short strings in the filmmaker's language. Its `first` is the first point of interest, `competes` is the strongest distraction, and `next` is the target to find next. These appear with director notes. Run the [clean read](creative-review.md#read-the-pictures-first) first. Leave out notes that cannot change a choice.

For ambiguous motion, a panel may carry `"arrow": [0.68, 0.76, 0.86, 0.76]`. Use two distinct normalized points in the delivery rectangle, starting at the top left. Right increases x even in right-to-left layouts. This overlay is visible on the notes thumbnail only. The original, enlarged view and upload stay clean. Describe direction in the caption and actual content in the alt text. An arrow explains intent. It cannot prove the movement reads.

When the approved action needs a wording check, add optional [action cues](production-record.md#compare-an-editable-board) to that shot. Keep them out of the picture captions.

## Package existing panel art offline

The standard first delivery is the picture board. Multiple panels can explain motion within a shot while one or zero images go into the generator. For an animatic request, supply panel order, hold times and sound cues for the filmmaker to assemble externally. After approval, hand the selected images and shot IDs to the [production handoff](production-handoff.md).

The standard-library [board assembler](../scripts/storyboard.py) embeds local PNG, JPEG or WebP panel images in one HTML file that can be opened offline or printed. Draw or generate the art first. Put selected copies beside the plan or in a subfolder. The assembler reads a group of shot packets and uses only the fields needed to show the board. Duration values are seconds on the edit timeline. Supply native panel captions and action notes in the filmmaker's language. New panels use `use` with `story` for story reading, `compare` for a visual reference, or `upload` for an actual tool input. For an upload add `slot` with the exact control name. Older panels default to story use. Confirm any promotion to upload in the shot handoff. One shot may have three board panels and only one uploaded image. ISO language and direction are optional.

```json
{
  "kind": "directing_plan",
  "title": "Finding the screw · Board 1",
  "language": "en",
  "delivery_aspect": "9:16",
  "shots": [
    {
      "shot_id": "S01",
      "edit_range_s": [0, 3],
      "action": "Locked view. The hand tips the tray toward the window.",
      "director_note": "Holding on the divider lets the viewer find the screw as the worker does.",
      "attention": {"first": "Fingers on the near lip.", "competes": "Bright window edge.", "next": "Blue screw at the divider."},
      "sound_note": "Felt scrapes against wood. Cut when the screw catches the light.",
      "panels": [
        {"file": "frames/tray-start.png", "label": "Start", "use": "upload", "slot": "Start image", "alt": "Fingers catch the near edge of a flat tray."},
        {"file": "frames/tray-end.png", "label": "End", "use": "story", "alt": "The tilted tray reveals a blue screw against the brass divider."}
      ]
    }
  ]
}
```

With the selected files in place, run from the skill folder:

```text
python scripts/storyboard.py path/to/plan.json path/to/board.html
```

A missing image or malformed interval keeps the board pending. Other light-weight layouts, drawings or approved storyboard tools are equally usable if the filmmaker can open the actual pictures. [ScreenSkills on storyboard panels and shot continuity](https://www.screenskills.com/job-profiles/browse/animation/pre-production/storyboard-artist/)
