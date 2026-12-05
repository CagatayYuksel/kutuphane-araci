"""Komut satırı girişi: python -m kutuphane"""
import argparse
import sys
from datetime import date
from pathlib import Path

from .arayuz import arayuzu_baslat
from .menu import menu_dongusu
from .rapor import UyeBulunamadi, gecikenler, json_yaz, metin_raporu, uye_cezasi
from .veri import VARSAYILAN_KLASOR, VeriHatasi, kutuphane_yukle


def argumanlari_ayristir(argv: list[str] | None = None) -> argparse.Namespace:
    """Komut satırı seçeneklerini okur."""
    ap = argparse.ArgumentParser(
        prog="python -m kutuphane", description="Kütüphane Yönetim Aracı"
    )
    ap.add_argument("--gecikenler", action="store_true", help="geciken ödünçleri listele")
    ap.add_argument("--ceza", metavar="UYE_ID", help="üyenin toplam cezasını göster")
    ap.add_argument("--json", metavar="DOSYA", type=Path, help="JSON raporu yaz")
    ap.add_argument(
        "--bugun",
        metavar="YYYY-AA-GG",
        type=date.fromisoformat,
        default=date.today(),
        help="hesapta kullanılacak tarih (varsayılan: bugün)",
    )
    ap.add_argument(
        "--veri", type=Path, default=VARSAYILAN_KLASOR, help="CSV klasörü"
    )
    ap.add_argument("--gui", action="store_true", help="pencere arayüzünü aç")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Veriyi yükler ve istenen modu çalıştırır. Dönüş: 0 başarı, 1 hata."""
    args = argumanlari_ayristir(argv)
    try:
        kutuphane = kutuphane_yukle(args.veri)
        if kutuphane.atlanan:
            print(f"Uyarı: {kutuphane.atlanan} bozuk satır atlandı.", file=sys.stderr)

        if args.gecikenler:
            print(metin_raporu(gecikenler(kutuphane, args.bugun)))
        if args.ceza:
            uye_id = args.ceza.upper()
            tutar = uye_cezasi(kutuphane, uye_id, args.bugun)
            print(f"{uye_id} toplam ceza: {tutar} TL")
        if args.json:
            json_yaz(kutuphane, args.bugun, args.json)
            print(f"Rapor yazıldı: {args.json}")
        if args.gui:
            arayuzu_baslat(kutuphane, args.bugun)
        elif not (args.gecikenler or args.ceza or args.json):
            menu_dongusu(kutuphane, args.bugun)
    except (VeriHatasi, UyeBulunamadi) as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
