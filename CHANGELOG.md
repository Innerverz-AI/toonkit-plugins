# Changelog

## 0.5.0 — Unreleased

- The Previz skill requires individually listed scene editing tools. It checks that the tools needed for a request are available before changing the scene, takes action names and arguments from each tool's schema or `toonkit_previz_get_reference`, and follows the server's Previz guide as the authority.
- Live check (2026-12-08, macOS, Claude Code, production MCP, one open editor tab, no paid tools): create a scene, place a stand-in character and a camera, frame a full shot, add a 72-frame cut, describe the shot, capture three frames and export the cut to a 1920×1080 MP4. Every request applied on the first send; the credit balance did not change. The skill's routing in a fresh session, the reviewer connection and other hosts remain unverified.

## 0.4.0 — 2026-12-02

- **Breaking:** the `3dref` skill is removed with its compiler, runtime/relay,
  journal, engine profile, motion bake, browser export and Claude Code spool hook.
  A server with Previz enabled no longer offers the `toonkit_canvas_reference3d_*`
  tools it drove; canvas 3D Reference nodes are edited by a person in their editor.
  Earlier compiled runs are not migrated.
- New shared skill `previz` for Previz 3D scenes (previz, 프리비즈, 3D scene) over the
  `toonkit_previz_*` tools: read the server guide once per session, reuse describe
  results while `coreVersion` is unchanged, place props with `asset.place`, wait on
  `toonkit_previz_get_mutation` without resending while no editor tab is attached,
  and report scenes and cut exports. It carries no copy of server limits or prices,
  and no scripts or hooks.
- Money: Previz editing, capture and export are free; 3D generation, rigging and
  video-to-motion capture spend credits. The skill decides from each tool's live
  description, quotes first, starts only after confirmation and reuses the
  idempotency key to recover. The project manager no longer says previz is
  credit-free across the board.
- `toonkit-project-manager` routes previz/3D scene requests to the new skill; its
  delivery and SSOT notes follow the Previz editor-tab model.
- Validation: the compiler, bridge and export suites are removed; `validation/run.py`
  checks syntax, links and the previz frontmatter and runs the motion-MV suite. It no
  longer takes `--cache`/`--fetch`, and CI no longer installs `three`.
- Live check (macOS, Claude Code, development MCP with Previz enabled, one open
  editor tab): a new scene, a walk-toward-camera cut framed FS → MS and a
  low-angle 90° orbit cut, read back with `camera.describeShot` and frame
  captures, then both cuts exported (1280×720, 24 fps, 144 and 96 frames,
  decoded). A batch queued with no tab stayed `PENDING` and was processed once the
  tab opened, without resending (it was rejected: one argument did not match the
  schema, and the whole batch failed with its `commandIndex`); resending with the
  same key returned the same `seq` (`replayed`). 3D generation was quoted only (no
  charge). Production MCP and the skill's routing in a fresh session are
  unverified.
- Release: `scripts/release.py build --target openai` builds the OpenAI directory
  submission ZIP (plugin contents at the root, `mcpServers: "./.mcp.json"`, listing
  icon and URLs of the approved 0.3.0 listing). The Codex subtitle is now
  "MCP toolkit for AI animation" (30-character directory limit), the category is
  Creativity, and the descriptions state the main purpose: AI animation production.
- CI runs Ubuntu on `ubuntu-24.04`: `ubuntu-latest` (26.04) no longer provides
  Python 3.9.

## 0.3.0 — 2026-09-30

- New shared skill `toonkit-motion-mv`: 2D anime motion-graphics videos in which
  typography and shapes lead and ToonKit characters perform inside them. It runs
  only on explicit invocation, an explicit request for a Toonkit 2D anime
  motion-graphics video, or a hand-over from `toonkit-project-manager`. Beat grid → `PLAN.json` shot plan
  (types T/C/M/P/X) → chroma reference sheet → pose stills and short plates →
  analysis, keying and retiming → HyperFrames + GSAP composition → local MP4.
