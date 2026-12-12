# Development roadmap

Version 0.4.0 adds scene-question lookup, character and location guidance, and two ways to review a picture board. Each shot handoff gives the filmmaker the inputs and steps to use in their own tool. The next production test follows a first-time filmmaker and their returned footage through the edit. [Release 0.4.0](https://github.com/pooyahayati/Video-Directing-Skill/releases/tag/v0.4.0) · [Project guide](PROJECT.md)

The [One Last Drop sample](../examples/one-last-drop/README.md) exercises the concept, brief, visual approvals and per-shot prompt handoff with a simulated novice. The next pilot can start from that handoff and review returned footage or involve a first-time filmmaker in the full production.

The [four-project trial](../examples/production-methods/README.md) adds an eight-second tutorial with measured screen recordings and a playable cut, plus three simulated projects with generated takes still pending. A two-angle fiction revision tests a change of camera against a continuing hand action. A human pilot with actual model returns is still open.

## Pilot a film with a first-time filmmaker

A useful pilot would be a 20-second film about making a linocut print. The reveal happens when the printmaker lifts the paper. Start with a first-time filmmaker, source material they can share and the intended viewer. Agree on the tool for any missing shot. Use the skill to direct the film. Have the filmmaker assemble the cut in their editor and record the first instruction that leaves them unsure what to send or do.

A reviewable pilot includes the source inventory, chosen script, numbered storyboard, prompts actually used, selected takes and a playable cut. Watch the reveal at delivery size. Check the hand position, motif and light direction across adjoining shots, and compare the cut length with the brief. If a take needs a correction, keep its shot ID and record the one change that fixed it. The README cover illustrates the proposed subject. The pilot itself remains to be made.

## Improvements to test

| Priority | Proposed change | How to tell it helped |
| --- | --- | --- |
| 2 | Write more examples for high-use screenplay, storyboard and sound decisions. Start with a weak decision observed in the pilot. | For a progressive reveal, the screenplay identifies the action that exposes the print, the board shows exactly when its design becomes visible, and the sound note names an audible cue or intentional silence. Each instruction can be used in its own destination. |
| 3 | Provide a reusable project record for approved assets, shot IDs, durations, takes and pending decisions. Add checks for missing references and inconsistent timing. | Resume in a fresh chat with “Change only shot three.” Its neighbors keep the correct handoff and any dependent timing or sound cue is updated. The unchanged shots remain traceable. |
| 4 | Exercise one generator handoff with the filmmaker's chosen interface, then test a companion handoff when a reference view or production route is missing. | Another filmmaker can identify the exact input file, input slot, prompt, returned take and acceptance check. Record the model, interface and test date alongside the result. |
| 5 | Make common directing scenarios repeatable and run the bank integrity check whenever the bank changes. | Recheck a bare idea, a locked script, private assets, a short source clip and a dubbing-only request. Confirm that each returns the requested deliverable, respects its limits and gives a usable next action. |

For the next review, bring actual selected takes, a project record that survives a change of chat, and any card revisions justified by the observed results. The generator and companion trials can then target the remaining gaps in that film.

## Which examples to improve first

These figures describe the 0.2.0 bank. An **eligible card** lists the destination itself or inherits it from its book. A **dedicated example** is an explicit cue for that destination. Other eligible cards use their own general direction with the destination guidance. One card can serve several destinations.

| Destination | Eligible cards | Cards with a dedicated example |
| --- | ---: | ---: |
| Screenplay | 248 | 18 |
| Storyboard | 465 | 37 |
| Still image | 310 | 310 |
| Video | 363 | 363 |
| Audio | 19 | 8 |
| Edit | 154 | 18 |

Choose additions where a different instruction changes what the filmmaker can write, draw, record or cut. Each still-image card already includes a check that can be judged from one frame. The [bank maintenance guide](../video-directing/references/bank-maintenance.md) explains how to add or refine a cue while preserving its existing ID.
