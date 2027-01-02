import numpy as np
import pytest

from geofark.artirma import KONUM_SAYISI, Artirma, konum_degistir

KARE = np.arange(9).reshape(3, 3)


def test_sekiz_konumun_hepsi_farkli():
    assert len({konum_degistir(KARE, k).tobytes() for k in range(KONUM_SAYISI)}) == 8
    np.testing.assert_array_equal(konum_degistir(KARE, 0), KARE)


@pytest.mark.parametrize("kod", [-1, 8])
def test_gecersiz_konum_reddedilir(kod):
    with pytest.raises(ValueError, match="Konum"):
        konum_degistir(KARE, kod)


@pytest.mark.parametrize("konum", range(KONUM_SAYISI))
def test_goruntu_etiket_ve_maske_birlikte_doner(konum):
    degisim = np.zeros((6, 6), dtype=bool)
    degisim[0, 1:4] = True
    maske = np.ones((6, 6), dtype=bool)
    maske[5, 0] = False
    ilk = np.stack([degisim, maske]).astype(np.float32)
    a, b, d, m = Artirma(konum).uygula(ilk, 2 * ilk, degisim, maske)
    np.testing.assert_array_equal(a[0], d)
    np.testing.assert_array_equal(a[1], m)
    np.testing.assert_array_equal(b, 2 * a)


def test_tarih_degisimi_yalnizca_goruntuleri_yer_degistirir():
    ilk, son = np.zeros((1, 2, 2)), np.ones((1, 2, 2))
    etiket = np.array([[True, False], [False, False]])
    a, b, d, _ = Artirma(tarih_degis=True).uygula(ilk, son, etiket, etiket)
    assert a.all()
    assert not b.any()
    np.testing.assert_array_equal(d, etiket)


def test_secim_tohumla_yinelenir_ve_butun_secenekleri_kapsar():
    def dizi(tohum):
        uretec = np.random.default_rng(tohum)
        return [Artirma.sec(uretec) for _ in range(300)]

    assert dizi(0) == dizi(0)
    assert dizi(0) != dizi(1)
    assert len(set(dizi(0))) == 16
