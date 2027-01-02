import numpy as np
import pytest
import tifffile

from conftest import MINI_BOYUT
from geofark.normalizasyon import normalle
from geofark.okuma import KorumaliEtiket, sehir_oku
from geofark.parcalama import Pencere, pencereler
from geofark.parcalar import sehir_hazirla


def test_parca_dort_diziyi_ayni_yerden_keser(mini_oscd):
    h = sehir_hazirla(mini_oscd, "paris")
    p = h.parca(Pencere(4, 6, 8))
    assert p.ilk.shape == p.son.shape == (13, 8, 8)
    np.testing.assert_array_equal(p.son, h.son[:, 4:12, 6:14])
    # Mini veride değişen alan [4:10, 6:12]
    assert p.degisim[:6, :6].all()
    assert p.degisim.sum() == 36


def test_ayni_piksel_her_parcada_ayni_degeri_alir(mini_oscd):
    h = sehir_hazirla(mini_oscd, "paris")
    a, b = h.parca(Pencere(0, 0, 12)), h.parca(Pencere(6, 6, 12))
    np.testing.assert_array_equal(a.ilk[:, 6:, 6:], b.ilk[:, :6, :6])


def test_parca_kendi_istatistigiyle_normallenmez(mini_oscd):
    v = sehir_oku(mini_oscd, "paris")
    parca = sehir_hazirla(mini_oscd, "paris").parca(Pencere(0, 0, 12))
    assert not np.allclose(parca.ilk, normalle(v.goruntu_1[:, :12, :12]))


def test_bos_piksel_maskeyle_tasinir(mini_oscd):
    yol = mini_oscd.bant_yolu("paris", 2, "B09")
    bant = tifffile.imread(yol)
    bant[:, -1] = 0
    tifffile.imwrite(yol, bant)
    p = sehir_hazirla(mini_oscd, "paris").parca(Pencere(0, MINI_BOYUT[1] - 8, 8))
    assert not p.gecerli[:, -1].any()
    assert p.gecerli[:, :-1].all()
    assert (p.ilk[:, :, -1] == 0).all()


@pytest.mark.parametrize("pencere", [Pencere(20, 0, 8), Pencere(0, 30, 8), Pencere(-1, 0, 8)])
def test_goruntu_disina_tasan_pencere_reddedilir(mini_oscd, pencere):
    with pytest.raises(ValueError, match="dışına"):
        sehir_hazirla(mini_oscd, "paris").parca(pencere)


def test_butun_pencereler_kesilebilir(mini_oscd):
    h = sehir_hazirla(mini_oscd, "paris", ("B04",))
    assert {h.parca(p).ilk.shape for p in pencereler(MINI_BOYUT, 10, 7)} == {(1, 10, 10)}


def test_test_sehri_izinsiz_hazirlanmaz(mini_oscd):
    with pytest.raises(KorumaliEtiket):
        sehir_hazirla(mini_oscd, "rio")
    assert sehir_hazirla(mini_oscd, "rio", test_izni=True).sehir == "rio"
