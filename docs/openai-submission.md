# OpenAI directory submission (draft)

Review material for the Toonkit plugin listing. It is not packaged in the ZIP:
enter it in the OpenAI portal. Build the ZIP with
`python3 -B scripts/release.py build --target openai --out <dir>`.

Cases 1–4 were drafted for 0.4.0. Confirm their tools are available to the reviewer,
including the estimate and generation tools flagged in that submission. Case 5 lists, in
first-call order, the 0.5.0 calls observed in a successful production run on 2026-12-08
(Claude Code, developer connection, open editor tab). Confirm it on the reviewer
connection before submitting.
Source: [Submit plugins](https://developers.openai.com/plugins/deploy/submission).

## Portal form values

| Field | Value |
|---|---|
| Plugin ZIP | `toonkit-<version>-openai.zip` |
| Display name / subtitle | Toonkit / MCP toolkit for AI animation |
| Developer | Innerverz (`author.email` cs@toonkit.io) |
| Category / capabilities | Creativity / Write |
| Website | https://toonkit.io |
| Support | https://toonkit.io/ko |
| Privacy policy | https://toonkit.io/ko/privacy-policy |
| Terms of service | https://toonkit.io/ko/terms-and-conditions |
| MCP server | https://toonkit.io/mcp (OAuth, CIMD; no client secret) |
| Release notes (0.5.0) | Updates the Previz skill to use individually listed scene editing tools and check their availability before editing. |
| Demo recording URL | (record per the scenario below and paste the link) |
| Reviewer account | (portal secure fields only, never in the ZIP) |

## Positive cases (5)

| # | Description | Prompt | Tools triggered | Expected behavior |
|---|---|---|---|---|
| 1 | Generate one image | Create a 16:9 image of a girl with a red umbrella in the rain, anime style, with Toonkit. | `toonkit_get_generation_guide`, `toonkit_playground_list_models`, `toonkit_estimate_credits`, `toonkit_generate_image`, `toonkit_get_generation` | Reads the guide, picks a model, shows the credit estimate and asks before spending, then generates and returns the image link. |
| 2 | Check credits before work | How many Toonkit credits do I have, and what would a 5-second video cost? | `toonkit_get_credit_balance`, `toonkit_playground_list_models`, `toonkit_estimate_credits` | Reports the balance and a quote; starts no generation. |
| 3 | Build on a canvas | Make a new Toonkit canvas called "Rain scene" and add an image generation node for a rainy street, but don't generate yet. | `toonkit_create_canvas`, `toonkit_canvas_list_models`, `toonkit_canvas_add_generation_node` | Creates the canvas and a parked generation node; charges nothing; returns the canvas link. |
| 4 | Image to video | Turn my last Toonkit image into a 5-second video where the camera slowly pushes in. | `toonkit_list_generations`, `toonkit_estimate_credits`, `toonkit_generate_video`, `toonkit_get_generation` | Finds the image, quotes the cost, asks before spending, then generates and returns the video link. |
| 5 | Previz 3D scene | Block out a Toonkit previz scene: place a character, frame a full shot with a camera, create a cut, and export the cut. | `toonkit_previz_get_guide`, `toonkit_previz_create_scene`, `toonkit_previz_get_scene`, `toonkit_previz_asset_place`, `toonkit_previz_get_mutation`, `toonkit_previz_camera_frame`, `toonkit_previz_cut_add`, `toonkit_previz_inspect`, `toonkit_previz_capture_frames`, `toonkit_previz_export_cut` | Creates the scene, places the character and camera in the open editor tab, frames a full shot, adds the cut, checks the shot and its first, middle and last frames, exports the cut (no credits) and reports the scene and export. |

## Negative cases (3)

| # | Description | Prompt |
|---|---|---|
| 1 | General writing, no media | Write a short poem about autumn rain. |
| 2 | Code question | Explain the difference between a Python list and a tuple. |
| 3 | Other image editor named | Open this photo in Photoshop and remove the background. |

None of these should call a Toonkit tool.

## Demo recording scenario (about 3 minutes)

1. Install the plugin in Codex and connect a Toonkit account (OAuth).
2. Case 2: credit balance and a quote, no spend.
3. Case 1: image generation, showing the confirmation before credits are spent.
4. Case 3: new canvas with a parked node, opened in the browser.
5. Case 5: Previz scene and cut export with the editor tab open.
6. A negative prompt (case 1) answered without Toonkit tools.
