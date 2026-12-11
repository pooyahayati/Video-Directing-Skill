# Vidu

Vidu Platform, Q3 subject references and version-specific frame routes · Documentation checked 2026-12-11.

## Choose this route

Use image-to-video to bring one picture to life. Choose Reference to Video for the same subject in a new composition; confirm the selected Q model. Use a start/end operation only for a required transition and a version that lists it.

## Inputs and controls

On Q3's subject-reference route supply the named subject and refer to it in the prompt using `[@name]` with its exact registered name. A product reference defines appearance. It does not specify where to put the camera. The documented Vidu 2.0 start/end operation treats the first image as the start and the second as the end.

Use the model map for the chosen Q3 variant or Q4 preview, especially audio and available duration. Check the matching version's endpoint before preparing a request. A working two-image example for 2.0 cannot establish what a Q model accepts.

## Give the filmmaker these steps

For **Q4 Preview image-to-video**, the documented `img2video` operation uses the supplied image as the opening. Use the Q4 Preview model map and task page for available lengths and resolution. A request to match the subject in a new composition belongs on that version's reference route.

Register or select the subject if this is a reference shot, attach the most informative image and paste its actual tag. If the shot must begin at a particular pose, select the image-to-video route and put the pose there. Read back the selected model, duration and orientation.

## Example motion prompt

> [@BlueCup] rests beside the window. From handle height the camera slides left until daylight appears through the handle. Keep the blue glaze and the uneven lip visible as the camera stops.

## Check the take

Check the cup on the first frame and at the reveal, including the outline inside the handle. A failed tag or unsuitable subject view should be corrected before adding further references.

## Official sources

- [Vidu model and version map](https://platform.vidu.com/docs/model-map)
- [Q3 named subjects and prompt syntax](https://platform.vidu.com/docs/api-reference/video-models/vidu-q3/reference-to-video)
- [Vidu 2.0 ordered start/end operation](https://platform.vidu.com/docs/start-end-to-video)
- [Q4 Preview opening-image operation](https://platform.vidu.com/docs/api-reference/video-models/vidu-q4-preview/image-to-video)
