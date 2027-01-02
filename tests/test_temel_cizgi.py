import numpy as np
import pytest

from geofark.olcutler import say
from geofark.parcalar import HazirSehir
from geofark.temel_cizgi import fark_skoru, tahmin_et


@pytest.fixture
def sahne():
    """Ortasında 12x12'lik belirgin değişim olan gürültülü sahne."""
    uretec = np.random.default_rng(0)
    ilk = uretec.normal(size=(4, 40, 40)).astype(np.float32)
    son = ilk + uretec.normal(scale=0.3, size=ilk.shape).astype(np.float32)
    degisim = np.zeros((40, 40), dtype=bool)
    degisim[14:26, 14:26] = True
    son[:, degisim] += 3
    return HazirSehir("deneme", ilk, son, degisim, np.ones((40, 40), dtype=bool))


def test_otsu_belirgin_degisimi_bulur(sahne):
    assert say(tahmin_et(sahne), sahne.degisim).f1 > 0.99


def test_skor_tarihlerin_sirasindan_bagimsiz(sahne):
    ters = HazirSehir("ters", sahne.son, sahne.ilk, sahne.degisim, sahne.gecerli)
    np.testing.assert_array_equal(fark_skoru(sahne), fark_skoru(ters))


def test_yumusatma_tek_pikseli_bastirir(sahne):
    sahne.son[:, 3, 3] += 5
    assert tahmin_et(sahne, 1.5)[3, 3]
    assert not tahmin_et(sahne, 1.5, yumusatma=2)[3, 3]


def test_gecersiz_piksel_degisti_sayilmaz(sahne):
    sahne.gecerli[20, 20] = False
    assert not tahmin_et(sahne)[20, 20]


def test_negatif_yumusatma_reddedilir(sahne):
    with pytest.raises(ValueError, match="negatif"):
        fark_skoru(sahne, -1)
