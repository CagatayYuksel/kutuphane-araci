"""Menülü konsol modu."""
from datetime import date
from pathlib import Path

from .model import Kutuphane
from .rapor import (
    UyeBulunamadi,
    gecikenler,
    json_yaz,
    metin_raporu,
    tum_oduncler,
    uye_cezasi,
)
from .veri import VeriHatasi

MENU = """
=== Kütüphane Yönetim Aracı ===
1) Gecikenler
2) Üye cezası
3) Tüm ödünçler
4) Üyeler
5) Kitaplar
6) JSON raporu kaydet
0) Çıkış"""


def islem_yap(secim: str, kutuphane: Kutuphane, bugun: date) -> None:
    """Menüde seçilen tek bir işlemi çalıştırır."""
    if secim == "1":
        print(metin_raporu(gecikenler(kutuphane, bugun)))
    elif secim == "2":
        uye_id = input("Üye ID (örn. U01): ").strip().upper()
        print(f"{uye_id} toplam ceza: {uye_cezasi(kutuphane, uye_id, bugun)} TL")
    elif secim == "3":
        print(metin_raporu(tum_oduncler(kutuphane, bugun)))
    elif secim == "4":
        for uye in kutuphane.uyeler.values():
            print(uye)
    elif secim == "5":
        for kitap in kutuphane.kitaplar.values():
            print(kitap)
    elif secim == "6":
        ad = input("Dosya adı [rapor.json]: ").strip() or "rapor.json"
        json_yaz(kutuphane, bugun, Path(ad))
        print(f"Rapor yazıldı: {ad}")
    else:
        print("Geçersiz seçim.")


def menu_dongusu(kutuphane: Kutuphane, bugun: date) -> None:
    """Kullanıcı çıkana kadar menüyü gösterir: seç -> işlem -> tekrar."""
    while True:
        print(MENU)
        try:
            secim = input("Seçim: ").strip()
            if secim == "0":
                break
            islem_yap(secim, kutuphane, bugun)
        except (UyeBulunamadi, VeriHatasi) as hata:
            print(f"Hata: {hata}")
        except (EOFError, KeyboardInterrupt):
            print()
            break
    print("Güle güle.")
