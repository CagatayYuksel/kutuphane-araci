"""Veri modeli: üye, kitap, ödünç ve bunları bir arada tutan kütüphane."""
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from .cekirdek import ceza_hesapla, gecikme_gunu


@dataclass(frozen=True)
class Uye:
    """Kütüphane üyesi."""

    uye_id: str
    ad: str

    def __str__(self) -> str:
        return f"{self.uye_id} - {self.ad}"


@dataclass(frozen=True)
class Kitap:
    """Katalogdaki bir kitap."""

    kitap_id: str
    baslik: str
    yazar: str
    yil: int

    def __str__(self) -> str:
        return f"{self.kitap_id} - {self.baslik} ({self.yazar}, {self.yil})"


@dataclass(frozen=True)
class Odunc:
    """Henüz iade edilmemiş bir ödünç kaydı."""

    uye_id: str
    kitap_id: str
    alis_tarihi: date

    def gecikme(self, bugun: date) -> int:
        """Verilen güne göre gecikme gün sayısı."""
        return gecikme_gunu(self.alis_tarihi, bugun)

    def ceza(self, bugun: date) -> Decimal:
        """Verilen güne göre ceza tutarı (TL)."""
        return ceza_hesapla(self.gecikme(bugun))


@dataclass
class Kutuphane:
    """Okunan tüm kayıtlar ve atlanan bozuk satır sayısı."""

    uyeler: dict[str, Uye] = field(default_factory=dict)
    kitaplar: dict[str, Kitap] = field(default_factory=dict)
    oduncler: list[Odunc] = field(default_factory=list)
    atlanan: int = 0

    def uyenin_oduncleri(self, uye_id: str) -> list[Odunc]:
        """Bir üyenin ödünç kayıtları."""
        return [o for o in self.oduncler if o.uye_id == uye_id]
