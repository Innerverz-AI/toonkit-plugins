# Release validation

These tests are engineering evidence, not dependencies or inputs for normal skill execution. No live MCP/browser changes or AI spending occur.

Prerequisites: Python 3.9+, Node 20+, ffmpeg with libvpx-vp9.

```
python3 -B validation/run.py --work <new-validation-work>
```

The runner checks packaged Python/JavaScript syntax, skill document links and the previz skill frontmatter (name, no hooks), then runs the motion-MV toolkit suite (`tests/test_motion_mv.mjs`). Logs and the result JSON go only into the supplied work directory.

The previz skill has no local code: its behavior is exercised only by a live scenario against a Previz-enabled MCP and an open editor tab. Offline checks do not replace that.

`tests/test_release.py` checks synchronized packaging, relocation, hash integrity
and deterministic archives. Tests are not part of the installed skill.

The runner accepts `--plugin-root <extracted>/plugins/toonkit` to test a packaged
plugin in isolation. CI targets Python 3.9 / Node 20 on Ubuntu and macOS; passing
a local run does not mean the remote CI matrix has already run.

Release steps and host-specific checks: [CONTRIBUTING](../CONTRIBUTING.md).
