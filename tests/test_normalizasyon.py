import numpy as np
import pytest

from geofark.normalizasyon import KIRPMA, istatistik_hesapla, normalle


@pytest.fixture
def goruntu():
    uretec = np.random.default_rng(0)
    olcek = np.array([10, 300, 900]).reshape(3, 1, 1)
    return (1500 + olcek * uretec.standard_normal((3, 40, 50))).astype(np.float32)


def test_her_bant_sifir_ortalama_bir_sapma_alir(goruntu):
    sonuc = normalle(goruntu)
    assert sonuc.dtype == np.float32
    np.testing.assert_allclose(sonuc.mean(axis=(1, 2)), 0, atol=1e-3)
    np.testing.assert_allclose(sonuc.std(axis=(1, 2)), 1, atol=1e-3)


def test_parlaklik_ve_kaydirma_farki_silinir(goruntu):
    """Aynı sahne daha aydınlık ve sabit kaydırmayla gelirse sonuç değişmez."""
    np.testing.assert_allclose(normalle(goruntu * 1.4 + 1000), normalle(goruntu), atol=2e-3)


def test_uc_deger_kirpilir(goruntu):
    goruntu[1, 0, 0] = 35_823
    sonuc = normalle(goruntu)
    assert sonuc[1, 0, 0] == KIRPMA
    assert np.abs(sonuc).max() <= KIRPMA


def test_gecersiz_piksel_istatistigi_bozmaz_ve_sifir_olur(goruntu):
    gecerli = np.ones(goruntu.shape[1:], dtype=bool)
    gecerli[:, -1] = False
    beklenen = normalle(goruntu[:, :, :-1])
    goruntu[:, :, -1] = 0
    sonuc = normalle(goruntu, gecerli=gecerli)
    np.testing.assert_allclose(sonuc[:, :, :-1], beklenen, atol=1e-6)
    assert (sonuc[:, :, -1] == 0).all()


def test_parca_butun_goruntunun_istatistigiyle_ayni_kalir(goruntu):
    butun = normalle(goruntu)
    parca = goruntu[:, 5:21, 8:24]
    np.testing.assert_array_equal(
        normalle(parca, istatistik_hesapla(goruntu)), butun[:, 5:21, 8:24]
    )
    assert np.abs(normalle(parca) - butun[:, 5:21, 8:24]).max() > 0.01


def test_sabit_bant_bolme_hatasi_uretmez():
    assert (normalle(np.full((2, 8, 8), 700, np.uint16)) == 0).all()


def test_girdi_degismez(goruntu):
    once = goruntu.copy()
    normalle(goruntu, gecerli=np.zeros(goruntu.shape[1:], dtype=bool) | (goruntu[0] > 1500))
    np.testing.assert_array_equal(goruntu, once)


def test_hatali_girdiler(goruntu):
    with pytest.raises(ValueError, match="geçerli piksel yok"):
        normalle(goruntu, gecerli=np.zeros(goruntu.shape[1:], dtype=bool))
    with pytest.raises(ValueError, match="bant"):
        normalle(goruntu[:2], istatistik_hesapla(goruntu))
    with pytest.raises(ValueError, match="kanal"):
        normalle(goruntu[0])
