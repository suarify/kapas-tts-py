"""Kapas TTS Python API — offline Malay speech from a 513k-param model."""
import argparse
import importlib.util
import json
import os
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

DEFAULT_REPO = "Suarify/kapas-katijah-0.1"
HF_BASE = "https://huggingface.co/{repo}/resolve/main/"
REQUIRED = ["manifest.json", "weights.bin", "piper-phoneme-config.json", "ms_dict", "ms", "teacher.onnx"]


@dataclass
class AudioResult:
    samples: object
    sample_rate: int
    phoneme_count: int
    preset: str

    def save(self, path):
        import soundfile as sf
        sf.write(str(path), self.samples, self.sample_rate)
        return Path(path)

    def __len__(self):
        return len(self.samples)


def _require(module, hint):
    try:
        return __import__(module)
    except ImportError as exc:
        raise ImportError(
            f"kapas-tts needs '{module}' for {hint}. "
            f"Install with: pip install {module}"
        ) from exc


def _download(repo, cache_dir):
    folder = Path(cache_dir) / repo.replace("/", "__")
    folder.mkdir(parents=True, exist_ok=True)
    base = HF_BASE.format(repo=repo)
    for name in REQUIRED:
        target = folder / name
        if target.exists() and target.stat().st_size > 0:
            continue
        url = base + name
        with urllib.request.urlopen(url, timeout=120) as r, open(target, "wb") as f:
            f.write(r.read())
    return folder


def _rebuild_checkpoints(folder):
    torch = _require("torch", "model loading")
    np = _require("numpy", "model loading")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    weights_file = manifest.get("weights_file", "weights.bin")
    blob = (folder / weights_file).read_bytes()
    paths = {}
    for name in ("duration", "acoustic", "decoder"):
        comp = manifest["components"][name]
        state = {}
        for t in comp["tensors"]:
            raw = blob[t["offset_bytes"]:t["offset_bytes"] + t["nbytes"]]
            shape = tuple(t["shape"])
            dtype = t["dtype"]
            if dtype == "float16":
                arr = np.frombuffer(raw, dtype=np.float16).reshape(shape).astype(np.float32)
            elif dtype == "float32":
                arr = np.frombuffer(raw, dtype=np.float32).reshape(shape)
            elif dtype == "int8":
                scale = float(t.get("scale", 1.0))
                arr = np.frombuffer(raw, dtype=np.int8).reshape(shape).astype(np.float32) * scale
            elif dtype == "int32":
                arr = np.frombuffer(raw, dtype=np.int32).reshape(shape).astype(np.float32)
            elif dtype == "int64":
                arr = np.frombuffer(raw, dtype=np.int64).reshape(shape).astype(np.float32)
            else:
                raise ValueError(f"unsupported tensor dtype {dtype!r} for {t['name']}")
            state[t["name"]] = torch.from_numpy(np.ascontiguousarray(arr.astype(np.float32)))
        p = folder / f"ckpt_{name}.pt"
        torch.save({"model_state_dict": state, "config": comp["config"]}, p)
        paths[name] = p
    return paths, manifest


def _make_dashboard(folder, paths, device):
    tools = Path(__file__).parent / "vendor" / "tools"
    sys.path.insert(0, str(tools))
    sys.path.insert(0, str(Path(__file__).parent / "vendor"))
    spec = importlib.util.spec_from_file_location(
        "kapas_vendor_dashboard", tools / "serve_roota_arbitrary_tts_dashboard.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["kapas_vendor_dashboard"] = mod
    spec.loader.exec_module(mod)
    args = SimpleNamespace(
        host="0.0.0.0", port=7860,
        acoustic_checkpoint=paths["acoustic"],
        decoder=folder / "decoder.onnx", decoder_backend="student",
        decoder_student_checkpoint=paths["decoder"],
        audio_enhancer_checkpoint=None, postprocess_gain=1.0, postprocess_filter="none",
        duration_checkpoint=paths["duration"],
        duration_source="student", duration_length_scale=1.0,
        piper_model=folder / "teacher.onnx",
        piper_config=folder / "piper-phoneme-config.json",
        out_dir=folder / "render", device=device,
        noise_scale=0.0, length_scale=1.0, noise_w=0.0, sentence_silence=0.12,
        sibilant_inject_beta=0.0, sibilant_calib=None, text_chunking="none",
        dashboard_title="Kapas", dashboard_subtitle="", default_text="",
    )
    return mod.DashboardState(args)


class KapasTTS:
    def __init__(self, dashboard, cache_dir):
        self._dashboard = dashboard
        self.cache_dir = Path(cache_dir)

    @classmethod
    def from_pretrained(cls, repo=DEFAULT_REPO, cache_dir=None, device="cpu"):
        cache_dir = Path(cache_dir or os.path.expanduser("~/.cache/kapas-tts"))
        folder = _download(repo, cache_dir)
        paths, manifest = _rebuild_checkpoints(folder)
        dashboard = _make_dashboard(folder, paths, device)
        obj = cls(dashboard, folder)
        obj.parameters = manifest.get("total_parameters")
        return obj

    def synthesize(self, text, preset="katijah"):
        if not text or not text.strip():
            raise ValueError("KapasTTS.synthesize: empty text")
        sf = _require("soundfile", "reading generated audio")
        np = _require("numpy", "voice styling")
        res = self._dashboard.synthesize(text.strip())
        wav = self._dashboard.audio_dir / res["student_audio"].split("/")[-1]
        samples, sr = sf.read(str(wav), dtype="float32")
        from .presets import shape
        samples = shape(np.asarray(samples), sr, preset)
        phoneme_count = sum(
            int(c.get("phoneme_id_count", c.get("phoneme_count", 0)))
            for c in res.get("chunks", [])
        ) or len(text)
        return AudioResult(samples, sr, phoneme_count, preset)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kapas-tts", description="Synthesize Malay text with Kapas TTS")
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
