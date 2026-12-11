# MiniMax Hailuo

MiniMax official CLI, Hailuo 2.3 / Fast, Hailuo-02 and S2V-01 · Documentation checked 2026-12-11.

## Choose this route

Route by source material. Hailuo 2.3 can create a shot from text or an opening still. Its Fast image route requires a still. The official CLI routes a first-and-last pair to Hailuo-02 and a subject reference to S2V-01.

## Inputs and controls

For an opening image pass the local file as `--image`. For Hailuo-02 use `--image` with `--last-frame` when a necessary landing is already approved. For subject continuity use the subject route and `--subject-image`. Keep a photograph of the back of a prop in visual checks unless that feature will be visible.

Use the chosen model's supported resolution and duration combination from the current command help or UI. Describe one move and its end. Reserve enhanced or automatic prompt rewriting for a second trial if the literal prompt is important. H3 uses a separate multimodal route.

## Give the filmmaker these steps

For **MiniMax-H3** in the same CLI, use the v2 route. Assign reference images, video or audio to their respective flags. A reference audio file needs a visual reference; a last frame can stand alone. The official command lists integer durations of 4–15 seconds. Identify a source clip as motion guidance and a product photo as appearance when they have different jobs.

Tell a manual user which Hailuo version to select and where to place the opening photo. If they use the official CLI, give the image argument separately from the English motion text. Ask for the model picker if the paired-frame version is missing.

## Example motion prompt

> Slide a little to the right with the cup as the hand draws it across the wood. The handle emerges from behind the fingers and catches a thin strip of daylight. Come to rest with the whole handle visible.

## Check the take

At the stop, check that the handle stays attached at both ends. If a desired final position is essential, try the named first/last model with a compatible view after reviewing the simpler take.

## Official sources

- [MiniMax official CLI video command and supported model routes](https://github.com/MiniMax-AI/cli/blob/main/src/commands/video/generate.ts)
