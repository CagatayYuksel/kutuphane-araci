"""İş mantığı: gecikme ve ceza. Saf fonksiyonlar; dosya ya da ekran işlemi yok."""
from datetime import date
from decimal import Decimal

GUN_LIMITI = 14
GUNLUK_CEZA = Decimal("2.50")
KURUS = Decimal("0.01")


def gecikme_gunu(alis: date, bugun: date, limit: int = GUN_LIMITI) -> int:
    """Süre sınırını aşan gün sayısını döndürür (en az 0)."""
    return max(0, (bugun - alis).days - limit)


def ceza_hesapla(gun: int) -> Decimal:
    """Gecikme gününe karşılık gelen cezayı TL olarak (2 ondalık) döndürür."""
    if gun < 0:
        raise ValueError("Gecikme günü negatif olamaz")
    return (GUNLUK_CEZA * gun).quantize(KURUS)