- Production rules: every character reference image is generated on a flat
  chroma background; fast or impact beats are pose cuts, smooth acting is a video
  plate; plates default to the 2D cel-anime Seedance variant with an anti-smear
  prompt block; no 1080p generation by default (720p plates, optional 480p preview).
- `mvkit.mjs` (Node 20+, ffmpeg; no npm dependencies): `analyze` (spans, holds,
  interior sharpness, smear cover windows, events, flat-chroma check), `key`
  (green/blue/magenta auto mode, border-sampled background, despill, matte
  anti-aliasing, directional rim, sharpness-adaptive outline stroke, optional
  neutral shadow, nearest-frame retime, VP9 alpha output), `contact`, `beatgrid`,
  `plan-check`, `lint` (motion tokens, determinism), `scaffold` (pinned
  HyperFrames/GSAP project), `font` (vendored Google Fonts), `bitrate`.
- `motionkit.js`: `enter`/`move`/`exit`/`slam` motion tokens and seek-safe
  primitives for kinetic type, shape reveals, flashes, smear covers, pose cuts,
  per-depth virtual camera, line boil and finite ambient loops.
- `shotkit.mjs` + `shotkit-runtime.js`: data-driven shot engine. One `shots.json`
  (config, palette, plates, shot list in beats) builds `index.html` and
  `PLAN.json` from the same source. It provides 11 shot kinds (logo, letters,
  names, cuts, alternating poses, plate masks, split panels, kaleido, duo, pose, finale),
  6 backgrounds, 6 camera modes, 8 kinetic-type primitives, automatic smear
  covers and cycle-phase media snapping.
- mvkit adds `grid` (beat phase from audio onsets), `snap` (lyric times to vocal
  onsets and beats), `cycle` (cyclic plate motion to a speed-limited retime map),
  `transcript` (whisper output) and `review` (runtime validation, then snapshot
  contact sheets at frame 0, every shot midpoint and the last frame).
- Execution budgets in the skill: no draft renders, one snapshot review pass,
  one final render; batched polling, downloads, keying and gates.
- Live end-to-end (macOS, Claude Code, production MCP): a 74 s, 34-shot, 165 BPM
  2D anime motion-graphics video set to music, with three original characters, built within 15 images and 20
  video seconds (870 credits). All three plates measured zero smear frames. The
  1080p composite renders in about 2 min. shotkit reproduces the composite
  from its `shots.json`.
- `toonkit-project-manager` hands explicit 2D anime motion-graphics requests to the new skill;
  its own behavior is unchanged. 3dref, the bridge, MCP/authentication and
  marketplace configuration are unchanged.
- Validation: a new offline suite (`validation/tests/test_motion_mv.mjs`) runs in
  `validation/run.py`; CI installs ffmpeg for it.

## 0.2.3 — 2026-09-29

- Claude Code portable relay: `direct.py step --spool` parks every MCP request
  and the 3dref skill's own hook (skill frontmatter, registered only when the
  skill is invoked) substitutes it and saves the result, so the model no longer
  retypes requests or responses. Results beyond the host output limit and
  structured tool errors are captured; transport failures are retried unchanged.
- The hook runs only for the eight credit-free relay tools, refuses stubs on any
  other tool, respects normal permission rules and starts Python only while a
  spooled request is pending. Stub fields are invalid on the server, so a stub
  sent without the hook is rejected without mutation. Skill hooks apply to the
  main conversation only; subagents use the plain relay.
- `accept` wraps a bare result object and rejects malformed envelopes before
  journaling, so a mistyped response can no longer block a run.
- Spec conventions and compiled examples for the production input; clearer
  capacity, swept-marker, feet-penetration and framing-band diagnostics; a
  `timewarp.py` output-to-action time helper. Passing compiled bundles are
  byte-identical to 0.2.2.
- Portable relay instructions: confirm browser control and sign-in before
  creating a canvas, sleep and rerun on `wait`, keep one MCP connection per run.
- Release tests feed child stdin from files; `spawnSync` input occasionally never
  reached EOF and hung the portable relay test (also reproducible on 0.2.2).
