# One Last Drop

A young viewer watches a yellow paper boat escape the rain by drifting under a garden leaf. A second drop finds the same pointed bow. This worked example follows a simulated first-time filmmaker who started with that boat, an intended audience and no pictures.

![Eight storyboard panels in edit order. A drop hits the yellow bow, the boat takes shelter under a leaf, then a second drop hits the same bow.](board-v1/overview.jpg)

## Follow the project

1. Read the [filmmaker and director's conversation in Persian](walkthrough.fa.md). The director offers a ladybird rescue, a duckling's shadow and the two-drop gag. The filmmaker chooses the gag, compares a garden puddle with a plant saucer, and separately approves the brief and its cut-paper look.
2. Open the [illustrated storyboard](board-v1/storyboard.html) in a browser. The downloaded HTML opens offline with all eight pictures embedded. Read the three shots from right to left. The [hanging drop and point of impact](board-v1/landing.jpg) show the alignment that the filmmaker asked to see before approving the pictures.
3. Open the [current production page](production.html). Use [production.json](production.json) to revise the project. Its proposed source windows and beat timings are planning decisions, including a short settle before the second cut. No returned take is implied. The [original illustrated guide](production/guide.html) and its [legacy directing export](production/production-plan.json) remain available for comparison.

## Three shots for a twelve-second cut

| Shot | On screen | Eight-second generation supplies | What to see at the cut |
| --- | --- | --- | --- |
| S01 | 0–1 s | The first drop strikes once and the bow begins to dip. | The right-facing bow is still going down when the view changes. |
| S02 | 1–6 s | The bow rises and the boat glides under the leaf. | The boat settles with the leaf tip directly above its bow. |
| S03 | 6–12 s | The second drop rolls, hangs, falls and makes the bow dip again. | The boat recovers. Hold long enough for the child to register the joke. |

The simulated filmmaker chose a vertical 1080 × 1920 delivery, the standard Veo 3.1 manual form in Google Cloud, and an eight-second generation setting for each shot. The soft water bed and two contact splashes belong in the edit. The agreed soundtrack has no speech, lip sync or music. The fixed eight seconds in this case reflect the filmmaker's chosen preset.

**Test the pause.** Let the boat settle beneath the leaf before the bead starts down. Cover the shelter beat and compare. If the second impact becomes just another drop, the pause was carrying the joke. Preserve the 1 / 5 / 6 second edit and the three original planned take lengths. Inspect motion only when a take exists.

## What the novice trial checked

| Request | Evidence in this project |
| --- | --- |
| 1. Offer at least three ideas | The first reply offers three different actions and endings for the same yellow boat. |
| 2. Approve a selected-concept brief | The filmmaker chooses idea three, then approves its ending, setting and treatment in a later reply. |
| 3. Ask about tool limits before timing shots | The tool, eight-second preset, twelve-second cut and three-shot request are known before the first timed screenplay. |
| 4. Set the canvas before producing new images | The phone format is approved first. Board panels are drawn at 540 × 960 and generation inputs at 1080 × 1920. |
| 5. Design missing scenery from the action | A low leaf with a pointed end gives the boat a reachable shelter and the drop a visible path. A wide shot establishes the geography. |
| 6. Let the filmmaker choose the setting | The garden puddle offers room for a glide. The plant saucer would require a terracotta rim to establish scale. The filmmaker chooses the puddle. |
| 7. Make style a visible choice | Cut paper and realistic miniature treatments are compared on the same drop. The filmmaker chooses matte paper, a yellow silhouette and a pale drop. |
| 8. Set the audio route before the motion prompts | Water and the two splashes go into the edit. The cues identify the frame of contact. The film has no speaking character. |
| 9. Choose the input method shot by shot | After reviewing the first handoff, the filmmaker simplifies S01 to a start frame. Two endpoints anchor the parking position in S02 and the recovery in S03. |
| 10. Direct the movement, light and camera | In the wide view the boat crosses into the fixed leaf shadow. The close camera stays still so the child sees the drop and bow meet. The take check names the exact contact. |
| 11. Match prompt format to the interface | Each shot has its own English text file for the manual prompt field. The editable JSON records file roles, edit windows, decisions and checks. |
| 12. Show and approve an actual storyboard | Eight original pictures show three shots. The filmmaker reviews the hanging drop, its landing and the recovery before approving revision one. |

## Reuse the example

Keep the shot IDs while changing the subject or timing. If a change moves the contact point in S03, revisit the parked position at the end of S02 and the affected keyframes. The [board plan](board-v1/plan.json) lists panel pictures, descriptions and cut notes. Run the following command from the repository root to rebuild it.

```sh
python video-directing/scripts/storyboard.py examples/one-last-drop/board-v1/plan.json examples/one-last-drop/board-v1/storyboard.html
```

Rebuild the current operator page and create a new archive for another device:

```sh
python video-directing/scripts/production.py examples/one-last-drop/production.json examples/one-last-drop/production.html --bundle boat.zip
```

The novice and director roles were exercised in separate turns using an isolated installation of the skill. The board and input images are original artwork produced for this sample. The trial ended at the shot handoff. Source in/out times, generated motion and the mixed soundtrack can be evaluated once footage is available.
