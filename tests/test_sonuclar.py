"""Depodaki sonuç dosyalarının kodla tutarlı kaldığını denetler."""

import json
from pathlib import Path

from geofark.oscd import HF_SURUMU, SEHIRLER

SONUCLAR = Path(__file__).parents[1] / "results"


def test_oscd_raporu_koddaki_veri_surumune_ait():
    rapor = json.loads((SONUCLAR / "oscd_dogrulama.json").read_text(encoding="utf-8"))
    assert rapor["veri"]["surum"] == HF_SURUMU
    assert [s["sehir"] for s in rapor["sehirler"]] == list(SEHIRLER)
    assert rapor["sorunlu_sehir_sayisi"] == 0


def test_oscd_raporunda_test_etiketi_dagilimi_yok():
    rapor = json.loads((SONUCLAR / "oscd_dogrulama.json").read_text(encoding="utf-8"))
    test = [s for s in rapor["sehirler"] if s["bolum"] == "test"]
    assert len(test) == 10
    assert all(s["degisen_piksel"] is None for s in test)
