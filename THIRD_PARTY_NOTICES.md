# Third-party notices

This document lists exactly which parts of `kapas-tts` are GPL-3.0-or-later and which are not.

## Package-level license

The Python distribution `kapas-tts` is licensed **GPL-3.0-or-later** (`LICENSE`). This is because the package vendors GPL-3.0 code and depends on a GPL-3.0 runtime, as listed below.

## GPL-3.0-or-later components shipped in this package

### 1. Vendored TTS tooling

All files under `kapas_tts/vendor/tools/` are vendored GPL-3.0-or-later tooling:

```text
kapas_tts/vendor/__init__.py
kapas_tts/vendor/tools/build_piper_vits_roota_probe_pack.py
kapas_tts/vendor/tools/mexican_g2p_normalizer.py
kapas_tts/vendor/tools/piper_frontend_workers.py
kapas_tts/vendor/tools/qat_ste.py
kapas_tts/vendor/tools/roota_fsd_blocks.py
kapas_tts/vendor/tools/serve_roota_arbitrary_tts_dashboard.py
kapas_tts/vendor/tools/train_roota_audio_enhancer.py
kapas_tts/vendor/tools/train_roota_piper_decoder_student.py
kapas_tts/vendor/tools/train_roota_piper_duration_student.py
kapas_tts/vendor/tools/train_roota_piper_latent_student.py
```

### 2. Vendored model/runtime namespace

All files under `kapas_tts/vendor/kapas_vendor/` are vendored from the same GPL-3.0-or-later codebase:

```text
kapas_tts/vendor/kapas_vendor/__init__.py
kapas_tts/vendor/kapas_vendor/workspace.py
kapas_tts/vendor/kapas_vendor/models/__init__.py
kapas_tts/vendor/kapas_vendor/models/fsd.py
kapas_tts/vendor/kapas_vendor/models/phaseflow_vocoder.py
kapas_tts/vendor/kapas_vendor/models/pitch_lattice_acoustic.py
kapas_tts/vendor/kapas_vendor/models/pitch_lattice_vocoder.py
kapas_tts/vendor/kapas_vendor/models/pretrained_fargan.py
kapas_tts/vendor/kapas_vendor/models/recurrent_transplant.py
kapas_tts/vendor/kapas_vendor/models/rift_tts.py
kapas_tts/vendor/kapas_vendor/models/sharedtensor_vocoder.py
kapas_tts/vendor/kapas_vendor/models/splitband_trellis.py
kapas_tts/vendor/kapas_vendor/models/trellis_rift.py
kapas_tts/vendor/kapas_vendor/models/widebasis_vocoder.py
```

`pretrained_fargan.py` contains a BSD-3-Clause notice from Amazon; that does not change the GPL-3.0-or-later status of the containing work.

## GPL-3.0-or-later runtime dependency

`piper-tts`, declared in `pyproject.toml` and used by the vendored dashboard/Piper teacher frontend, declares:

```text
piper-tts: GPL-3.0-or-later
```

Its G2P path uses espeak-ng, which is GPL-3.0. This dependency is a second independent reason the Python package cannot be MIT-only while it remains installed.

## NOT GPL in this package

- **Kapas model weights**: MIT. The weights are downloaded from Hugging Face on first use and are not bundled in the wheel.
- `onnxruntime`: MIT
- `onnx`: Apache-2.0
- `numpy`: BSD-3-Clause / 0BSD / MIT / Zlib / CC0-1.0
- `soundfile`: BSD-3-Clause
- `scipy`: BSD-3-Clause; its binary wheel also carries GPL-3.0-or-later WITH GCC Runtime Library Exception for bundled GCC runtime
- `torch`: Apache-2.0 / BSD / MIT mix
- Our own API files in `kapas_tts/` (`tts.py`, `presets.py`, `__init__.py`, `__main__.py`): written for this project, but distributed inside the GPL package as a whole.

## If you want an MIT-only Python package

To make `kapas-tts` MIT-only you must remove or replace all of the following:

1. `kapas_tts/vendor/tools/` and `kapas_tts/vendor/kapas_vendor/`
2. the `piper-tts` dependency and its espeak-ng-based G2P path
3. any code derived from those GPL codebases

Then reimplement the dashboard/frontend and G2P with MIT/Apache-2.0 components and re-audit before changing `pyproject.toml` or `LICENSE`.

Changing only `pyproject.toml`, `LICENSE`, or the license badge would not make the package MIT legally.

This is a factual inventory, not legal advice.
