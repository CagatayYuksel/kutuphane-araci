"""Veri katmanı: CSV dosyalarını okur, bozuk satırları atlayıp sayar."""
import csv
from datetime import date
from pathlib import Path

from .model import Kitap, Kutuphane, Odunc, Uye

VARSAYILAN_KLASOR = Path(__file__).resolve().parent.parent / "veri"


class VeriHatasi(Exception):
    """Dosya okunamadı ya da başlık satırı yanlış."""


def satirlari_oku(yol: Path, basliklar: list[str]) -> tuple[list[dict[str, str]], int]:
    """CSV'yi okur; (alanları tam olan satırlar, atlanan satır sayısı) döndürür."""
    satirlar: list[dict[str, str]] = []
    atlanan = 0
    try:
        # utf-8-sig: Excel'in dosya başına eklediği görünmez işareti de temizler
        with open(yol, newline="", encoding="utf-8-sig") as dosya:
            okuyucu = csv.DictReader(dosya)
            if okuyucu.fieldnames != basliklar:
                raise VeriHatasi(
                    f"{yol.name}: başlık satırı '{','.join(basliklar)}' olmalı"
                )
            for satir in okuyucu:
                # Fazla sütun None anahtarına, eksik sütun None değerine düşer
                if None in satir or not all(d and d.strip() for d in satir.values()):
                    atlanan += 1
                    continue
                satirlar.append({a: d.strip() for a, d in satir.items()})
    except FileNotFoundError as hata:
        raise VeriHatasi(f"Dosya bulunamadı: {yol}") from hata
    except UnicodeDecodeError as hata:
        raise VeriHatasi(f"Dosya UTF-8 değil: {yol}") from hata
    except (OSError, csv.Error) as hata:
        raise VeriHatasi(f"Dosya okunamadı: {yol} ({hata})") from hata
    return satirlar, atlanan


def kutuphane_yukle(klasor: Path = VARSAYILAN_KLASOR) -> Kutuphane:
    """Klasördeki üç CSV'den bir Kutuphane nesnesi oluşturur."""
    kutuphane = Kutuphane()

    satirlar, atlanan = satirlari_oku(klasor / "uyeler.csv", ["uye_id", "ad"])
    kutuphane.atlanan += atlanan
    for s in satirlar:
        if s["uye_id"] in kutuphane.uyeler:
            kutuphane.atlanan += 1
            continue
        kutuphane.uyeler[s["uye_id"]] = Uye(s["uye_id"], s["ad"])

    satirlar, atlanan = satirlari_oku(
        klasor / "kitaplar.csv", ["kitap_id", "baslik", "yazar", "yil"]
    )
    kutuphane.atlanan += atlanan
    for s in satirlar:
        try:
            yil = int(s["yil"])
        except ValueError:
            kutuphane.atlanan += 1
            continue
        if s["kitap_id"] in kutuphane.kitaplar:
            kutuphane.atlanan += 1
            continue
        kutuphane.kitaplar[s["kitap_id"]] = Kitap(
            s["kitap_id"], s["baslik"], s["yazar"], yil
        )

    satirlar, atlanan = satirlari_oku(
        klasor / "odunc.csv", ["uye_id", "kitap_id", "alis_tarihi"]
    )
    kutuphane.atlanan += atlanan
    for s in satirlar:
        try:
            alis = date.fromisoformat(s["alis_tarihi"])
        except ValueError:
            kutuphane.atlanan += 1
            continue
        if s["uye_id"] not in kutuphane.uyeler or s["kitap_id"] not in kutuphane.kitaplar:
            kutuphane.atlanan += 1
            continue
        kutuphane.oduncler.append(Odunc(s["uye_id"], s["kitap_id"], alis))

    return kutuphane
