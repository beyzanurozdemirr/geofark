import json

import numpy as np
import pytest
import tifffile

from geofark.bantlar import BANT_ADLARI
from geofark.deneyler.normalizasyon import (
    ayirma_gucu,
    genel_istatistik,
    medyan_iqr,
    normalizasyon_deneyi,
    yuzdelik_2_98,
)
from geofark.deneyler.ortak import deneyi_calistir
from geofark.okuma import KorumaliEtiket, sehir_oku
from geofark.oscd import HF_SURUMU


def test_ayirma_gucu_uc_durumlar():
    degisim = np.array([False, False, True, True])
    assert ayirma_gucu(np.array([1, 2, 3, 4]), degisim) == 1
    assert ayirma_gucu(np.array([4, 3, 2, 1]), degisim) == 0
    assert ayirma_gucu(np.ones(4), degisim) == 0.5


def test_ayirma_gucu_ikili_karsilastirma_tanimiyla_ayni():
    uretec = np.random.default_rng(0)
    skor = uretec.integers(0, 12, (20, 15))  # bilerek çok sayıda eşit skor
    degisim = uretec.random((20, 15)) < 0.2
    p, n = skor[degisim][:, None], skor[~degisim][None]
    assert ayirma_gucu(skor, degisim) == pytest.approx(((p > n) + 0.5 * (p == n)).mean())


def test_ayirma_gucu_tek_sinifta_tanimsizdir():
    with pytest.raises(ValueError, match="AUC"):
        ayirma_gucu(np.ones(4), np.zeros(4, dtype=bool))


def test_genel_istatistik_butun_piksellerden_hesaplanir(mini_oscd):
    v = sehir_oku(mini_oscd, "paris")
    hepsi = np.concatenate([g.reshape(13, -1) for g in (v.goruntu_1, v.goruntu_2)], axis=1)
    genel = genel_istatistik(mini_oscd, ("paris",))
    np.testing.assert_allclose(genel.merkez, hepsi.mean(axis=1), rtol=1e-5)
    np.testing.assert_allclose(genel.yayilim, hepsi.std(axis=1), rtol=1e-4)


@pytest.mark.parametrize("yontem", [medyan_iqr, yuzdelik_2_98])
def test_karsilastirma_yontemleri_sabit_bantta_sonlu_kalir(yontem):
    goruntu = np.full((2, 6, 6), 700, dtype=np.float32)
    assert np.isfinite(yontem(goruntu, np.ones((6, 6), dtype=bool))).all()


@pytest.fixture
def aydinlanan_sahne(mini_oscd):
    """İkinci tarihte sahne %60 parlaktır; yalnızca değişen bölge bu aydınlanmaya uymaz.

    Ham fark bu yüzden değişmeyen piksellerde büyük, değişen piksellerde sıfırdır.
    """
    for ad in BANT_ADLARI:
        ilk = tifffile.imread(mini_oscd.bant_yolu("paris", 1, ad)).astype(np.float32)
        son = ilk * 1.6
        son[4:10, 6:12] = ilk[4:10, 6:12]
        tifffile.imwrite(mini_oscd.bant_yolu("paris", 2, ad), son.astype(np.uint16))
    return mini_oscd


def test_genel_parlaklik_farkinda_goruntu_basina_normalizasyon_ustundur(aydinlanan_sahne):
    sonuc = normalizasyon_deneyi(aydinlanan_sahne, ("paris",))
    auc = sonuc["sehir_auc"]["paris"]
    assert auc["goruntu_z"] > 0.95
    assert auc["yansitma"] < 0.05
    assert sonuc["yontemler"]["goruntu_z"]["yansitmadan_iyi_sehir"] == 1


def test_deney_test_sehrini_kullanamaz(mini_oscd):
    with pytest.raises(KorumaliEtiket):
        normalizasyon_deneyi(mini_oscd, ("rio",))


def test_deney_ciktisi_veri_surumunu_tasir(tmp_path):
    cikti = tmp_path / "alt" / "sonuc.json"
    assert deneyi_calistir(lambda d: {"kok": str(d.kok)}, "", [f"--cikti={cikti}"]) == 0
    sonuc = json.loads(cikti.read_text(encoding="utf-8"))
    assert sonuc["veri"]["surum"] == HF_SURUMU
    assert "oscd" in sonuc["kok"]
