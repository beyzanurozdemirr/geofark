"""GeoFark komut satırı arayüzü."""

import argparse
from collections.abc import Sequence

from geofark import __version__
from geofark.bantlar import BANTLAR


def _bantlari_yazdir(_: argparse.Namespace) -> int:
    print(f"{'Bant':<6}{'nm':>6}{'m':>5}  Açıklama")
    for b in BANTLAR:
        print(f"{b.ad:<6}{b.dalga_boyu_nm:>6}{b.cozunurluk_m:>5}  {b.aciklama}")
    return 0


def ayristirici() -> argparse.ArgumentParser:
    """Alt komutları tanımlı ayrıştırıcıyı oluştur."""
    p = argparse.ArgumentParser(prog="geofark", description="Sentinel-2 ile değişim tespiti")
    p.add_argument("--version", action="version", version=f"geofark {__version__}")
    alt = p.add_subparsers(dest="komut", required=True)
    bantlar = alt.add_parser("bantlar", help="Sentinel-2 bantlarını listele")
    bantlar.set_defaults(calistir=_bantlari_yazdir)
    return p


def main(argv: Sequence[str] | None = None) -> int:
    """Komutu çalıştır ve çıkış kodunu döndür."""
    args = ayristirici().parse_args(argv)
    return args.calistir(args)


if __name__ == "__main__":
    raise SystemExit(main())
