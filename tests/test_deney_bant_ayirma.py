import numpy as np
import pytest

from geofark.bantlar import BANT_ADLARI
from geofark.deneyler.bant_ayirma import GRUPLAR, bant_ayirma_deneyi, sehir_bant_olcumu
from geofark.okuma import KorumaliEtiket
from geofark.parcalar import HazirSehir


@pytest.fixture
def b04_degisen():
    """Yalnızca B04 bandında, yalnızca değişen piksellerde parlaklaşan şehir."""
    uretec = np.random.default_rng(0)
    ilk = uretec.normal(size=(13, 20, 20))
    son = ilk + uretec.normal(scale=0.1, size=ilk.shape)
    degisim = np.zeros((20, 20), dtype=bool)
    degisim[5:9, 5:9] = True
    son[BANT_ADLARI.index("B04"), degisim] += 3
    return HazirSehir("deneme", ilk, son, degisim, np.ones((20, 20), dtype=bool))


def test_degisen_bant_ve_yonu_bulunur(b04_degisen):
    olcum = sehir_bant_olcumu(b04_degisen)
    b04 = BANT_ADLARI.index("B04")
    assert int(np.argmax(olcum["bant_auc"])) == b04
    assert olcum["bant_auc"][b04] == 1
    assert olcum["yon"][b04] == pytest.approx(3, abs=0.2)
    assert olcum["grup_auc"]["RGB"] == 1


def test_gecersiz_piksel_olcume_girmez(b04_degisen):
    b04_degisen.gecerli[0, 0] = False
    once = sehir_bant_olcumu(b04_degisen)
    b04_degisen.son[:, 0, 0] = 1000
    assert sehir_bant_olcumu(b04_degisen) == once


def test_gruplar_ic_ice_genisler():
    kumeler = [set(g) for g in GRUPLAR.values()]
    assert [len(k) for k in kumeler] == [3, 4, 10, 13]
    assert all(a < b for a, b in zip(kumeler, kumeler[1:], strict=False))


def test_deney_bant_sirasini_korur(mini_oscd):
    sonuc = bant_ayirma_deneyi(mini_oscd, ("paris",))
    assert list(sonuc["bantlar"]) == list(BANT_ADLARI)
    assert sonuc["sehirler"] == ["paris"]


def test_deney_test_sehrini_kullanamaz(mini_oscd):
    with pytest.raises(KorumaliEtiket):
        bant_ayirma_deneyi(mini_oscd, ("rio",))
