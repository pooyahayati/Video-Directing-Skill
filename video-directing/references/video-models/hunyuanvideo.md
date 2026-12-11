# Tencent HunyuanVideo

HunyuanVideo-1.5 official local inference · Documentation checked 2026-12-11.

## Choose this route

Choose the documented checkpoint for text-to-video or image-to-video and for the desired resolution. For a beginner with a hosted interface, first check whether it identifies this same checkpoint and exposes the corresponding controls.

## Inputs and controls

The official local runner accepts the composition as `--image_path` for i2v and the direction as `--prompt`. Pure text generation needs the initial place and framing in prose. A file on the user's computer is a valid local path for the runner; a remote host needs the actual attachment.

Local options include `--resolution`, `--aspect_ratio`, `--video_length` in frames, and `--seed`. Get the export frame rate before turning an edit interval into a frame count. Check supported shape and length for the chosen pipeline. Keep this 1.5 profile scoped to its actual input capabilities.

## Give the filmmaker these steps

If the working local runner already exists, choose the matching i2v checkpoint, provide the real opening file and record its frame count and rate next to the motion text. With only a hosted picker, ask for the displayed options and translate the same motion to them.

## Example motion prompt

> Keep the camera square to the shelf. The hand slides the green book toward the viewer until its spine catches the light from the left; the other books stay upright in the same order.

## Check the take

Check the spine and neighboring books at the first contact and exit. If a borrowed workflow cannot accept an endpoint, use a cut on the hand movement. Use post for sound unless an additional verified audio route is part of the project.

## Official sources

- [Tencent model variants, input image and CLI flags](https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5)
