# Toonkit Plugins

**English** | [한국어](README.ko.md)

Generate images and videos and work with Toonkit canvases from **Codex** or
**Claude Code**. This plugin bundles three shared skills with an authenticated MCP
connection to Toonkit. No local MCP server is required.

Previz work goes through the server's `toonkit_previz_*` tools and the user's open
Previz editor tab. Version 0.5.0 requires the server to list a dedicated tool for each requested edit. See [CHANGELOG](CHANGELOG.md) for the current package version and
[validation](validation/README.md) for measured coverage. Fresh installation and
OAuth in both clients still need live verification.
This repository is not listed in a host-managed official plugin directory.

## Requirements

- A version of Codex or Claude Code with plugin support.
- A Toonkit account with **Allow connected apps** enabled in
  [connection settings](https://toonkit.io/en/settings/connections).
- Available credits for paid generation. You can set spending limits in connection settings.

For `previz` additionally:

- A Toonkit connection with Previz enabled and the Previz permission approved.
- The scene's Previz editor open in a browser tab: edits and renders run there.
- 3D generation, rigging and video-to-motion capture spend credits and appear only
  on connections that offer them.

For `toonkit-motion-mv` additionally:

- ffmpeg with libvpx-vp9 and Node 20+ for the processing toolkit; Node 22+ and npm
  for the HyperFrames renderer, which each project installs with pinned versions
  (network access on first scaffold).

Installing the plugin and authorizing your Toonkit account are separate steps.
Do not put passwords or access tokens in the plugin files.

## Skills

| Skill | Use |
|---|---|
| `toonkit-project-manager` | Activates for Toonkit image, video and voice work. Plans the production, quotes credits before paid work, runs generations and delivers on a canvas. |
| `toonkit-motion-mv` | 2D anime motion-graphics videos made with Toonkit characters, used on explicit request or handed over by the project manager: beat-synced shot plans, chroma-keyed character sheets, pose stills and short cel-anime plates, keying/retiming, and a deterministic HyperFrames + GSAP composite rendered locally to MP4. |
| `previz` | 3D previz (프리비즈, 3D scene): blocks a Toonkit Previz scene with stand-ins, motion, cameras and cuts over MCP, checks frames and exports an MP4 per cut. Paid 3D generation, rigging and motion capture run only after a quote and your confirmation. |

## Install

### Codex

Run in your terminal:

```sh
codex plugin marketplace add Innerverz-AI/toonkit-plugins
codex plugin add toonkit@toonkit
```

Start a new conversation and follow the Toonkit MCP connection's authentication
prompt to sign in and grant permissions in your browser. Use the Toonkit
connection shown by your client; plugin connections may have a namespaced name.
The plugin registers the connection, so a separate `codex mcp add` is not needed.

### Claude Code

Run in your terminal:

```sh
claude plugin marketplace add Innerverz-AI/toonkit-plugins
claude plugin install toonkit@toonkit --scope user
```

Start a new Claude Code session, then open `/mcp`, select the Toonkit connection,
and authenticate in your browser. Sign in to Toonkit if prompted, then approve
the requested permissions.

## Try it

- “Create an image of a rainy Tokyo alley with Toonkit.”
- “Check the image models and options available for this Toonkit canvas.”
- “Estimate the credits needed to turn this image into a video.”
- “Make a 12-second 2D anime motion-graphics intro with my Toonkit character and kinetic typography, cut to 128 BPM.”
- “Make a 6-second 16:9 previz of a character walking toward a slowly pulling-back camera.”

The project-manager skill reads `toonkit_get_generation_guide` from the server
before generating. Model catalogs, prices and detailed generation rules are
maintained by Toonkit; the bundled guidance carries judgment rules only.

Before paid work, it reports the assets/jobs, exact models/settings and reasons,
reference dependencies and credit calculation even when you did not ask for a plan.
Simple requests get a brief report; approved choices are reused. A plan-only request
does not start generation. Costs for future references stay provisional until quoted
with the actual inputs. This is skill guidance, not a server-enforced generation gate.

## Repository layout

```text
.agents/plugins/marketplace.json       Codex marketplace
.claude-plugin/marketplace.json        Claude Code marketplace
plugins/toonkit/
  .codex-plugin/plugin.json            Codex manifest + MCP configuration
  .claude-plugin/plugin.json           Claude Code manifest + MCP configuration
  skills/toonkit-project-manager/      Production planning, cost gates, AI generation
  skills/toonkit-motion-mv/            Motion-graphics MV workflow, spec, mvkit toolkit, motion kit
  skills/previz/                       Previz scene workflow over the toonkit_previz_* tools
validation/                           Development tests; not skill runtime inputs
scripts/release.py                     Version/path checks, reproducible archive, OpenAI submission ZIP
scripts/openai/logo.png                OpenAI directory listing icon (512×512)
docs/openai-submission.md              OpenAI review cases and portal form values
.github/workflows/validate.yml         CI checks and tag-matched artifacts
```

Both clients install the same plugin directory and share the same skills. Each manifest
includes its own `mcpServers` configuration pointing at `https://toonkit.io/mcp`.
Neither sets an OAuth client ID: Toonkit supports
[Client ID Metadata Documents](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization#client-id-metadata-documents)
(CIMD), so Codex and Claude Code identify themselves with their own published
metadata document and no registration step is needed.

The previz skill reads the server's Previz guide once per session and keeps no
copy of its command catalog, limits or prices. Editing, frame capture and cut
export spend no credits. Tools that do (3D generation, rigging, video-to-motion
capture) are quoted first and start only after confirmation, reusing the same
idempotency key to recover a lost response. Canvas 3D Reference nodes are edited
by a person in their editor; a server with Previz enabled offers no tools for them.

If you previously connected with a fixed client ID (`toonkit-codex` or
`toonkit-claude-code`), that connection keeps working. Authenticating through the
plugin creates a separate connection; disconnect the old one in
[connection settings](https://toonkit.io/en/settings/connections) if you no longer need it.

## Verification scope

- Offline checks cover packaging, document links and the previz skill frontmatter.
  The previz skill has no local code.
- Live previz checks (macOS, Claude Code, tools called directly): 0.4.0 on the
  development MCP and 0.5.0 on the production MCP (scene, stand-in, full-shot camera,
  cut, frame capture and cut export); see the CHANGELOG entries. The skill's routing
  in a fresh session, fresh plugin installation/OAuth in both clients, other operating systems and actual paid Previz generation remain
  unverified.

- Motion-MV (0.3.0): offline suite for analysis (spans, smear windows, flat-chroma
  check), keying with despill/alpha, frame-exact retiming, outline stroke, beat phase,
  lyric snapping, cycle retime, shotkit build, plan and motion-token lint. Live check
  (macOS, Claude Code, production MCP): one 74 s 2D anime motion-graphics video end to end. Other hosts
  and operating systems remain unverified.

For development and release commands, see [CONTRIBUTING](CONTRIBUTING.md).
Tests run at development/release time, not on every user's previz request.

## Local development

```sh
git clone https://github.com/Innerverz-AI/toonkit-plugins.git "$HOME/toonkit-plugins"
```

For an initial local marketplace registration, replace `Innerverz-AI/toonkit-plugins`
in the installation command with the absolute local checkout path. Local and
published catalogs share the same marketplace name, so remove the existing
marketplace registration before switching sources.

## License

The plugin files in this repository are distributed under the [MIT License](LICENSE).
The hosted Toonkit service has separate terms and credit charges.

## References

- [Codex plugins](https://developers.openai.com/plugins/build/plugins)
- [Claude Code installation](https://code.claude.com/docs/en/discover-plugins)
- [Claude Code plugin reference](https://code.claude.com/docs/en/plugins-reference)
