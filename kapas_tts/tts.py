"""Kapas TTS Python API — MIT core, offline ONNX teacher inference."""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import onnxruntime as ort
import soundfile as sf

from .g2p import G2P
from .presets import shape

DEFAULT_REPO = "Suarify/kapas-katijah-0.1"
HF_BASE = "https://huggingface.co/{repo}/resolve/main/"
REQUIRED = ("manifest.json", "teacher.onnx", "piper-phoneme-config.json")
BACKEND = "mit-teacher-onnx"


@dataclass
class AudioResult:
    samples: object
    sample_rate: int
    phoneme_count: int
    preset: str

    def save(self, path):
        sf.write(str(path), self.samples, self.sample_rate)
        return Path(path)

    def __len__(self):
        return len(self.samples)


def _download(repo: str, cache_dir: Path) -> Path:
    folder = Path(cache_dir) / repo.replace("/", "__")
    folder.mkdir(parents=True, exist_ok=True)
    base = HF_BASE.format(repo=repo)
    for name in REQUIRED:
        target = folder / name
        if target.exists() and target.stat().st_size > 0:
            continue
        with urllib.request.urlopen(base + name, timeout=120) as r, open(target, "wb") as f:
            f.write(r.read())
    return folder




def split_streaming_text(text: str, max_chars: int = 220) -> list[str]:
    """Split text into sentence/comma chunks for streaming synthesis."""
    parts: list[str] = []
    buf = ""
    import re

    for chunk in re.split(r"(?<=[.!?…])\s+|\n+", text):
        chunk = chunk.strip()
        if not chunk:
            continue
        if (buf + " " + chunk).strip().__len__() > max_chars and buf:
            parts.append(buf)
            buf = chunk
        else:
            buf = (buf + " " + chunk).strip()
    if buf:
        parts.append(buf)

    out: list[str] = []
    for part in parts:
        if len(part) <= max_chars:
            out.append(part)
            continue
        sub = re.split(r"[,;]\s*", part)
        b = ""
        for s in sub:
            if (b + ", " + s).strip().__len__() > max(80, max_chars - 60) and b:
                out.append(b)
                b = s
            else:
                b = (b + ", " + s).strip()
        if b:
            out.append(b)
    return out or [text.strip()]


class KapasTTS:
    """MIT Python wrapper around the MIT Kapas/Piper ONNX teacher."""

    def __init__(self, folder: Path, config: dict, manifest: dict, session: ort.InferenceSession):
        self.cache_dir = Path(folder)
        self.config = config
        self.manifest = manifest
        self.session = session
        self.g2p = G2P(config["phoneme_id_map"])
        self.sample_rate = int(config["audio"]["sample_rate"])
        self.backend = BACKEND
        self.parameters = manifest.get("total_parameters")
        self.scales = np.asarray(
            [
                config["inference"]["noise_scale"],
                config["inference"]["length_scale"],
                config["inference"]["noise_w"],
            ],
            dtype=np.float32,
        )

    @classmethod
    def from_pretrained(cls, repo: str = DEFAULT_REPO, cache_dir: str | None = None, device: str = "cpu"):
        cache_dir = Path(cache_dir or os.path.expanduser("~/.cache/kapas-tts"))
        folder = _download(repo, cache_dir)
        config = json.loads((folder / "piper-phoneme-config.json").read_text(encoding="utf-8"))
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        opts.log_severity_level = 3
        session = ort.InferenceSession(str(folder / "teacher.onnx"), opts, providers=["CPUExecutionProvider"])
        return cls(folder, config, manifest, session)

    def synthesize(
        self,
        text: str,
        preset: str = "katijah",
        stream: bool = False,
        max_chunk_length: int = 220,
    ):
        """Return AudioResult, or if stream=True a generator of AudioResult chunks."""
        if stream:
            return self.stream(text, preset=preset, max_chunk_length=max_chunk_length)
        return self._synthesize(text, preset=preset)

    def stream(self, text: str, preset: str = "katijah", max_chunk_length: int = 220):
        """Yield AudioResult chunks from sentence/comma splits."""
        for chunk in split_streaming_text(text, max_chunk_length):
            yield self._synthesize(chunk, preset=preset)

    def _synthesize(self, text: str, preset: str = "katijah") -> AudioResult:
        if not text or not text.strip():
            raise ValueError("KapasTTS.synthesize: empty text")
        phonemes = self.g2p.phonemize(text.strip())
        if not any(c.isalpha() for c in phonemes):
            raise ValueError("KapasTTS.synthesize: no speakable letters in text")
        ids = self.g2p.to_ids(phonemes)
        audio = self.session.run(
            None,
            {
                "input": np.asarray([ids], dtype=np.int64),
                "input_lengths": np.asarray([len(ids)], dtype=np.int64),
                "scales": self.scales,
            },
        )[0]
        samples = np.asarray(audio, dtype=np.float32).reshape(-1)
        samples = shape(samples, self.sample_rate, preset)
        return AudioResult(samples, self.sample_rate, max(0, len(ids) - 2), preset)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kapas-tts", description="Synthesize Malay text with Kapas TTS (MIT core)")
    parser.add_argument("text", help="Malay text to speak")
    parser.add_argument("-o", "--output", default="suara.wav", help="Output WAV path")
    parser.add_argument("--preset", default="katijah", choices=["katijah", "kamarul", "aina", "hakim", "manja", "radio"])
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--cache-dir", default=None)
    args = parser.parse_args(argv)
    tts = KapasTTS.from_pretrained(args.repo, args.cache_dir)
    result = tts.synthesize(args.text, preset=args.preset)
    result.save(args.output)
    print(f"wrote {args.output} ({len(result.samples)/result.sample_rate:.1f}s, {result.phoneme_count} phonemes)")
    return 0
