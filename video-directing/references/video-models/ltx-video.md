# Lightricks LTX Video

LTX-2 family, official local pipelines and ComfyUI integration · Documentation checked 2026-12-11.

## Choose this route

Ask for the checkpoint, pipeline or workflow and the user's intended audio. The LTX-2 family includes audiovisual generation. A node graph may expose different controls from the official Python pipeline.

## Inputs and controls

In the official conditioning interface the opening image can be bound at output frame index 0. A guide can target an interior pixel-frame index. Replacement conditioning has stricter index alignment; consult the pipeline's conditioning table before assigning a frame. Keep an estimate in seconds until the export frame rate is known.

Use the checkpoint and pipeline's supported frame count, frame rate and dimensions. Convert a timed image into an allowed output-frame index. Put local images in the image-conditioning nodes or arguments, while scene, choreography, lighting, camera and the agreed sound go in the prompt.

## Give the filmmaker these steps

The official quick start uses LTX-2.5. LTX-2.3 remains documented as a legacy checkpoint. Match the graph and weight bundle to the selected version before offering a concrete command; their checkpoint files are packaged differently.

With an existing graph, identify its checkpoint and image-conditioning node, load the opening picture, report the actual values for frame count and rate, and paste the action. If the local setup is missing, provide the shot packet and an available hosted alternative for the filmmaker to choose.

## Example motion prompt

> A potter's thumb releases the wet rim; the wheel keeps turning at a steady speed. Hold the close camera beside the rim as a thin window reflection circles once. In the studio we hear the soft wheel motor.

## Check the take

Watch the rim after thumb release and audition the wheel sound. For a silent assignment omit the audio direction and use the workflow's supported output or remove the audio track in post.

## Official sources

- [Official local pipelines and workflows](https://github.com/Lightricks/LTX-2)
- [Image conditioning and allowed frame indices](https://github.com/Lightricks/LTX-2/blob/main/packages/ltx-pipelines/docs/conditioning.md)
