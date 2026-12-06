"""Small clean-room Malay grapheme-to-phoneme front end for Kapas TTS.

MIT-licensed. Uses only the MIT Piper phoneme-id map from the model card;
no espeak-ng or piper-tts runtime is used.
"""

from __future__ import annotations

import re
import unicodedata

TOKEN_RE = re.compile(r"[A-Za-zé]+|[.,!?;:'’\-]|\s+")

DIGRAPHS = {
    "ng": "ŋ",
    "ny": "ɲ",
    "sy": "ʃ",
    "sh": "ʃ",
    "kh": "x",
    "gh": "ɣ",
    "ch": "c",
}

SINGLE = {
    "a": "a", "b": "b", "c": "c", "d": "d", "e": "e", "f": "f", "g": "ɡ",
    "h": "h", "i": "i", "j": "j", "k": "k", "l": "l", "m": "m", "n": "n",
    "o": "o", "p": "p", "q": "k", "r": "r", "s": "s", "t": "t", "u": "u",
    "v": "v", "w": "w", "x": "x", "y": "j", "z": "z", "é": "e",
}


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")


class G2P:
    """Convert Malay text to Piper-compatible phoneme symbols and ids."""

    def __init__(self, phoneme_id_map: dict[str, list[int]]):
        self.id_map = {k: v[0] for k, v in phoneme_id_map.items() if v}

    def graphemes(self, word: str) -> str:
        w = strip_accents(word).lower().replace("’", "'")
        out = []
        i = 0
        while i < len(w):
            two = w[i:i + 2]
            if two in DIGRAPHS:
                out.append(DIGRAPHS[two])
                i += 2
                continue
            ch = w[i]
            ph = SINGLE.get(ch)
            if ph:
                if ch == "e" and i == len(w) - 1:
                    ph = "ə"
                out.append(ph)
            i += 1
        return "".join(out)

    def phonemize(self, text: str) -> str:
        out = []
        for tok in TOKEN_RE.findall(text):
            if tok.isspace():
                out.append(" ")
            elif tok in ".,!?;:'-":
                out.append({"’": "'"}.get(tok, tok))
            else:
                ph = self.graphemes(tok)
                if ph:
                    out.append(ph)
        return "".join(out).strip()

    def to_ids(self, phonemes: str) -> list[int]:
        ids = [self.id_map["^"]]
        for ch in phonemes:
            if ch in self.id_map:
                ids.append(self.id_map[ch])
        ids.append(self.id_map["$"])
        return ids
