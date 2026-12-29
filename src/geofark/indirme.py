"""Büyük veri dosyalarını indirme ve özetini doğrulama."""

import hashlib
import shutil
import time
from collections.abc import Callable
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

PARCA_BOYUTU = 1 << 20

Bildir = Callable[[str], None]


class IndirmeHatasi(RuntimeError):
    """İndirme veya açma tamamlanamadı."""


def sha256_ozeti(yol: Path) -> str:
    """Dosyanın sha256 özetini belleğe tümünü almadan hesapla."""
    with yol.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _kalani_indir(url: str, parca: Path, zaman_asimi: float) -> None:
    """Yarım dosyayı kaldığı yerden sürdür; sunucu desteklemezse baştan al."""
    var = parca.stat().st_size if parca.exists() else 0
    istek = Request(url, headers={"Range": f"bytes={var}-"} if var else {})
    with urlopen(istek, timeout=zaman_asimi) as yanit:
        kip = "ab" if var and yanit.status == 206 else "wb"
        with parca.open(kip) as f:
            shutil.copyfileobj(yanit, f, PARCA_BOYUTU)


def dosya_indir(
    url: str,
    hedef: Path,
    *,
    boyut: int,
    sha256: str,
    deneme: int = 5,
    bekleme: float = 2.0,
    zaman_asimi: float = 60.0,
    bildir: Bildir = print,
) -> Path:
    """Dosyayı indir ve özetini doğrula; doğrulanmış dosya varsa yeniden indirme.

    Veri önce `.part` uzantısıyla yazılır. Dosya asıl adını ancak özeti tutunca alır,
    böylece yarım veya bozuk bir indirme tamamlanmış sanılmaz.
    """
    if hedef.exists() and hedef.stat().st_size == boyut and sha256_ozeti(hedef) == sha256:
        bildir(f"{hedef.name}: zaten var, özeti doğru")
        return hedef

    hedef.parent.mkdir(parents=True, exist_ok=True)
    parca = hedef.with_name(hedef.name + ".part")
    if parca.exists() and parca.stat().st_size > boyut:
        parca.unlink()

    son_hata: Exception | None = None
    for sira in range(deneme):
        var = parca.stat().st_size if parca.exists() else 0
        if var == boyut:
            break
        if sira:
            time.sleep(bekleme * sira)
        bildir(f"{hedef.name}: {var / 1e6:.1f} / {boyut / 1e6:.1f} MB")
        try:
            _kalani_indir(url, parca, zaman_asimi)
        except HTTPError as hata:
            if hata.code < 500 and hata.code != 429:
                raise IndirmeHatasi(f"{hedef.name}: sunucu {hata.code} döndürdü") from hata
            son_hata = hata
        except (OSError, HTTPException) as hata:
            son_hata = hata

    inen = parca.stat().st_size if parca.exists() else 0
    if inen != boyut:
        raise IndirmeHatasi(
            f"{hedef.name}: {boyut} bayt beklendi, {inen} bayt indi. "
            "Komutu yeniden çalıştırınca kaldığı yerden sürer."
        ) from son_hata
    if sha256_ozeti(parca) != sha256:
        parca.unlink()
        raise IndirmeHatasi(f"{hedef.name}: sha256 özeti tutmuyor, bozuk dosya silindi")
    parca.replace(hedef)
    bildir(f"{hedef.name}: indirildi, özeti doğru")
    return hedef
