"""Depodaki sonuç dosyalarının kodla tutarlı kaldığını denetler."""

import json
from pathlib import Path

import pytest

from geofark.ayrim import DOGRULAMA, EGITIM
from geofark.hizalama import VARSAYILAN_YONTEM
from geofark.normalizasyon import KIRPMA
from geofark.oscd import EGITIM_SEHIRLERI, HF_SURUMU, SEHIRLER
from geofark.parcalama import PARCA_BOYUTU

SONUCLAR = Path(__file__).parents[1] / "results"


def _oku(ad):
    return json.loads((SONUCLAR / ad).read_text(encoding="utf-8"))


def test_oscd_raporu_koddaki_veri_surumune_ait():
    rapor = _oku("oscd_dogrulama.json")
    assert rapor["veri"]["surum"] == HF_SURUMU
    assert [s["sehir"] for s in rapor["sehirler"]] == list(SEHIRLER)
    assert rapor["sorunlu_sehir_sayisi"] == 0


def test_oscd_raporunda_test_etiketi_dagilimi_yok():
    rapor = _oku("oscd_dogrulama.json")
    test = [s for s in rapor["sehirler"] if s["bolum"] == "test"]
    assert len(test) == 10
    assert all(s["degisen_piksel"] is None for s in test)


@pytest.mark.parametrize("ad", sorted(p.name for p in SONUCLAR.glob("*.json")))
def test_her_sonuc_koddaki_veri_surumune_ait(ad):
    assert _oku(ad)["veri"]["surum"] == HF_SURUMU


def test_deneylerde_yalnizca_egitim_sehirleri_var():
    assert _oku("hizalama.json")["sehirler"] == list(EGITIM_SEHIRLERI)
    assert list(_oku("normalizasyon.json")["sehir_auc"]) == list(EGITIM_SEHIRLERI)


def test_varsayilan_buyutme_yontemi_olcumde_en_iyi_olandir():
    yontemler = _oku("hizalama.json")["yontemler"]
    for olcu, en_iyi in (
        ("geri_kazanma_hatasi_20m", min),
        ("geri_kazanma_hatasi_60m", min),
        ("rect_uyumu_20m", max),
        ("rect_uyumu_60m", max),
    ):
        assert en_iyi(yontemler, key=lambda y: yontemler[y][olcu]) == VARSAYILAN_YONTEM


def test_normalizasyon_sonucu_koddaki_ayarla_uretilmis():
    sonuc = _oku("normalizasyon.json")
    assert sonuc["kirpma"] == KIRPMA
    auc = {ad: y["auc_ortalama"] for ad, y in sonuc["yontemler"].items()}
    assert auc["goruntu_z"] > auc["genel_z"] > auc["yansitma"]


def test_parcalama_sonucu_koddaki_boyutla_uretilmis():
    assert _oku("parcalama.json")["parca_boyutu"] == PARCA_BOYUTU


def test_temel_cizgi_ayari_egitimde_secilmis_ve_dogrulamada_olculmus():
    sonuc = _oku("temel_cizgi.json")
    tarama = sonuc["ayar_secimi"]["tarama"]
    assert sonuc["ayar_secimi"]["secilen"] == max(tarama, key=lambda t: t["egitim_f1"])
    for yontem in sonuc["yontemler"].values():
        assert list(yontem["egitim"]["sehirler"]) == list(EGITIM)
        assert list(yontem["dogrulama"]["sehirler"]) == list(DOGRULAMA)


def test_belgedeki_cita_sonuc_dosyasiyla_ayni():
    f1 = _oku("temel_cizgi.json")["yontemler"]["yumusatma_sabit_esik"]["dogrulama"]["toplam"]["f1"]
    belge = (SONUCLAR.parent / "docs" / "TEMEL_CIZGI.md").read_text(encoding="utf-8")
    assert f"doğrulamada F1 {f1:.3f}".replace(".", ",") in belge
