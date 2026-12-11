# Runway Gen and Aleph

Gen-4.5 creation and Aleph 2.0 editing in Runway · Documentation checked 2026-12-11.

## Choose this route

Choose Gen-4.5 for a new shot from text or an image. Choose Aleph 2.0 when the performer, camera path or timing already exists in source video and the job is to change part of the image.

## Inputs and controls

**Gen-4.5.** Give the image-to-video route the approved opening still. Describe subject motion, camera relationship and landing in positive physical language. For text-to-video also establish the place, subject and initial frame. Check the ratio list for the specific route. A still typed as a filename in the paragraph never attaches it.

**Aleph 2.0.** Supply the actual source clip. The API's edit mode uses `promptText` and `duration: "auto"` and excludes a ratio override. The reference and extend modes have different clip lengths and image allowances. Follow the selected mode's input table before offering extra images.

## Give the filmmaker these steps

Starting from a photo, select Gen-4.5 image-to-video, attach the opening, select orientation and duration, and paste the motion. Starting from a take, select Aleph edit, add that take and say exactly what should change and stay aligned. Give the user just the applicable route.

## Example motion prompt

> The fingers turn the cup a quarter turn on its base. The camera holds level with the rim. A narrow line of window light crosses the glaze until the maker's stamp becomes visible.

## Check the take

For an Aleph version use this edit instruction: “Change the table covering to worn dark linen. Keep the hand, turn of the cup, stamp and camera path aligned with the supplied take.” Compare the stamp position on the same source frames.

## Official sources

- [Runway model IDs and usage](https://docs.dev.runwayml.com/guides/models/)
- [Media and ratio constraints by mode](https://docs.dev.runwayml.com/assets/inputs/)
- [Image-to-video prompting](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide)
