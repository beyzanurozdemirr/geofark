import numpy as np
import pytest
import tifffile

from conftest import MINI_BOYUT
from geofark.bantlar import BANT_ADLARI, RGB
from geofark.okuma import (
    KorumaliEtiket,
    bant_oku,
    etiket_oku,
    gecerli_maske,
    goruntu_oku,
    sehir_oku,
)


def test_goruntu_bant_sirasiyla_okunur(mini_oscd):
    g = goruntu_oku(mini_oscd, "paris", 1)
    assert g.shape == (13, *MINI_BOYUT)
    assert g.dtype == np.float32
    for i, ad in enumerate(BANT_ADLARI):
        np.testing.assert_array_equal(g[i], tifffile.imread(mini_oscd.bant_yolu("paris", 1, ad)))


def test_istenen_bantlar_istenen_sirayla_gelir(mini_oscd):
    hepsi = goruntu_oku(mini_oscd, "paris", 2)
    np.testing.assert_array_equal(goruntu_oku(mini_oscd, "paris", 2, RGB), hepsi[[3, 2, 1]])


def test_ozgun_bantlar_on_metreye_tasinir(mini_oscd):
    ham = goruntu_oku(mini_oscd, "paris", 1, hizali=False)
    hizali = goruntu_oku(mini_oscd, "paris", 1)
    assert ham.shape == hizali.shape
    np.testing.assert_array_equal(ham[1], hizali[1])  # B02 zaten 10 m
    yalniz_60m = goruntu_oku(mini_oscd, "paris", 1, ("B01",), hizali=False)
    np.testing.assert_array_equal(yalniz_60m[0], ham[0])


def test_farkli_boyutlu_hizali_bant_reddedilir(mini_oscd):
    tifffile.imwrite(mini_oscd.bant_yolu("paris", 1, "B05"), np.ones((20, 36), np.uint16))
    with pytest.raises(ValueError, match="boyutu farklı"):
        goruntu_oku(mini_oscd, "paris", 1)


def test_cok_kanalli_dosya_bant_sayilmaz(tmp_path):
    tifffile.imwrite(tmp_path / "rgb.tif", np.ones((8, 8, 3), np.uint8), photometric="rgb")
    with pytest.raises(ValueError, match="tek bant"):
        bant_oku(tmp_path / "rgb.tif")


def test_etikette_iki_degeri_degisim_sayilir(mini_oscd):
    degisim = etiket_oku(mini_oscd, "paris")
    assert degisim.dtype == bool
    assert degisim.sum() == 36
    assert degisim[4:10, 6:12].all()


def test_sifir_bir_kodlu_etiket_reddedilir(mini_oscd):
    yol = mini_oscd.etiket_yolu("paris")
    tifffile.imwrite(yol, tifffile.imread(yol) - 1)
    with pytest.raises(ValueError, match="beklenmeyen değer"):
        etiket_oku(mini_oscd, "paris")


def test_test_etiketi_izinsiz_okunmaz(mini_oscd):
    with pytest.raises(KorumaliEtiket, match="test_izni"):
        etiket_oku(mini_oscd, "rio")
    with pytest.raises(KorumaliEtiket):
        sehir_oku(mini_oscd, "rio")
    assert etiket_oku(mini_oscd, "rio", test_izni=True).sum() == 36


def test_gecerli_maske_tek_bostaki_bandi_yakalar():
    ilk, son = np.ones((2, 3, 4, 4))
    ilk[1, 0, 0] = 0
    son[2, 3, 3] = 0
    maske = gecerli_maske(ilk, son)
    assert not maske[0, 0]
    assert not maske[3, 3]
    assert maske.sum() == 14


def test_sehir_iki_tarih_ve_etiketle_okunur(mini_oscd):
    v = sehir_oku(mini_oscd, "paris", ("b8", "B03"))
    assert v.bantlar == ("B08", "B03")
    assert v.goruntu_1.shape == v.goruntu_2.shape == (2, *MINI_BOYUT)
    assert (v.goruntu_1 != v.goruntu_2).any()
    assert v.degisim.shape == v.gecerli.shape == MINI_BOYUT
    assert v.gecerli.all()


def test_tarihler_farkli_boyuttaysa_hata_verir(mini_oscd):
    tifffile.imwrite(mini_oscd.bant_yolu("paris", 2, "B02"), np.ones((20, 36), np.uint16))
    with pytest.raises(ValueError, match="boyutlar farklı"):
        sehir_oku(mini_oscd, "paris", ("B02",))
