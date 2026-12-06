# Third-party notices

This package is MIT-licensed.

## Kapas code

The Python code in `kapas_tts/` is MIT-licensed. It does not include GPL vendored tooling or the `piper-tts` dependency.

## Model weights and config

Kapas model weights are MIT, from the Suarify Kapas Hugging Face model cards. The Piper-derived phoneme config is MIT.

## Permissive dependencies

- `onnxruntime`: MIT
- `numpy`: BSD-3-Clause / 0BSD / MIT / Zlib / CC0-1.0
- `soundfile`: BSD-3-Clause

These dependencies are not MIT themselves, but are permissive and MIT-compatible. Their own notices remain in their distributions.

## Backend note

This package runs the MIT Piper-derived `teacher.onnx` through ONNX Runtime with a clean-room Malay G2P. It does not use `piper-tts`, espeak-ng, or GPL vendored code.
