# Amazon Nova Reel

Retired on Amazon Bedrock · Lifecycle checked 2026-12-11.

## Recognize an existing project

Amazon lists both Nova Reel v1.0 and v1.1 at end of life on September 30, 2026. A retained request can contain prompts, seed values, reference images or a list of shots. The old model IDs and the former generation guide are useful for interpreting those files. Route new jobs to a supported model selected with the filmmaker.

## Give the filmmaker these steps

Ask for the exported take, its source image and the shot description. If the clip already works, cut from that real file. If it needs a new gesture, read the old prompt for camera and action, keep the same reference role, and plan the edit timing against the replacement's allowed duration. A prior seed has meaning only in its original pipeline.

**Example migration.** An old six-second shelf shot needs a two-second excerpt. Retain the opening photograph, choose the new generator's supported raw duration and direct one action: “At shelf height, follow the hand pulling the blue book forward. Stop as the spine catches the window light.” Review the book's position at the planned cut. Record the replacement engine and leave the old project's model ID in its history.

## Official sources

- [Amazon Bedrock Nova Reel lifecycle](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-reel.html)
- [Bedrock lifecycle by model version](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html)
- [Historical Nova Reel generation guide](https://docs.aws.amazon.com/nova/latest/userguide/video-generation.html)
