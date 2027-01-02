"""Eğitim ve doğrulama kümeleri. Ayrım şehir bazındadır.

Aynı şehrin parçaları iki kümeye birden düşerse model o şehri tanır ve doğrulama skoru
olduğundan iyi görünür. Şehirlerin nasıl seçildiği: `geofark.deneyler.ayrim`.
"""

from typing import Literal

from geofark.oscd import EGITIM_SEHIRLERI, bolum

DOGRULAMA: tuple[str, ...] = ("aguasclaras", "hongkong", "nantes", "rennes")
EGITIM: tuple[str, ...] = tuple(s for s in EGITIM_SEHIRLERI if s not in DOGRULAMA)

Kume = Literal["egitim", "dogrulama", "test"]


def kume(sehir: str) -> Kume:
    """Şehrin projedeki kümesi; resmî "egitim" bölümü burada ikiye ayrılır."""
    if bolum(sehir) == "test":
        return "test"
    return "dogrulama" if sehir in DOGRULAMA else "egitim"
