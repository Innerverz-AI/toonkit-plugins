---
name: previz
description: Create or edit a ToonKit Previz 3D scene (프리비즈, 3D 장면, previz, blocking, camera, cuts) and render frames or an MP4 per cut with the toonkit_previz_* MCP tools. Use for previz, 프리비즈 or 3D scene requests, or when a production stage needs a camera/action reference video.
---

# ToonKit Previz

Previz is a 3D scene editor reached through the `toonkit_previz_*` tools. The server owns the
workflow, the limits and the error table; this skill only adds the rules
that keep a session cheap and safe. Tool names may carry a client prefix; use the connected tool whose
name ends with the documented name.

## Before the first call

- **No Previz tools listed?** Do not guess commands or fall back to another 3D route. Tell the user
  Previz is not available on this connection (feature not enabled, or the connection lacks the Previz
  permission) and help them reconnect. `INSUFFICIENT_SCOPE` means the same: reconnect and approve.
- **Canvas 3D Reference nodes** are edited by a person in their editor, not by this skill: a server
  with Previz enabled does not offer tools for them. Offer a Previz scene instead.
- **Read `toonkit_previz_get_guide` once per session**, before the first edit, and follow it. Do not
  copy its numbers into plans or memory as fixed values; it is the authority. Before creating a scene
  or starting a sequence of edits, find a listed tool for each required operation. If a tool is
  missing, tell the user which part of the request is unavailable before changing the scene.
- Call each operation through its own tool using the advertised input schema. For props and
  stand-ins, use the asset placement tool with a built-in or registered asset id.
- **Never guess an action or argument name.** Take them from the tool's input schema; for an action,
  argument, default or range the schema does not show, call `toonkit_previz_get_reference` (with
  that `tool`) and use what it returns.

## Sending and waiting

- Each scene edit, creation, capture or export takes an `idempotencyKey`.
  Reuse the same key only to recover a lost response or while the request is still `PENDING`; after a
  rejection fix the cause and send a **new** key.
- Echo the `expectedVersion` you read with `toonkit_previz_get_scene`. For page-scoped edits, pass the target
  `pageId` explicitly when working outside the first page. Ids are unique per page.
- A `PENDING` receipt is not completion. Follow it with `toonkit_previz_get_mutation` (`sceneId` +
  `seq`) until a final status; wait at the interval the guide or receipt gives, otherwise at least 2
  seconds, lengthening the wait as it stays pending. `APPLIED` carries the new `committedVersion`:
  use it as the next `expectedVersion`.
- `consumer.attached` false means no editor tab is open: give the user the scene `url`, ask them to open
  it and keep it open, and keep polling. **Never resend** the pending edit meanwhile. `consumerCompatible` false
  means the tab needs a reload.
- `basisChanged` true means the user edited in between: read the scene before the next edit.
- Capture and export results carry short-lived URLs. Use them to look, never paste them into the
  report, files or logs.

## Money

Previz editing, capture, export and anything whose description says it does not spend credits are free.
A tool whose live description says it spends credits or takes `quotedCredits` (3D generation,
rigging, video-to-motion capture where offered) is paid:

1. Offer the free stand-in first. Paid tools are registered only for some connections: decide from the
   listed tools and their descriptions, never assume one exists or is free.
2. Quote with the matching estimate tool for the exact input, show the user the credits and what they
   buy, and start only after they confirm. A new input or a changed quote needs a new confirmation.
3. Send the quote as `quotedCredits` and follow the billing rules of `toonkit_get_generation_guide`
   (read it once before the first paid call): reuse the same `idempotencyKey` to recover a lost
   response — a new key is a new charge; `PREVIZ_GENERATION_QUOTE_CHANGED` means quote and confirm again.
4. Follow paid jobs with their get tool; never resubmit a job that is still processing.

Previz authorization does not authorize AI image/video generation (R2V) that uses the export; that stage
follows the project manager's AI production workflow.

## Deliver

Look before reporting, as the guide's "Look, then fix" step says (describe the shot, capture the first,
middle and last frame of each cut). Export each requested cut with `toonkit_previz_export_cut`; the
result is a video media item the user owns. Before a later AI stage uses it as a reference, confirm
through that stage's model contract or estimate that the model accepts it. Report in the
user's language: what is in the scene, each cut and what it shows, what you assumed, which paid steps
ran (with credits) and the scene `url`. Separate verified from unverified.
