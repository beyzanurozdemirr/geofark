import pytest

from geofark.deneyler.ayrim import SehirOzeti, adaylar, ayrim_deneyi, dengesizlik, sehir_ozeti
from geofark.okuma import KorumaliEtiket, sehir_oku


def _ozetler(**degisen):
    """Aynı boyutta 20 şehir; verilenler dışında hepsi %2 değişim ve 0,8 AUC taşır."""
    adlar = ["paris", "bercy", *(f"s{i:02}" for i in range(18))]
    return {ad: SehirOzeti(1000, degisen.get(ad, 20), 0.8) for ad in adlar}


def test_ayni_kumelerin_dengesizligi_sifirdir():
    kume = [SehirOzeti(100, 2, 0.7), SehirOzeti(300, 9, 0.9)]
    assert set(dengesizlik(kume, kume).values()) == {0.0}


def test_dengesizlik_yone_bakmaz():
    a, b = [SehirOzeti(100, 2, 0.7)], [SehirOzeti(100, 4, 0.9)]
    assert dengesizlik(a, b) == pytest.approx(dengesizlik(b, a))
    assert dengesizlik(a, b)["auc_ortalama"] == pytest.approx(2)


def test_yakin_sehirler_ayrilmaz():
    for aday in adaylar(_ozetler()):
        assert ("paris" in aday["sehirler"]) == ("bercy" in aday["sehirler"])


def test_piksel_payi_araligi_uygulanir():
    assert len(adaylar(_ozetler())[0]["sehirler"]) == 4
    assert adaylar(_ozetler(), adet=2) == []  # 2/20 = %10, alt sınırın altında


def test_en_dengeli_aday_basta_ve_uc_sehir_disarida():
    liste = adaylar(_ozetler(s00=900))
    toplamlar = [a["toplam"] for a in liste]
    assert toplamlar == sorted(toplamlar)
    assert "s00" not in liste[0]["sehirler"]


def test_sehir_ozeti_etiketi_sayar(mini_oscd):
    ozet = sehir_ozeti(sehir_oku(mini_oscd, "paris"))
    assert (ozet.piksel, ozet.degisen) == (24 * 36, 36)
    assert 0 <= ozet.auc <= 1


def test_uygun_aday_yoksa_hata_verir(mini_oscd):
    with pytest.raises(ValueError, match="doğrulama kümesi yok"):
        ayrim_deneyi(mini_oscd, ("paris",))


def test_test_sehri_secime_giremez(mini_oscd):
    with pytest.raises(KorumaliEtiket):
        ayrim_deneyi(mini_oscd, ("rio",))
