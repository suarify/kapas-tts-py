"""Rule-based Malay grapheme-to-phoneme front end for Kapas TTS.

MIT-licensed. Uses only the MIT Piper phoneme-id map from the model card;
no espeak-ng or piper-tts runtime is used.

The voice was trained on Piper-style input, so it needs three things:
  1. a pad id ("_") after every symbol except the last,
  2. stress marks, which fall on the second-last syllable,
  3. Malay values for c, j, e, -ai and -au.

Keep the rules in step with dist/g2p.js in the kapas-tts-js repository.
"""

from __future__ import annotations

import re
import unicodedata

TOKEN_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)*|[.,!?;:\-]|\s+")

CONSONANTS = [
    ("ng", "ŋ"), ("ny", "ɲ"), ("sy", "ç"), ("sh", "ʃ"), ("kh", "x"), ("gh", "ɡ"),
    ("ch", "tʃ"), ("ck", "k"), ("qu", "kw"), ("ph", "f"),
    ("c", "tʃ"), ("j", "dʒ"), ("g", "ɡ"), ("q", "k"), ("x", "ks"), ("y", "j"),
]
PLAIN = set("bdfhklmnprstvwz")
VOWELS = set("aeiou")

# Short function words that do not take a main stress.
UNSTRESSED = {"di", "ke", "dan", "yang", "si", "sang"}
# Words that only take a light stress, with the vowel(s) it falls on.
WEAK = {"untuk": (0,), "atau": (0,), "pada": (0,), "dari": (0,),
        "daripada": (0, 2), "adalah": (1,), "ialah": (1,)}
FINAL_STRESS = {"telah"}
# Prefixes whose "e" is always a weak vowel.
WEAK_PREFIX = re.compile(r"[bkmpst]e")


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")


def _parse(word: str) -> list[dict]:
    """Split a word into consonant strings and vowels."""
    out: list[dict] = []
    i = 0
    while i < len(word):
        ch = word[i]
        nxt = word[i + 1:i + 2]
        prev = word[i - 1] if i else ""
        if ch == "a" and nxt in ("i", "u") and word[i + 2:i + 3] not in VOWELS:
            out.append({"v": "aɪ" if nxt == "i" else "aʊ"})
            i += 2
        elif ch in VOWELS:
            out.append({"v": ch, "before_r": nxt == "r"})
            i += 1
        elif ch == "y" and i > 0 and nxt not in VOWELS and prev not in VOWELS:
            out.append({"v": "i"})
            i += 1
        else:
            for grapheme, phoneme in CONSONANTS:
                if word.startswith(grapheme, i):
                    out.append({"c": phoneme})
                    i += len(grapheme)
                    break
            else:
                if ch in PLAIN:
                    out.append({"c": ch})
                i += 1
            # A doubled letter at the end of a word is one sound ("boss").
            if ch == nxt and i == len(word) - 1:
                i += 1
    return out


class G2P:
    """Convert Malay text to Piper-compatible phoneme symbols and ids."""

    def __init__(self, phoneme_id_map: dict[str, list[int]]):
        self.id_map = {k: v[0] for k, v in phoneme_id_map.items() if v}

    def graphemes(self, raw: str) -> str:
        word = re.sub(r"[^a-z]", "", raw.lower())
        parts = _parse(word)
        vowels = [p for p in parts if "v" in p]
        if vowels:
            main = len(vowels) - 1 if word in FINAL_STRESS else max(0, len(vowels) - 2)
            if word in WEAK:
                for k in WEAK[word]:
                    vowels[k]["mark"] = "ˌ"
            elif word not in UNSTRESSED:
                vowels[main]["mark"] = "ˈ"
                for k in range(main - 2, -1, -2):
                    if not (k == 0 and WEAK_PREFIX.match(word)):
                        vowels[k]["mark"] = "ˌ"
        out = []
        for p in parts:
            if "c" in p:
                out.append(p["c"])
                continue
            v, mark = p["v"], p.get("mark", "")
            if v == "e":
                v = "ɛ" if mark else "ə"
            elif v == "o" and p.get("before_r"):
                v = "ɔ"
            out.append(mark + v)
        return "".join(out)

    def phonemize(self, text: str) -> str:
        out = []
        for tok in TOKEN_RE.findall(strip_accents(text).replace("’", "'").replace("‘", "'")):
            if tok.isspace() or tok == "-":
                out.append(" ")
            elif tok in ".,!?;:":
                out.append(tok)
            else:
                out.append(self.graphemes(tok))
        return re.sub(r" +", " ", "".join(out)).strip()

    def to_ids(self, phonemes: str) -> list[int]:
        symbols = [ch for ch in phonemes if ch in self.id_map]
        if not symbols:
            return []
        pad = self.id_map["_"]
        ids = [self.id_map["^"]]
        for ch in symbols:
            ids += [pad, self.id_map[ch]]
        return ids + [pad, self.id_map["$"]]
