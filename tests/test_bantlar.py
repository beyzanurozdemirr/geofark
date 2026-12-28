import pytest

from geofark.bantlar import BANT_ADLARI, BANTLAR, NDWI_BANTLARI, RGB, bant, kanal_indisleri


def test_on_uc_benzersiz_bant_var():
    assert len(BANTLAR) == 13
    assert len(set(BANT_ADLARI)) == 13


def test_on_metre_bantlari():
    assert [b.ad for b in BANTLAR if b.cozunurluk_m == 10] == ["B02", "B03", "B04", "B08"]


@pytest.mark.parametrize(("ad", "olcek"), [("B02", 1), ("B11", 2), ("B01", 6)])
def test_buyutme_katsayisi(ad, olcek):
    assert bant(ad).olcek == olcek


@pytest.mark.parametrize("yazim", ["B08", "b8", "8", " b08 "])
def test_farkli_yazimlar_ayni_banda_gider(yazim):
    assert bant(yazim).ad == "B08"


def test_b8a_ile_b08_karismaz():
    assert bant("b8a").ad == "B8A"
    assert bant("b8a") != bant("b8")


@pytest.mark.parametrize("yazim", ["B13", "", "B", "NIR"])
def test_bilinmeyen_bant_hata_verir(yazim):
    with pytest.raises(ValueError, match="Bilinmeyen"):
        bant(yazim)


def test_kanal_indisleri_istenen_sirayi_korur():
    assert kanal_indisleri(RGB) == (3, 2, 1)
    assert kanal_indisleri(NDWI_BANTLARI) == (2, 7)
