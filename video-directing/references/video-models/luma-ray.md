# Luma Ray

Ray 3.2 in Luma Agents API · Documentation checked 2026-12-11.

## Choose this route

Choose a start anchor for a composed opening, a timed keyframe only for a necessary intermediate event, and text only if the camera can establish the shot from the description. Dream Machine and Luma Agents expose different interfaces.

## Inputs and controls

For anchor-based generation the API accepts `video.start_frame` and `video.end_frame` separately. Use an accepted image reference such as a hosted URL or a returned file identifier. An unneeded end may be omitted. For a genuinely time-critical change consult the distinct multi-keyframe route and its position and guidance rules.

Select `ray-3.2`, `type: "video"`, aspect ratio, a supported resolution and duration such as `5s`. A request for a five-second raw take can still contain a two-second edit. Read the selected route's restrictions before combining anchors, multi-keyframes or looping.

## Give the filmmaker these steps

The Ray 3.2 guide excludes `start_frame` and `end_frame` at `10s`. Its separate multi-keyframe route uses `keyframes` with corresponding `keyframe_indexes` on a 24 fps output grid. Keep the shot length and the chosen conditioning mechanism together in the handoff.

For a manual interface ask which Ray version and keyframe controls are visible. Put the approved image at the opening. Use the actual time-position control only when the shot needs it. For the API provide the documented media shape and a prompt with the movement between anchors.

## Example motion prompt

> The hand holds the paper flat. A strip of window shadow travels across the fold as the corner lifts and reveals the ink beneath. Keep the overhead camera still; finish with the ink in full view.

## Check the take

Inspect the reveal inside the actual usable range. If intermediate guidance holds the paper rigid, remove the unnecessary middle image and test the same motion.

## Official sources

- [Ray 3.2 generation, anchors, timing and API examples](https://docs.agents.lumalabs.ai/guides/videos/generation/)
- [Dream Machine web workflow for start and end keyframes](https://lumalabs.ai/learning-hub/how-to-use-keyframes)
