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

MIT - see [LICENSE](./LICENSE) and [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).

## Quality + speed

No published Kapas Python **CER**, **WER**, **UTMOS**, `RTF`, or apples-to-apples speed table against other TTS is included; those are **not measured here**. `UTMOS` is a naturalness score, not CER/WER. This Python package uses MIT `teacher.onnx`, not necessarily the same tiny JS `weights.q8h.bin` runtime; sound and speed can differ. `CER`, `WER`, `UTMOS`, `RTF`, total synthesis, `TTFA`, model size, RAM, kWh, and hardware must be measured on the same Malay test set, reference transcript, voice, sample rate, hardware, warmup, and baseline before claiming quality or speed wins; no `CER=0`, `WER=0`, `UTMOS`, zero-kWh, or equal-quality claim. Chunked streaming reduces time-to-first-partial; total synthesis still scales with text length.

## Sample audio

Generated with the MIT Python core; no cloud inference claim.

<img src="https://raw.githubusercontent.com/suarify/kapas-tts-py/main/assets/avatar.png" alt="Kapas TTS avatar" width="120" />

- `Selamat pagi, apa khabar?` `selamat-pagi.wav`: <audio controls src="https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/selamat-pagi.wav"></audio> [download selamat-pagi.wav](https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/selamat-pagi.wav)
- `Assalamualaikum, selamat datang ke Kapas TTS.` `assalamualaikum.wav`: <audio controls src="https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/assalamualaikum.wav"></audio> [download assalamualaikum.wav](https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/assalamualaikum.wav)
- `Saya suka nasi lemak.` `nasi-lemak.wav`: <audio controls src="https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/nasi-lemak.wav"></audio> [download nasi-lemak.wav](https://raw.githubusercontent.com/suarify/kapas-tts-py/main/samples/nasi-lemak.wav)

All sample files: [samples/](https://github.com/suarify/kapas-tts-py/tree/main/samples)


## Keywords

keyword, keywords, 	ag, 	ags, label, description, github-topic, 	opic, discoverability, kapas, kapas-tts, kapas-tts-py, kapas-tts-js, kapasTTS, kapas-g2p, kapas-voice, suarify, malay-tts, malay, malay-only, ahasa-melayu, malay-language, 	ext-to-speech, speech-synthesis, 	ts, 	iny-tts, ultralight, low-power, on-device, offline, 
o-cloud, edge-ai, python, cli, onnx, onnx-runtime, 	eacher-onnx, clean-room, malay-g2p, 
o-piper-tts, 
o-gpl, mit, mit-license, open-source, streaming, chunked-streaming, katijah, kamarul, ina, hakim, manja, 
adio, sample-audio, sample-wav, 
asi-lemak, ssalamualaikum, 
ot-certified, 
o-speed-claim, 
o-cer-wer-claim, 
o-utmos-claim.
