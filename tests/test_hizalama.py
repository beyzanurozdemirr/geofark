import numpy as np
import pytest

from geofark.bantlar import BANT_ADLARI, BANTLAR
from geofark.hizalama import YONTEMLER, bantlari_hizala, izgaraya_tasi


def _rampa(yukseklik, genislik, olcek=1):
    """Kaba pikselin merkez konumunu (10 m piksel cinsinden) taşıyan düzgün eğim."""
    y = (np.arange(yukseklik) + 0.5) * olcek - 0.5
    x = (np.arange(genislik) + 0.5) * olcek - 0.5
    return (1000 + 3 * y[:, None] + 5 * x[None, :]).astype(np.float32)


@pytest.mark.parametrize("olcek", [2, 6])
@pytest.mark.parametrize("yontem", ["dogrusal", "kubik"])
def test_egim_kaymadan_buyur(olcek, yontem):
    sonuc = izgaraya_tasi(_rampa(20, 24, olcek), olcek, (20 * olcek, 24 * olcek), yontem=yontem)
    ic = slice(3 * olcek, -3 * olcek)
    np.testing.assert_allclose(sonuc[ic, ic], _rampa(20 * olcek, 24 * olcek)[ic, ic], atol=0.05)


def test_tek_sayili_boyutta_goruntu_kaymaz():
    # 39x47 için 20 m bant 20x24 pikseldir; son satır ve sütunun yarısı dışarıda kalır.
    sonuc = izgaraya_tasi(_rampa(20, 24, 2), 2, (39, 47))
    assert sonuc.shape == (39, 47)
    np.testing.assert_allclose(sonuc[6:-6, 6:-6], _rampa(39, 47)[6:-6, 6:-6], atol=0.05)


def test_en_yakin_komsu_pikselleri_tekrarlar():
    dizi = np.arange(12, dtype=np.uint16).reshape(3, 4)
    beklenen = dizi.repeat(6, axis=0).repeat(6, axis=1)
    np.testing.assert_array_equal(izgaraya_tasi(dizi, 6, (18, 24), yontem="en_yakin"), beklenen)


def test_on_metre_bandi_degismez():
    dizi = np.arange(12, dtype=np.uint16).reshape(3, 4)
    sonuc = izgaraya_tasi(dizi, 1, (3, 4))
    assert sonuc.dtype == np.float32
    np.testing.assert_array_equal(sonuc, dizi)


@pytest.mark.parametrize("yontem", list(YONTEMLER))
def test_keskin_kenarda_deger_araligi_asilmaz(yontem):
    dizi = np.full((10, 10), 100, dtype=np.uint16)
    dizi[:, 5:] = 9000
    sonuc = izgaraya_tasi(dizi, 2, (20, 20), yontem=yontem)
    assert sonuc.min() >= 100
    assert sonuc.max() <= 9000


def test_bir_kaba_piksel_eksikse_kenarla_tamamlanir():
    # abudhabi: 799 satırlık görüntünün 20 m bandı 399 satır.
    dizi = _rampa(9, 10, 2)
    sonuc = izgaraya_tasi(dizi, 2, (19, 20), yontem="en_yakin")
    assert sonuc.shape == (19, 20)
    np.testing.assert_array_equal(sonuc[-1], sonuc[-2])


@pytest.mark.parametrize("boyut", [(8, 10), (12, 10), (10, 8)])
def test_ayni_alani_kapsamayan_bant_reddedilir(boyut):
    with pytest.raises(ValueError, match="aynı alanı kapsamıyor"):
        izgaraya_tasi(np.ones(boyut, np.uint16), 2, (20, 20))


def test_gecersiz_girdiler():
    with pytest.raises(ValueError, match="Bilinmeyen yöntem"):
        izgaraya_tasi(np.ones((2, 2)), 2, (4, 4), yontem="lanczos")
    with pytest.raises(ValueError, match="iki boyutlu"):
        izgaraya_tasi(np.ones((2, 2, 3)), 2, (4, 4))


def test_bantlar_tek_izgarada_toplanir():
    bantlar = {
        b.ad.lower(): np.full((24 // b.olcek, 36 // b.olcek), i + 1, np.uint16)
        for i, b in enumerate(BANTLAR)
    }
    sonuc = bantlari_hizala(bantlar)
    assert sonuc.shape == (13, 24, 36)
    np.testing.assert_array_equal(sonuc[:, 0, 0], np.arange(1, 14))
    ters = bantlari_hizala(bantlar, reversed(BANT_ADLARI))
    np.testing.assert_array_equal(ters[:, 0, 0], np.arange(13, 0, -1))


def test_eksik_bant_ve_bilinmeyen_hedef_boyut_hata_verir():
    with pytest.raises(ValueError, match="Eksik bant: B08"):
        bantlari_hizala({"B03": np.ones((4, 4))}, ("B03", "B08"))
    with pytest.raises(ValueError, match="hedef_boyut"):
        bantlari_hizala({"B05": np.ones((4, 4))}, ("B05",))
