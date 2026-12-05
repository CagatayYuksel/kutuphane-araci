"""Gecikme ve ceza hesaplarının testleri."""
from datetime import date, timedelta
from decimal import Decimal

import pytest

from kutuphane.cekirdek import ceza_hesapla, gecikme_gunu

ALIS = date(2026, 11, 1)


@pytest.mark.parametrize(
    "gecen_gun, beklenen",
    [(0, 0), (13, 0), (14, 0), (15, 1), (30, 16), (-3, 0)],
)
def test_gecikme_gunu(gecen_gun: int, beklenen: int) -> None:
    assert gecikme_gunu(ALIS, ALIS + timedelta(days=gecen_gun)) == beklenen


@pytest.mark.parametrize(
    "gun, beklenen",
    [(0, "0.00"), (1, "2.50"), (3, "7.50"), (100, "250.00")],
)
def test_ceza_hesapla(gun: int, beklenen: str) -> None:
    sonuc = ceza_hesapla(gun)
    assert isinstance(sonuc, Decimal)
    assert str(sonuc) == beklenen


def test_negatif_gun_hata_verir() -> None:
    with pytest.raises(ValueError):
        ceza_hesapla(-1)
