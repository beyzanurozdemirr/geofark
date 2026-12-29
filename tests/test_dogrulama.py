import json

import numpy as np
import pytest
import tifffile

from conftest import MINI_BOYUT, MINI_SEHIRLER
from geofark.dogrulama import dogrula, rapor_ozeti, sehir_dogrula
from geofark.oscd import OscdDizini


def test_saglam_veride_sorun_cikmaz(mini_oscd):
    raporlar = dogrula(mini_oscd.kok, MINI_SEHIRLER)
    assert [r.sorunlar for r in raporlar] == [[], []]
    assert (raporlar[0].yukseklik, raporlar[0].genislik) == MINI_BOYUT
    assert (raporlar[0].tarih_1, raporlar[0].tarih_2) == ("2016-01-01", "2018-01-01")


def test_test_sehrinin_degisim_sayisi_raporlanmaz(mini_oscd):
    egitim, test = dogrula(mini_oscd.kok, MINI_SEHIRLER)
    assert egitim.degisen_piksel == 36
    assert test.bolum == "test"
    assert test.degisen_piksel is None


def test_ozet_json_yazilabilir_ve_orani_dogru(mini_oscd):
    ozet = json.loads(json.dumps(rapor_ozeti(dogrula(mini_oscd.kok, MINI_SEHIRLER))))
    assert ozet["sorunlu_sehir_sayisi"] == 0
    assert ozet["egitim"]["toplam_piksel"] == 24 * 36
    assert ozet["egitim"]["degisim_orani"] == pytest.approx(36 / (24 * 36), abs=1e-5)


def test_veri_hic_yoksa_cokmeden_bildirir(tmp_path):
    sorunlar = sehir_dogrula(OscdDizini(tmp_path), "paris").sorunlar
    assert [s.split(" (")[0] for s in sorunlar] == ["tarih okunamadı", "etiket okunamadı"]


def _sorun(dizin):
    sorunlar = sehir_dogrula(dizin, "paris").sorunlar
    assert len(sorunlar) == 1, sorunlar
    return sorunlar[0]


def test_eksik_bant_yakalanir(mini_oscd):
    mini_oscd.bant_yolu("paris", 2, "B05").unlink()
    assert "2. tarih B05: okunamadı" in _sorun(mini_oscd)


def test_bozuk_tif_yakalanir(mini_oscd):
    mini_oscd.bant_yolu("paris", 1, "B02").write_bytes(b"tif degil")
    assert "1. tarih B02: okunamadı" in _sorun(mini_oscd)


def test_etiketle_uyusmayan_boyut_yakalanir(mini_oscd):
    kucuk = np.arange(20 * 36, dtype=np.uint16).reshape(20, 36)
    tifffile.imwrite(mini_oscd.bant_yolu("paris", 1, "B02"), kucuk)
    assert "hizalı boyut (20, 36)" in _sorun(mini_oscd)


def test_bos_bant_yakalanir(mini_oscd):
    tifffile.imwrite(mini_oscd.bant_yolu("paris", 1, "B02"), np.zeros(MINI_BOYUT, np.uint16))
    assert "bütün pikseller aynı" in _sorun(mini_oscd)


def test_yanlis_cozunurluk_yakalanir(mini_oscd):
    yol = mini_oscd.bant_yolu("paris", 1, "B01", hizali=False)
    tifffile.imwrite(yol, np.ones(MINI_BOYUT, np.uint16))
    assert "60 m için beklenmedik" in _sorun(mini_oscd)


def test_sifir_bir_kodlu_etiket_yakalanir(mini_oscd):
    yol = mini_oscd.etiket_yolu("paris")
    tifffile.imwrite(yol, tifffile.imread(yol) - 1)
    sorunlar = sehir_dogrula(mini_oscd, "paris").sorunlar
    assert "etikette beklenmeyen değer: [0]" in sorunlar
    assert "TIF ve PNG etiketleri aynı değil" in sorunlar


def test_ters_tarih_yakalanir(mini_oscd):
    yol = mini_oscd.sehir_dizini("paris") / "dates.txt"
    yol.write_text("date_1: 20180101\ndate_2: 20160101\n")
    assert "tarih sırası ters" in _sorun(mini_oscd)
