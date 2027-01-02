import json
from pathlib import Path

import pytest

from geofark.ayrim import DOGRULAMA, EGITIM, kume
from geofark.deneyler.ayrim import BIRLIKTE_KALACAKLAR
from geofark.oscd import EGITIM_SEHIRLERI, SEHIRLER, TEST_SEHIRLERI


def test_kumeler_resmi_egitim_bolumunu_ortusmeden_boler():
    assert not set(EGITIM) & set(DOGRULAMA)
    assert set(EGITIM) | set(DOGRULAMA) == set(EGITIM_SEHIRLERI)
    assert not (set(EGITIM) | set(DOGRULAMA)) & set(TEST_SEHIRLERI)


@pytest.mark.parametrize("grup", BIRLIKTE_KALACAKLAR)
def test_yakin_sehirler_ayni_kumede(grup):
    assert len({kume(s) for s in grup}) == 1


def test_kume_her_sehri_tanir():
    sayim = [kume(s) for s in SEHIRLER]
    assert [sayim.count(k) for k in ("egitim", "dogrulama", "test")] == [10, 4, 10]
    with pytest.raises(ValueError, match="OSCD içinde olmayan"):
        kume("ankara")


def test_koddaki_ayrim_olcumun_sectigi_kumedir():
    yol = Path(__file__).parents[1] / "results" / "ayrim.json"
    assert json.loads(yol.read_text(encoding="utf-8"))["secilen"]["sehirler"] == list(DOGRULAMA)
