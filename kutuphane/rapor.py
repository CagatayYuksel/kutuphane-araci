"""Rapor katmanı: gecikme listesini hazırlar, metin ve JSON çıktısı üretir."""
import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

from .model import Kutuphane, Odunc
from .veri import VeriHatasi

SIFIR = Decimal("0.00")


class UyeBulunamadi(Exception):
    """İstenen üye kayıtlarda yok."""


@dataclass(frozen=True)
class Satir:
    """Raporda tek bir ödünç satırı."""

    uye_id: str
    uye_adi: str
    kitap: str
    alis_tarihi: date
    gecikme: int
    ceza: Decimal


def satir_olustur(kutuphane: Kutuphane, odunc: Odunc, bugun: date) -> Satir:
    """Ödünç kaydını üye adı, kitap adı ve ceza ile birleştirir."""
    return Satir(
        odunc.uye_id,
        kutuphane.uyeler[odunc.uye_id].ad,
        kutuphane.kitaplar[odunc.kitap_id].baslik,
        odunc.alis_tarihi,
        odunc.gecikme(bugun),
        odunc.ceza(bugun),
    )


def tum_oduncler(kutuphane: Kutuphane, bugun: date) -> list[Satir]:
    """Bütün ödünçler, en çok gecikenden başlayarak."""
    satirlar = [satir_olustur(kutuphane, o, bugun) for o in kutuphane.oduncler]
    return sorted(satirlar, key=lambda s: s.gecikme, reverse=True)


def gecikenler(kutuphane: Kutuphane, bugun: date) -> list[Satir]:
    """Yalnız süresi geçmiş ödünçler."""
    return [s for s in tum_oduncler(kutuphane, bugun) if s.gecikme > 0]


def toplam_ceza(satirlar: list[Satir]) -> Decimal:
    """Satırlardaki cezaların toplamı."""
    return sum((s.ceza for s in satirlar), SIFIR)


def uye_cezasi(kutuphane: Kutuphane, uye_id: str, bugun: date) -> Decimal:
    """Bir üyenin toplam ceza borcu."""
    if uye_id not in kutuphane.uyeler:
        raise UyeBulunamadi(f"Üye bulunamadı: {uye_id}")
    return sum(
        (o.ceza(bugun) for o in kutuphane.uyenin_oduncleri(uye_id)), SIFIR
    )


def metin_raporu(satirlar: list[Satir]) -> str:
    """Satırları ekrana basılacak metne çevirir."""
    if not satirlar:
        return "Gösterilecek kayıt yok."
    metin = [
        f"{s.uye_id} {s.uye_adi} | {s.kitap} | alış: {s.alis_tarihi} | "
        f"gecikme: {s.gecikme} gün | ceza: {s.ceza} TL"
        for s in satirlar
    ]
    metin.append(f"Toplam ceza: {toplam_ceza(satirlar)} TL")
    return "\n".join(metin)


def json_yaz(kutuphane: Kutuphane, bugun: date, yol: Path) -> None:
    """Gecikme raporunu JSON dosyasına yazar. Para, hassasiyet için metin olarak saklanır."""
    satirlar = gecikenler(kutuphane, bugun)
    veri = {
        "tarih": bugun.isoformat(),
        "atlanan_satir": kutuphane.atlanan,
        "toplam_ceza_tl": str(toplam_ceza(satirlar)),
        "gecikenler": [
            {
                "uye_id": s.uye_id,
                "uye_adi": s.uye_adi,
                "kitap": s.kitap,
                "alis_tarihi": s.alis_tarihi.isoformat(),
                "gecikme_gunu": s.gecikme,
                "ceza_tl": str(s.ceza),
            }
            for s in satirlar
        ],
    }
    try:
        with open(yol, "w", encoding="utf-8") as dosya:
            json.dump(veri, dosya, ensure_ascii=False, indent=2)
    except OSError as hata:
        raise VeriHatasi(f"Rapor yazılamadı: {yol}") from hata
