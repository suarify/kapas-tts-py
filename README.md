# kapas-tts

Tiny Bahasa Melayu text-to-speech in Python. MIT clean-room Python code; no GPL vendored tooling, no `piper-tts`, no espeak-ng.

## Install

```sh
pip install git+https://github.com/suarify/kapas-tts-py.git@main
```

## Usage

```python
from kapas_tts import KapasTTS

tts = KapasTTS.from_pretrained("Suarify/kapas-katijah-0.1")
r = tts.synthesize("Selamat pagi, apa khabar?", preset="kamarul")
r.save("suara.wav")
```

### Streaming

```python
# streaming flag
for chunk in tts.synthesize(text, preset="kamarul", stream=True, max_chunk_length=220):
    chunk.save("chunk.wav")

# or call stream() directly
for chunk in tts.stream(text, preset="kamarul"):
    ...
```

Chunked streaming starts the first sentence/comma chunk early; each ONNX call is still synchronous per chunk.

### Voice styles
`katijah` (original), `kamarul` (deeper), `aina` (brighter), `hakim` (darker),
`manja` (playful), `radio` (band-limited).

### CLI

```sh
kapas-tts "Apa khabar?" --preset kamarul -o suara.wav
```

## Backend

This MIT package runs the MIT Piper-derived `teacher.onnx` through ONNX Runtime with a clean-room Malay G2P.

## Model files

Downloaded from Hugging Face and cached in `~/.cache/kapas-tts/` on first use.
No weights are bundled in the wheel.

## License

MIT — see [LICENSE](./LICENSE) and [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).

## Samples generated with the MIT Python core

<img src="https://raw.githubusercontent.com/suarify/kapas-tts-py/main/assets/avatar.png" alt="Kapas TTS avatar" width="120" />

- [Selamat pagi, apa khabar?](https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/selamat-pagi.wav)
- [Assalamualaikum, selamat datang ke Kapas TTS.](https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/assalamualaikum.wav)
- [Saya suka nasi lemak.](https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/nasi-lemak.wav)