- Codex, the retained runtime, the shared bridge, MCP/authentication and
  marketplace configuration are unchanged. Codex loads the skill unchanged and
  ignores the Claude-only `hooks` frontmatter key.

Runs compiled with 0.2.2 continue with this version: the bundle, journal and
bridge formats are unchanged. No account migration is required; start a new
Claude Code session after updating so the skill hook is loaded.

## 0.2.2 — 2026-09-24

- Make the existing AI plan report explicit before paid generation even without
  a planning request: asset purposes/counts, exact models/settings and selection
  reasons, reference dependencies, quote inputs and cost status.
- Distinguish exact live quotes from provisional downstream costs. Preserve
  user choices and prior approvals; honor plan-only and approval checkpoints.
- Align image-route guidance: compare suitable ToonXL-to-GPT and direct GPT
  routes, show existing ToonXL samples, and avoid unrequested concept/sheet passes.
  Missing samples or later quotes affect only their dependent work.
- Scope reports to the request and reassess only changed assets. No changes to
  3dref, MCP/authentication, marketplaces, tool contracts or runtime code.

## 0.2.1 — 2026-09-24

- Restore the native MCP route for simple presets, existing-scene edits, catalog
  geometry/animals and existing uploaded assets. Compiler scope no longer limits
  the plugin; basic operations do not require Node/three/FBX setup.
- Treat renderer bundle filenames as maintenance provenance, not an execution
  gate. Preserve calibrated pivots, wall-roll, finite contact and shared slowmo.
- Recover Export readiness failures with durable confirmed-no-click evidence,
  while retaining duplicate-click protection for uncertain outcomes. Add a
  launcher/browser integration test for the complete recovery flow.
- Revalidate saved state on resume and check revision before browser handoff;
  compare primitive identity and exposed timing, and report missing readback.
- Count body animation when detecting holds; default hold observations are
  advisory and explicit shot limits remain enforced. Check camera movement
  segments for proxy collisions.
- Preserve AI production guidance, OAuth/MCP configuration, marketplace paths
  and host invocation conventions. Both host manifests carry the patch version.

Existing compiled runs retain their original runtime for recovery; start new
production with this version. No account migration is required.

## 0.2.0 — 2026-09-24

- Replace the one-actor compiler with `3dref-production-v2` and a single
  `3dref-run-v4` bridge for capacity-bound actor counts and existing/new canvases.
- Build only shot-relevant proxies. Resolve actual primitive pivots and finite
  support faces; validate full actor timelines, transfer/flight intent, wall-roll
  orientation, retimed source/root motion, framing, holds and collisions.
- Validate reduced keys against the profiled renderer; share pinned source bakes,
  compact diagnostics and dependency caches instead of model-written frame arrays.
- Preserve request journals, revision barriers, recovery, complete saved readback
  and one Export ticket. Match the source-linked output and decoded metadata;
  exclude the 3D node preview. Native Claude browser handoff uses the same bridge.
- Route deterministic previz without AI guides/quotes; preserve paid AI guidance,
  explicit invocation policy, MCP endpoint and both marketplace identities.
- Add reusable offline tests outside the installed skills, synchronized manifest
  versions, release checks, CI and reproducible archives with SHA256 manifests.

Migration: v1 input and old compiled runs are not converted in place. Complete or
recover an old run with its original plugin version. Use a new run directory and
v2 spec for 0.2.0; existing canvas nodes are preserved. The pre-1.0 minor bump marks
this incompatible input/runtime change. No plugin installation or account migration
is performed by repository scripts.

## 0.1.0 — Initial repository baseline

- `toonkit-project-manager` skill for planning, credit gates, AI generation and canvas delivery,
  replacing the initial `toonkit-generation` skill. Bundled guidance carries judgment rules only;
  model specs, prices and styles are read live.
- `3dref` skill for deterministic 3D previz, with a Codex runtime and a step-helper route
  (`scripts/direct.py`) for Claude Code.
- Production MCP endpoint without a fixed OAuth client ID; clients identify themselves via CIMD.
- Local marketplace catalogs for both clients.
- English-first README with a separate Korean translation.
- MIT license for the plugin package.
