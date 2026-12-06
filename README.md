# kapas-tts

Tiny Bahasa Melayu text-to-speech in Python. One trained 513k-parameter model,
six voice styles, fully offline after the first model download.

## Install

Install from GitHub:

```sh
pip install git+https://github.com/suarify/kapas-tts-py.git
```

Or from a local wheel:

```sh
pip install dist/kapas_tts-0.1.0-py3-none-any.whl
```

## Usage

```python
from kapas_tts import KapasTTS

tts = KapasTTS.from_pretrained("Suarify/kapas-katijah-0.1")
r = tts.synthesize("Selamat pagi, apa khabar?", preset="kamarul")
r.save("suara.wav")
```

### Voice styles
`katijah` (original), `kamarul` (deeper), `aina` (brighter), `hakim` (darker),
`manja` (playful), `radio` (band-limited).

### CLI
```sh
kapas-tts "Apa khabar?" --preset kamarul -o suara.wav
```

## Model files
Downloaded from Hugging Face and cached in `~/.cache/kapas-tts/` on first use.
No weights are bundled in the Python wheel.

## License
GPL-3.0-or-later — this package vendors GPL-3.0 TTS tooling. See
[THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md). Model weights are MIT.
