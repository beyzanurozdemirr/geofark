import numpy as np
import pytest

from geofark.deneyler.temel_cizgi import degerlendir, temel_cizgi_deneyi, yumusatma_tara
from geofark.okuma import KorumaliEtiket
from geofark.parcalar import HazirSehir


def _sehir(ad, degisen_satir, tohum=0):
    uretec = np.random.default_rng(tohum)
    ilk = uretec.normal(size=(3, 30, 30))
    degisim = np.zeros((30, 30), dtype=bool)
    degisim[:degisen_satir, :15] = True
    son = ilk + uretec.normal(scale=1.0, size=ilk.shape) + 2 * degisim
    return HazirSehir(ad, ilk, son, degisim, np.ones((30, 30), dtype=bool))


def test_toplam_piksellerden_hesaplanir():
    sonuc = degerlendir([_sehir("a", 30), _sehir("b", 2)], lambda h: h.gecerli)
    assert sonuc["sehirler"]["a"]["kesinlik"] == 0.5
    assert sonuc["toplam"]["kesinlik"] == pytest.approx((450 + 30) / 1800, abs=1e-4)
    f1 = [s["f1"] for s in sonuc["sehirler"].values()]
    assert sonuc["sehir_f1_ortalama"] == pytest.approx(np.mean(f1), abs=1e-4)


def test_gurultude_yumusatma_f1i_artirir():
    tarama = yumusatma_tara([_sehir("a", 15), _sehir("b", 12, 1)], (0.0, 1.0))
    assert tarama[1]["egitim_f1"] > tarama[0]["egitim_f1"]


def test_deney_mini_veride_calisir(mini_oscd):
    sonuc = temel_cizgi_deneyi(mini_oscd, ("paris",), ("paris",))
    yontemler = sonuc["yontemler"]
    assert list(yontemler) == ["hepsi_degisti", "otsu", "sabit_esik", "yumusatma_sabit_esik"]
    assert yontemler["hepsi_degisti"]["dogrulama"]["toplam"]["duyarlilik"] == 1
    egitim = yontemler["yumusatma_sabit_esik"]["egitim"]["toplam"]["f1"]
    assert egitim == pytest.approx(sonuc["ayar_secimi"]["secilen"]["egitim_f1"], abs=0.01)


def test_deney_test_sehrini_kullanamaz(mini_oscd):
    with pytest.raises(KorumaliEtiket):
        temel_cizgi_deneyi(mini_oscd, ("paris",), ("rio",))
