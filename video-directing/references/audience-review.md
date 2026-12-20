# Review a cut and its intended audience effect

The filmmaker can send a changed project, a take or just a group result such as “Two of four readers understood why she moved. One was unsure.” Reuse the approved goal. Ask which version they saw before attaching counts. Do not request names or analytics access. The workflow ends at direction and handoff unless the filmmaker brings back evidence.

## Offline review

Run from the skill folder. Supply the actual path to the saved production file. The report goes to standard output and reads the same validated plan, tool slots, cut and linked board used by the handoff page. It never writes a take, edits the plan or contacts a provider.

```text
python scripts/review.py ../examples/production-methods/rain/production.json
python scripts/review.py ../examples/production-methods/crescent/production.json
python scripts/review.py ../examples/production-methods/tutorial/production.json
```

With only the installed skill, replace the example path with your project. Without Python, use the same fields as a short private checklist. Read the eye path and joins first. Compare the picture order, cause, kept action, sound and final operator text. Recheck a changed take and dependent joins before interpreting any observations. Repeated techniques invite a comparison, never an automatic cut. The guide status is evidence provided by the operator. Review does not log in or verify a live service.

## Keep the record small

Use existing `attention` on board rows or shot records. The linked board owns its attention path when present. Put the following optional fields in the relevant shot of `production.json`. Legacy records remain usable. Use a single reason in `technique_reason` to explain the primary choice and what each companion contributes.

```json
{
  "technique_ids": ["dynamic-lighting", "side-light", "locked-off-shot"],
  "technique_reason": "Changing light proves depth. Side light gives the edge a shadow while the fixed rim rules out a turn.",
  "locks": ["camera", "focus"],
  "story_beat": {
    "primary": "dynamic-lighting",
    "expectation": "The mark might be printed.",
    "change": "The edge of light reveals raised metal.",
    "witness": "The bevel and its narrow attached shadow appear together.",
    "question": "What do you remember about the mark and how could you tell?",
    "guard": "The rim and blue speckles stay registered.",
    "payoff_s": 2.25,
    "read_s": 0.75
  }
}
```

- A lock applies for the whole shot. `camera` forbids camera travel and rotation, `focus` forbids a transfer, `music` forbids score-driven choices and `audio` means a fully silent result. A film without dialogue can still have sound. Preserve the approved sound mode separately.
- Use `no_slideshow` when the viewer must see action inside the scene. The record blocks a Ken Burns choice on that shot. Inspect the actual subject, contact, light or depth change separately. Motion of the whole frame can conceal a static illustration.
- A locked camera cannot orbit at the same time. For a move followed by a hold, use separate final edit intervals, for example `"technique_ranges_s": {"truck-or-slide": [3, 5], "locked-off-shot": [5, 8], "rack-focus": [5, 7]}` inside a shot running from 3 to 8. Use a technique ID once. Unspecified ranges cover the whole shot. Explicit locks take priority across all phases. Revisit these times if you recut.
- `story_beat.primary` names a selected technique. The other fields state a testable change in plain language. Translate the question into the viewer's language without naming the expected answer. Keep artist notes, alternative cards, failure cases and research out of the prompt.
- `payoff_s` is the first **final timeline** instant when the evidence is complete. For an unretimed shot use edit start plus the source event time minus the source in point. For a retime inspect its actual mapping. `read_s` is the director's estimate for this particular detail at the actual size. It is not a universal hold. Compare the time remaining before the cut to this estimate. A positive margin cannot prove comprehension. A return from a model may put the event somewhere else.
- The cup exercise keeps raw seconds 1–4 at edit seconds 0–3. The light settles at raw 3.25, leaving 0.75 seconds to see the ridge. If a viewer sees only a color change, test the light angle before asking for a longer clip.

## Record evidence only when supplied

First read the board with captions and notes hidden, at the intended size. Ask the neutral question once. A model's prediction, a director's expectation and a human response are different evidence. Record human answers as aggregate counts in a **separate local file outside the portable project**. Leave it absent if nothing was observed. Never put observations inside the tool prompt or an upload slot.

```text
python scripts/review.py film/production.json --reads private/reads.json
```

Example shape with fictional numbers for format illustration only. Copy the full `revision` from the exact review. Each row represents one independent group of first-time viewers. Count uncertain responses inside the total. Count an incorrect inference separately from an unsure one. Keep observations for the board and finished cut separate.

```json
{
  "revision": "replace-with-the-full-review-hash",
  "reads": [
    {
      "shot_id": "S02",
      "medium": "board",
      "cohort": "first look A",
      "total": 5,
      "correct": 2,
      "uncertain": 1,
      "next_change": "Delay the second person's step until the invitation is clear."
    }
  ]
}
```

The revision covers the plan and linked board records. When replacing media in place, changing a panel or using an independently edited cut, change the plan's `cut_revision` label first. The review does not fingerprint all external media. Never relabel observations from an older edit. State group size, uncertainty, one alternative explanation and one change to try. Do not pool incompatible groups or present a small exercise as proof of impact.

## Choose a useful outcome

| Project | Question to ask without prompting the answer | Guard against |
|---|---|---|
| Silent story | What made them move closer? | Reversing who acted first |
| Product | What feature do you remember? What made you think that? | Invented features or distorted lettering |
| Tutorial | What would you do next? Can you repeat it unaided? | Faster pacing that hides a necessary step |
| Music | What landed on the accent? | A cut that destroys the trajectory or sound tail |
| Nonfiction | What supported that statement? | Mistaking reconstruction for source evidence |

If the filmmaker supplies distribution analytics, align the time of a dip or replay to the **published edit**. Record platform, metric definition, denominator, window, audience and version before comparing. Separate staying past the opening from how much people watched after staying. A replay could reflect confusion. Compare otherwise matched cuts that differ in one decision and protect the main goal. Never promise retention or assign an audience score from the script.
