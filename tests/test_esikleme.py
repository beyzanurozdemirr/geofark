import numpy as np
import pytest

from geofark.esikleme import en_iyi_f1_esigi, otsu_esigi
from geofark.olcutler import say


def test_otsu_iki_kumeyi_ayirir():
    uretec = np.random.default_rng(0)
    alt, ust = uretec.normal(1, 0.2, 5000), uretec.normal(5, 0.2, 5000)
    esik = otsu_esigi(np.concatenate([alt, ust]))
    assert alt.max() < esik < ust.min()
    assert esik == pytest.approx(3, abs=0.3)


def test_otsu_sinif_ici_varyansi_en_kucuk_yapar():
    skor = np.random.default_rng(1).gamma(2, 1, 4000)

    def sinif_ici(esik):
        a, b = skor[skor < esik], skor[skor >= esik]
        return a.size * a.var() + b.size * b.var()

    en_iyi = min(sinif_ici(e) for e in np.linspace(0.5, 9, 400))
    assert sinif_ici(otsu_esigi(skor)) == pytest.approx(en_iyi, rel=1e-3)


@pytest.mark.parametrize("skor", [np.array([]), np.ones(5), np.array([1.0, np.nan])])
def test_otsu_tanimsiz_girdide_hata_verir(skor):
    with pytest.raises(ValueError):
        otsu_esigi(skor)


def test_f1_esigi_kaba_aramadan_kotu_degil():
    uretec = np.random.default_rng(2)
    etiket = uretec.random(5000) < 0.05
    skor = uretec.normal(size=5000) + 2 * etiket
    esik, f1 = en_iyi_f1_esigi([(skor[:2000], etiket[:2000]), (skor[2000:], etiket[2000:])])
    assert say(skor >= esik, etiket).f1 == pytest.approx(f1, abs=1e-3)
    assert f1 >= max(say(skor >= e, etiket).f1 for e in np.linspace(-2, 4, 200)) - 5e-3
