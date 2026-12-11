# Google Gemini Omni

Omni Flash 1.2 in Google Flow web and the Gemini Interactions API · Documentation checked 2026-12-11.

## Choose this route

Choose Frames for a specific opening composition, Ingredients/References for recurring material seen in a new composition, and video editing for a change to an existing clip. Flow is the workspace. Read the model name in the prompt box settings.

## Inputs and controls

In Frames to Video on web, place the approved opening photo in the start slot. Leave the second slot empty for an ordinary cut. For a true continuation, inspect the selected take at the actual cut; use that clean frame as the next opening where the view continues. In Ingredients, identify each attached asset's purpose in the text.

The checked Flow matrix lists 3–10 seconds without a Google AI subscription and 3–15 with an eligible subscription for Frames, in either offered aspect ratio. Account and mode also determine extension options. Use the visible sound controls or handle sound in the edit. The help page describes a text prompt box; it does not document arbitrary timed JSON keys for that box.

## Give the filmmaker these steps

For a developer on the Gemini API, use the Interactions guide for `gemini-omni-1.2-flash`. Its text example uses the model ID and `input`; its multimodal and editing examples use the corresponding media and interaction inputs. A Flow interface setting must be mapped to an actual supported API option before including it in a request.

On the web choose Omni Flash 1.2, Frames to Video and portrait if needed. Attach the opening picture, set the requested raw length and paste only the motion paragraph. Keep the JSON timing sheet and quality references beside the editor. Return the first take with its shot ID.

## Example motion prompt

> Start with each hand already touching an end of the chain. Lift both ends together. Follow the centre gently as the last two stones leave the velvet and their shadow detaches. At the two-second mark the pendant is still rising; let it settle only afterwards.

## Check the take

Compare the moving centre with the product detail at lift-off. If one hand changes ends, address that specific failure in a second test. Check whether the end of the usable range still carries upward motion.

## Official sources

- [Flow model and subscription table](https://support.google.com/flow/answer/16352836?hl=en)
- [Create with frames, ingredients or text](https://support.google.com/flow/answer/16353334?hl=en)
- [Gemini Omni generation and editing via Interactions](https://ai.google.dev/gemini-api/docs/omni)
