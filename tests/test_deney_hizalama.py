import numpy as np
import pytest

from geofark.deneyler.hizalama import (
    blok_ortalamasi,
    geri_kazanma_hatasi,
    hizalama_deneyi,
    rect_uyumu,
)
from geofark.hizalama import YONTEMLER


def test_blok_ortalamasi_tam_bloklara_kirpar():
    asil, kucuk = blok_ortalamasi(np.arange(35).reshape(5, 7), 2)
    assert asil.shape == (4, 6)
    assert kucuk.shape == (2, 3)
    assert kucuk[0, 0] == np.mean([0, 1, 7, 8])


def test_kaba_pikselden_ince_ayrinti_yoksa_en_yakin_kusursuzdur():
    dizi = np.random.default_rng(0).integers(500, 4000, (8, 10)).repeat(2, 0).repeat(2, 1)
    assert geri_kazanma_hatasi(dizi, 2, "en_yakin") == pytest.approx(0, abs=1e-6)
    assert geri_kazanma_hatasi(dizi, 2, "dogrusal") > 0.1


def test_puruzsuz_goruntude_kubik_en_yakindan_iyidir():
    y, x = np.mgrid[0:60, 0:60]
    dizi = 2000 + 500 * np.sin(x / 7) * np.cos(y / 9)
    assert geri_kazanma_hatasi(dizi, 2, "kubik") < geri_kazanma_hatasi(dizi, 2, "en_yakin") / 3


def test_rect_uyumu_ayni_yontemle_uretilen_dosyada_birdir(mini_oscd):
    # Sentetik verinin hizalı dosyaları piksel tekrarıyla üretilir.
    assert rect_uyumu(mini_oscd, "paris", "B05", 2, "en_yakin") == pytest.approx(1)
    assert rect_uyumu(mini_oscd, "paris", "B05", 2, "kubik") < 0.99


def test_deney_her_yontemi_raporlar(mini_oscd):
    sonuc = hizalama_deneyi(mini_oscd, ("paris",))
    assert list(sonuc["yontemler"]) == list(YONTEMLER)
    assert sonuc["yontemler"]["en_yakin"]["rect_uyumu_60m"] == 1
    assert all(len(olcum) == 4 for olcum in sonuc["yontemler"].values())
