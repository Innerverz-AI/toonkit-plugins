# Development and releases

Both marketplaces install `plugins/toonkit`. Edit the skills there once; do not
create Codex/Claude copies. The two host manifests carry the same release version
and production MCP endpoint. Preserve their host-specific presentation fields.

## Validate a change

Requirements: Python 3.9+, Node 20+ and ffmpeg with libvpx-vp9. No account or AI
credits are required for these offline tests. Choose a writable work directory
outside the plugin:

```sh
python3 -B scripts/release.py check
python3 -B validation/run.py --work /tmp/toonkit-validation
python3 -B validation/tests/test_release.py
```

[Validation details](validation/README.md) describe what the offline suite covers. These tests are release work, not additional
steps in each user's skill execution. Never commit logs, customer canvas IDs,
Previz scene links, credentials, short-lived media URLs or `node_modules`.

If installed, run host validators without installing the plugin:

```sh
claude plugin validate plugins/toonkit
claude plugin validate .
```

Also run Codex's `plugin-creator/scripts/validate_plugin.py` and
`skill-creator/scripts/quick_validate.py` from the skill installations on that
development host. Any finding is a failure. They are optional developer tools, not dependencies of this
repository or the installed plugin. CI uses the packaged checks and tests.

## Version and prepare

1. Work on a review branch. Update both `plugins/toonkit/.codex-plugin/plugin.json`
   and `plugins/toonkit/.claude-plugin/plugin.json` to the same SemVer. Add its
   CHANGELOG entry and update both README languages when behavior changes.
   Do not add versions to the marketplace entries or local `+codex` cachebusters.
2. Before 1.0, increment minor for an incompatible spec/runtime or feature release;
   increment patch for compatible fixes.
3. Run the checks above. For previz skill changes, additionally run a short live
   scenario against a Previz-enabled MCP (scene, camera, cut export; paid steps
   only up to the quote). Record the tested host and limits in the review; do not
   treat offline checks as live browser/OAuth evidence.
4. Build without installing or publishing:

   ```sh
   python3 -B scripts/release.py build --out /tmp/toonkit-release
   ```

   This produces a deterministic marketplace-source ZIP and `SHA256SUMS`. The
   ZIP retains both catalogs, the shared plugin, license/docs and development
   validation source. `RELEASE-MANIFEST.json` hashes every other archived file.
   Only `plugins/toonkit` is installed by either marketplace; tests remain outside.
   Extract it and run `validation/run.py --plugin-root <extracted>/plugins/toonkit`
   to validate the exact packaged runtime. No user's earlier run is needed.

   For the OpenAI public directory, build the submission ZIP and upload only it
   to the portal (review cases and form values: `docs/openai-submission.md`):

   ```sh
   python3 -B scripts/release.py build --target openai --out /tmp/toonkit-release
   ```

   It holds the plugin contents at the ZIP root (`.codex-plugin/plugin.json`,
   `.mcp.json`, `assets/logo.png`, `skills/`) with the approved listing's app id,
   contact and policy URLs, writes `SHA256SUMS-openai` and rejects listing fields
   over the directory limits.
5. Review the diff, validation result and live limitations before merging to the
   marketplace's default branch. Default-branch content is distribution content;
   CI by itself does not protect it before a direct push. Configure required PR
   checks in GitHub if the team wants that enforcement. This repository does not
   change those remote settings automatically.
6. Once the reviewed commit is on the default branch, create its matching annotated
   tag (`v` plus manifest version) and publish the tag using the team's release
   process. `scripts/release.py check --tag <tag>` rejects a mismatch. Tag CI
   validates and uploads the archive/checksums as workflow artifacts; it does not
   auto-create a GitHub Release or install a plugin. Attach those artifacts to a
   GitHub Release only after the checks and intended live review pass.

Scripts never push, tag, install, authorize accounts or publish. Plugin update
behavior depends on the client; a source push is not proof that users have updated.
Keep explicit versions synchronized because Claude uses them for update detection
([Claude version management](https://code.claude.com/docs/en/plugins-reference#version-management)).

## Host boundaries

Both hosts use the same `toonkit_previz_*` MCP tools; the previz skill carries no
scripts or hooks. Edits and renders run in the user's open Previz editor tab, so
neither host drives the browser for scene authoring. A manifest validation pass
does not prove fresh installation, OAuth, actual editor operation or rendered
artistic quality.
