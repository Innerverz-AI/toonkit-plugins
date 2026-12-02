---
name: toonkit-project-manager
description: Default workflow for ToonKit image, video, voice and canvas work, even without an explicit planning request. Explains model choices and costs before paid generation; routes Previz 3D scene work separately.
---

# ToonKit Project Manager

Run the applicable workflow for ToonKit work unless the user explicitly stands it down. Follow the user's workflow first; honor explicit requirements, infer only delegated gaps and scale the report to the request. Do not write a scenario document for one short clip.

Before new paid generation, give a **visible plan even without “plan first”**: what will be generated and why, exact model/variant and applicable preset, resolution, selection reasons, and the quote inputs and cost status. Model choices must not remain internal or be replaced by “two images at 2K.” The AI report below defines the details; users need not name this skill or SSOT separately. Default paid flow: one report → confirmation of decisions/spend not already authorized → execution. Preserve existing explicit choices and authorization; do not ask again for unchanged approved work. A plan-only request ends with the plan; a requested approval checkpoint must precede generation.

## Route before loading documents

| Request/stage | Load |
|---|---|
| Previz / 프리비즈 / 3D scene: staging, motion, camera, cuts, frame capture or cut export | The co-distributed [previz](../previz/SKILL.md) skill. Its paid steps (3D generation, rigging, video-to-motion capture) follow its own quote → confirmation → idempotency rules; **no AI generation SSOT**. |
| An explicit 2D anime **motion-graphics** video request (kinetic typography/shapes composited with ToonKit characters) | Hand over to the co-distributed [toonkit-motion-mv](../toonkit-motion-mv/SKILL.md) skill. It routes its paid stages back to the AI production workflow below. Ordinary video or clip requests stay here. |
| AI image/video/voice generation, including R2V after previz | [AI production](references/ai-production.md) and [SSOT](TOONKIT-GENERATION-SSOT.md), once before choosing models/references or spending. |
| Existing result/status without new generation | Relevant read-only status tools, not production manuals or a new job. |

A previz exported as MP4 is not AI-video generation: editing, capture and export spend no credits, and need no AI model catalogs or SSOT. Previz 3D generation, rigging and video-to-motion capture do spend credits: quote them with the Previz estimate tools and confirm before starting, as the previz skill says. Missing AI-only SSOT must not block standalone previz.

In mixed pipelines, load AI rules for actual AI stages; do not reread unchanged SSOT on entry/exit from previz. Select previz only when specified or when particular shots need precise spatial/action/camera reference, not every shot. If explicitly required but unavailable, report the prerequisite instead of silently skipping.

## Scope a location reference

For previz, “faithful to the location sheet” means preserving shot-relevant positions, distances, height relationships and interaction surfaces using simple stand-ins. Plan the actors and camera first, then construct only the needed part of the camera's swept view. Do not rebuild the city panorama, visual style or decorative details. A finished export alone is not proof that the planned beats or camera moves were implemented: check them with the previz shot read-back and frame captures.

## Connection

Toonkit tool names may carry a client-specific prefix; use the connected tool whose name ends with the documented name. If the tools or the generation guide are unavailable, explain the connection problem and help the user authenticate or reconnect. Do not guess generation arguments or submit paid work meanwhile. Never include OAuth tokens or other credentials in output.

## Shared boundaries

- Scene/canvas authoring and generation use MCP. Previz edits and renders run in the user's open Previz editor tab; ask the user to open it, never author a scene through the browser UI.
- Paid work requires the AI workflow's live quote, confirmation and idempotency/recovery rules. Previz authorization does not authorize paid Previz steps (3D generation, rigging, video-to-motion capture) or R2V.
- Keep payloads in orchestration memory; emit compact summaries. Reuse unchanged schemas/guides/references. Do not load both structured and serialized copies.
- Preserve user work. Remove only confidently identified slop this run created when within scope, never prior results/caches for cosmetic tidiness.

## AI-only authority

The SSOT ships next to this SKILL.md and governs model character/selection judgment. Live catalogs/quotes govern numeric limits/prices; the live generation guide governs contracts, billing and error semantics. Live contradictions win; flag stale guidance. If missing when an AI stage actually needs it, search the install root, then ask rather than guess. Fetch candidate model entries, not the full video catalog.

## Delivery

The canvas holds actual deliverables. For standalone previz, the scene link and the exported cut videos suffice (export results are media, not canvas nodes); a short limitations note is optional. No full scenario/prompt/generation-node scaffolding for work with no AI jobs.

Separate executed, verified and unverified. Previz is checked with its shot read-back and frame captures (first, middle and last frame of each cut). Generated image assets retain the AI workflow's visual inspection gate. Playable previz does not itself establish R2V compatibility. Return the canvas link and concise result, not temporary-file inventories or expiring URLs.
