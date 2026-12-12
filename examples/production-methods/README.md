# Choosing how to make each shot

Open the [Persian shot-by-shot review](report.html) locally to compare four simulated beginner projects. Each production page opens offline. Select a shot in its table to see why it uses this method, where each asset belongs, which slots to leave empty and what to paste, record or edit. The copy buttons expose both the operator instruction and the timed directing record. Keep the example's folders together when moving it.

| Project | Decision exercised | Open the work |
| --- | --- | --- |
| Silent fiction, 10 s | A face turn needs one portrait, a passing shadow is composited, and a specifically approved paper fold justifies guiding both ends of the final shot. | [Picture board](fiction/board.html) · [Production page](fiction/production.html) · [Filmmaker conversation](fiction/walkthrough.md) |
| Screen tutorial, 8 s | An existing screen capture establishes the filter. A pickup from the same working interface supplies the empty search and recovery. All three source trims were measured. | [Picture board](tutorial/storyboard.html) · [Production page](tutorial/production.html) · [Filmmaker conversation](tutorial/walkthrough.md) · [Finished silent tutorial](tutorial/tutorial.mp4) |
| Lighthouse animation, 7 s | An exact illustrated landing connects the shots. The wave can use a single opening once the outgoing edit's last visible frame has been reviewed and exported. | [Picture board](animation/board.html) · [Production page](animation/production.html) · [Filmmaker conversation](animation/walkthrough.md) |
| Music-led title, 8 s | A texture can start from text, an original dial supplies the next opening, and the final freeze belongs in the edit. The original recording sets the cut times. | [Picture board](music/storyboard.html) · [Production page](music/production.html) · [Filmmaker conversation](music/walkthrough.md) · [Original track](music/inputs/pulse.wav) |

The [two-shot fiction revision](fiction/revision/production.html) repeats one phase of a hand action from a new camera angle. Compare its openings with the same-view lighthouse handoff. Its two shots are an alternate exercise and are counted separately from the eleven main shots.

## Reproduce a handoff

The four cases use original practice material. The conversations and approvals are role-play. Only the screen tutorial was recorded and edited to a finished video. Generated takes and observed trims in the other cases stay pending. Boards are illustrations, and the screen panels are captures of the working practice interface.

Open [two entrances to the waiting story](fiction/openings.html) with the adjacent art folders intact. Review one version before reading the comparison. The wide entrance is an experiment using existing art. All five current handoffs link an editable board revision through `storyboard_plan`. Keep the older example files for comparison.

From the repository root, using Python 3.10 or later:

```sh
python video-directing/scripts/production.py examples/production-methods/fiction/production.json examples/production-methods/fiction/production.html
python video-directing/scripts/storyboard.py examples/production-methods/tutorial/board.json examples/production-methods/tutorial/storyboard.html
python -m unittest discover -s tests
```

The same production command works for each folder's `production.json`. To review a different take, add the actual source file and measured in/out, then rebuild the page. Timing and links are checked before the last good page is replaced.
