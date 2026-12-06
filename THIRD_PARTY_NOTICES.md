# Third-party notices

This package vendors TTS tooling from `the upstream TTS runtime`
under `kapas_tts/vendor/tools/`. That tooling is licensed **GPL-3.0-or-later**;
the corresponding license text is included as `LICENSE`.

The Kapas model weights, released by Suarify, are **MIT** licensed (derived from
an MIT-licensed Piper voice). The runtime's inference kernel is MIT; see
`LICENSE.MIT`.

Because this Python package vendors GPL-3.0 tooling, the package itself is
licensed GPL-3.0-or-later. The full source of the vendored tooling is
reproduced in this distribution.

No model weights are bundled in the wheel — they are downloaded from Hugging Face
on first use and cached locally.
