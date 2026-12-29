"""Diskteki OSCD verisinin eksiksiz ve tutarlı olduğunu denetler."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image

from geofark.bantlar import BANTLAR
from geofark.oscd import (
    ETIKET_DEGISMEDI,
    ETIKET_DEGISTI,
    HF_DEPOSU,
    HF_SURUMU,
    SEHIRLER,
    OscdDizini,
    bolum,
)

# İki tarihin özgün dosyaları birkaç piksel farklı kesilmiş olabilir (ör. saclay_e: 688 ve 679).
OZGUN_BOYUT_PAYI = 0.02
OKUMA_HATALARI = (OSError, ValueError, tifffile.TiffFileError)


@dataclass
class SehirRaporu:
    """Bir şehrin denetim sonucu. `sorunlar` boşsa şehir kullanılabilir."""

    sehir: str
    bolum: str
    yukseklik: int | None = None
    genislik: int | None = None
    tarih_1: str | None = None
    tarih_2: str | None = None
    # Yalnızca eğitim şehirlerinde doldurulur; test etiketlerinin dağılımı raporlanmaz.
    degisen_piksel: int | None = None
    sorunlar: list[str] = field(default_factory=list)


def _etiket_sorunlari(dizin: OscdDizini, r: SehirRaporu) -> Iterator[str]:
    etiket = tifffile.imread(dizin.etiket_yolu(r.sehir))
    if etiket.ndim != 2:
        yield f"etiket iki boyutlu değil: {etiket.shape}"
        return
    r.yukseklik, r.genislik = etiket.shape
    fazla = set(np.unique(etiket).tolist()) - {ETIKET_DEGISMEDI, ETIKET_DEGISTI}
    if fazla:
        yield f"etikette beklenmeyen değer: {sorted(fazla)}"
    degisim = etiket == ETIKET_DEGISTI
    if r.bolum == "egitim":
        r.degisen_piksel = int(degisim.sum())
    with Image.open(dizin.etiket_png_yolu(r.sehir)) as png:
        gorsel = np.asarray(png.convert("RGB"))[..., 0] > 127
    if gorsel.shape != degisim.shape or (gorsel != degisim).any():
        yield "TIF ve PNG etiketleri aynı değil"


def _bant_sorunlari(dizin: OscdDizini, r: SehirRaporu) -> Iterator[str]:
    hedef = (r.yukseklik, r.genislik)
    for no in (1, 2):
        for b in BANTLAR:
            ad = f"{no}. tarih {b.ad}"
            try:
                hizali = tifffile.imread(dizin.bant_yolu(r.sehir, no, b.ad))
                ozgun = tifffile.imread(dizin.bant_yolu(r.sehir, no, b.ad, hizali=False))
            except OKUMA_HATALARI as hata:
                yield f"{ad}: okunamadı ({hata})"
                continue
            if hizali.dtype != np.uint16 or ozgun.dtype != np.uint16:
                yield f"{ad}: veri türü uint16 değil"
            if hizali.shape != hedef:
                yield f"{ad}: hizalı boyut {hizali.shape}, etiket {hedef}"
            elif hizali.min() == hizali.max():
                yield f"{ad}: bütün pikseller aynı"
            payli = [OZGUN_BOYUT_PAYI * h + b.olcek for h in hedef]
            if any(
                abs(o * b.olcek - h) > p for o, h, p in zip(ozgun.shape, hedef, payli, strict=True)
            ):
                yield f"{ad}: özgün boyut {ozgun.shape}, {b.cozunurluk_m} m için beklenmedik"


def sehir_dogrula(dizin: OscdDizini, sehir: str) -> SehirRaporu:
    """Şehrin tarihlerini, etiketini ve iki tarihteki 13 bandını denetle."""
    r = SehirRaporu(sehir=sehir, bolum=bolum(sehir))
    try:
        ilk, son = dizin.tarihler(sehir)
        r.tarih_1, r.tarih_2 = ilk.isoformat(), son.isoformat()
        if ilk >= son:
            r.sorunlar.append(f"tarih sırası ters: {ilk}, {son}")
    except OKUMA_HATALARI as hata:
        r.sorunlar.append(f"tarih okunamadı ({hata})")
    try:
        r.sorunlar.extend(_etiket_sorunlari(dizin, r))
    except OKUMA_HATALARI as hata:
        r.sorunlar.append(f"etiket okunamadı ({hata})")
    if r.yukseklik is not None:
        r.sorunlar.extend(_bant_sorunlari(dizin, r))
    return r


def dogrula(kok: Path, sehirler: Iterable[str] = SEHIRLER) -> list[SehirRaporu]:
    """Verilen şehirleri sırayla denetle."""
    dizin = OscdDizini(kok)
    return [sehir_dogrula(dizin, s) for s in sehirler]


def rapor_ozeti(raporlar: list[SehirRaporu]) -> dict:
    """Raporları JSON'a yazılabilecek tek bir sözlükte topla."""
    egitim = [r for r in raporlar if r.degisen_piksel is not None]
    toplam = sum(r.yukseklik * r.genislik for r in egitim)
    degisen = sum(r.degisen_piksel for r in egitim)
    return {
        "veri": {"depo": HF_DEPOSU, "surum": HF_SURUMU},
        "sehir_sayisi": len(raporlar),
        "sorunlu_sehir_sayisi": sum(bool(r.sorunlar) for r in raporlar),
        "egitim": {
            "toplam_piksel": toplam,
            "degisen_piksel": degisen,
            "degisim_orani": round(degisen / toplam, 5) if toplam else None,
        },
        "sehirler": [vars(r) for r in raporlar],
    }
