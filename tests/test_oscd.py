from datetime import date

import pytest

from geofark.oscd import (
    ARSIVLER,
    EGITIM_SEHIRLERI,
    SEHIRLER,
    TEST_SEHIRLERI,
    OscdDizini,
    bolum,
)


def test_resmi_ayrim_14_egitim_10_test():
    assert len(EGITIM_SEHIRLERI) == 14
    assert len(TEST_SEHIRLERI) == 10
    assert len(set(SEHIRLER)) == 24


def test_arsiv_adresi_sabit_surume_bagli():
    for a in ARSIVLER:
        assert "/resolve/main/" not in a.url
        assert " " not in a.url
        assert len(a.sha256) == 64


def test_bolum():
    assert bolum("saclay_e") == "egitim"
    assert bolum("saclay_w") == "test"
    with pytest.raises(ValueError, match="olmayan şehir"):
        bolum("ankara")


def test_etiket_yolu_bolumu_ayri_dizinde_tutar(tmp_path):
    d = OscdDizini(tmp_path)
    assert d.etiket_yolu("paris") == tmp_path / "etiketler/egitim/paris/cm/paris-cm.tif"
    assert d.etiket_yolu("rio") == tmp_path / "etiketler/test/rio/cm/rio-cm.tif"


def test_hizali_bant_yolu(tmp_path):
    yol = OscdDizini(tmp_path).bant_yolu("paris", 2, "b8a")
    assert yol == tmp_path / "goruntuler/paris/imgs_2_rect/B8A.tif"


def test_ozgun_bant_dosya_adindan_bulunur(tmp_path):
    dizin = tmp_path / "goruntuler/paris/imgs_1"
    dizin.mkdir(parents=True)
    for ad in ("B08", "B8A"):
        (dizin / f"S2A_T31UDQ_{ad}.tif").touch()
    d = OscdDizini(tmp_path)
    assert d.bant_yolu("paris", 1, "B8", hizali=False).name == "S2A_T31UDQ_B08.tif"
    with pytest.raises(FileNotFoundError, match="B02"):
        d.bant_yolu("paris", 1, "B02", hizali=False)


def test_gecersiz_tarih_numarasi(tmp_path):
    with pytest.raises(ValueError, match="1 veya 2"):
        OscdDizini(tmp_path).bant_yolu("paris", 0, "B02")


def test_tarihler_okunur(tmp_path):
    dizin = tmp_path / "goruntuler/paris"
    dizin.mkdir(parents=True)
    (dizin / "dates.txt").write_text("date_1: 20161130\ndate_2: 20171107\n")
    assert OscdDizini(tmp_path).tarihler("paris") == (date(2016, 11, 30), date(2017, 11, 7))


@pytest.mark.parametrize("icerik", ["", "date_1: 20161130\n", "date_1: x\ndate_2: 20171107\n"])
def test_bozuk_tarih_dosyasi_hata_verir(tmp_path, icerik):
    dizin = tmp_path / "goruntuler/paris"
    dizin.mkdir(parents=True)
    (dizin / "dates.txt").write_text(icerik)
    with pytest.raises(ValueError, match="dates.txt"):
        OscdDizini(tmp_path).tarihler("paris")
