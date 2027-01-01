import json
import unittest
from pathlib import Path

from kapas_tts.g2p import G2P

HERE = Path(__file__).parent


class G2PTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g2p = G2P(json.loads((HERE / "phoneme_id_map.json").read_text(encoding="utf-8")))

    def test_ids_match_live_demo(self):
        for row in json.loads((HERE / "reference.json").read_text(encoding="utf-8")):
            self.assertEqual(self.g2p.to_ids(self.g2p.phonemize(row["text"])), row["ids"], row["text"])

    def test_pad_after_every_symbol(self):
        ids = self.g2p.to_ids(self.g2p.phonemize("Selamat pagi, apa khabar?"))
        self.assertEqual((ids[0], ids[-1]), (1, 2))
        self.assertTrue(all((v == 0) == (i % 2 == 1) for i, v in enumerate(ids)))

    def test_malay_sounds(self):
        self.assertEqual(self.g2p.phonemize("cuci janji"), "tʃˈutʃi dʒˈandʒi")
        self.assertEqual(self.g2p.phonemize("sampai pulau"), "sˈampaɪ pˈulaʊ")


if __name__ == "__main__":
    unittest.main()
