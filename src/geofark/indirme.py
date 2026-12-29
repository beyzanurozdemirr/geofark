"""OSCD arşivlerini indirme, özetini doğrulama ve güvenli biçimde açma."""

import hashlib
import shutil
import time
import zipfile
from collections.abc import Callable, Iterable
from http.client import HTTPException
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from geofark.oscd import ARSIVLER, Arsiv

PARCA_BOYUTU = 1 << 20
# Arşiv eksiksiz açılınca yazılır; içinde kaynak zip dosyasının özeti durur.
ISARET_DOSYASI = ".kaynak-sha256"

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


def _hedef_yolu(uye: str, hedef: Path) -> Path:
    """Zip üyesinin açılacağı yer; arşivin en üstteki ortak dizini atılır."""
    parcalar = PurePosixPath(uye).parts
    if uye.startswith("/") or "\\" in uye or ".." in parcalar or len(parcalar) < 2:
        raise IndirmeHatasi(f"Arşivde güvensiz veya beklenmeyen dosya yolu var: {uye!r}")
    return hedef.joinpath(*parcalar[1:])


def arsiv_ac(zip_yolu: Path, hedef: Path, *, sha256: str) -> int:
    """Arşivi `hedef` altına aç ve yazılan dosya sayısını döndür.

    Aynı arşiv daha önce eksiksiz açıldıysa bir şey yapmaz ve 0 döndürür. Yarım kalan
    açma işlemi işaret dosyası bırakmadığı için sonraki çalıştırmada yinelenir.
    """
    isaret = hedef / ISARET_DOSYASI
    if isaret.exists() and isaret.read_text(encoding="utf-8").strip() == sha256:
        return 0
    isaret.unlink(missing_ok=True)
    try:
        with zipfile.ZipFile(zip_yolu) as z:
            # Bütün yollar yazmaya başlamadan önce denetlenir.
            dosyalar = [(u, _hedef_yolu(u.filename, hedef)) for u in z.infolist() if not u.is_dir()]
            for uye, yol in dosyalar:
                yol.parent.mkdir(parents=True, exist_ok=True)
                with z.open(uye) as kaynak, yol.open("wb") as f:
                    shutil.copyfileobj(kaynak, f, PARCA_BOYUTU)
    except zipfile.BadZipFile as hata:
        raise IndirmeHatasi(f"{zip_yolu.name}: zip dosyası bozuk ({hata})") from hata
    isaret.write_text(sha256 + "\n", encoding="utf-8")
    return len(dosyalar)


def oscd_indir(kok: Path, *, arsivler: Iterable[Arsiv] = ARSIVLER, bildir: Bildir = print) -> None:
    """OSCD arşivlerini `kok/arsiv` altına indir, doğrula ve `kok` altına aç."""
    for a in arsivler:
        zip_yolu = dosya_indir(
            a.url, kok / "arsiv" / a.ad, boyut=a.boyut, sha256=a.sha256, bildir=bildir
        )
        adet = arsiv_ac(zip_yolu, kok / a.hedef, sha256=a.sha256)
        bildir(f"{a.ad}: {adet} dosya açıldı" if adet else f"{a.ad}: daha önce açılmış")
