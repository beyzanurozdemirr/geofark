"""GeoFark komut satırı arayüzü."""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from geofark import __version__
from geofark.bantlar import BANTLAR
from geofark.dogrulama import dogrula, rapor_ozeti
from geofark.indirme import IndirmeHatasi, oscd_indir

VARSAYILAN_VERI_DIZINI = Path("data/oscd")


def _bantlari_yazdir(_: argparse.Namespace) -> int:
    print(f"{'Bant':<6}{'nm':>6}{'m':>5}  Açıklama")
    for b in BANTLAR:
        print(f"{b.ad:<6}{b.dalga_boyu_nm:>6}{b.cozunurluk_m:>5}  {b.aciklama}")
    return 0


def _indir(args: argparse.Namespace) -> int:
    print("OSCD lisansı: CC BY-NC-SA 4.0 (atıf gerekir, ticari kullanım yasaktır)")
    try:
        oscd_indir(args.veri)
    except (IndirmeHatasi, OSError) as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1
    print(f"Veri hazır: {args.veri}. Denetlemek için: geofark dogrula --veri {args.veri}")
    return 0


def _dogrula(args: argparse.Namespace) -> int:
    raporlar = dogrula(args.veri)
    for r in raporlar:
        boyut = f"{r.yukseklik}x{r.genislik}" if r.yukseklik else "-"
        durum = "tamam" if not r.sorunlar else f"{len(r.sorunlar)} sorun"
        print(f"{r.sehir:<13}{r.bolum:<8}{boyut:<11}{durum}")
        for sorun in r.sorunlar:
            print(f"    {sorun}")
    if args.rapor:
        args.rapor.parent.mkdir(parents=True, exist_ok=True)
        metin = json.dumps(rapor_ozeti(raporlar), ensure_ascii=False, indent=2)
        args.rapor.write_text(metin + "\n", encoding="utf-8")
    sorunlu = sum(bool(r.sorunlar) for r in raporlar)
    print(f"{len(raporlar)} şehir denetlendi, {sorunlu} şehirde sorun var")
    return 1 if sorunlu else 0


def ayristirici() -> argparse.ArgumentParser:
    """Alt komutları tanımlı ayrıştırıcıyı oluştur."""
    p = argparse.ArgumentParser(prog="geofark", description="Sentinel-2 ile değişim tespiti")
    p.add_argument("--version", action="version", version=f"geofark {__version__}")
    alt = p.add_subparsers(dest="komut", required=True)
    bantlar = alt.add_parser("bantlar", help="Sentinel-2 bantlarını listele")
    bantlar.set_defaults(calistir=_bantlari_yazdir)

    veri = argparse.ArgumentParser(add_help=False)
    veri.add_argument(
        "--veri",
        type=Path,
        default=VARSAYILAN_VERI_DIZINI,
        help="OSCD dizini (varsayılan: %(default)s)",
    )
    indir = alt.add_parser("indir", parents=[veri], help="OSCD verisini indir ve aç")
    indir.set_defaults(calistir=_indir)
    denetim = alt.add_parser("dogrula", parents=[veri], help="İndirilen OSCD verisini denetle")
    denetim.add_argument("--rapor", type=Path, help="sonucu bu JSON dosyasına da yaz")
    denetim.set_defaults(calistir=_dogrula)
    return p


def main(argv: Sequence[str] | None = None) -> int:
    """Komutu çalıştır ve çıkış kodunu döndür."""
    args = ayristirici().parse_args(argv)
    return args.calistir(args)


if __name__ == "__main__":
    raise SystemExit(main())
