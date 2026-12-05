"""Rapor katmanının testleri."""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from kutuphane.model import Kitap, Kutuphane, Odunc, Uye
from kutuphane.rapor import UyeBulunamadi, gecikenler, json_yaz, uye_cezasi

BUGUN = date(2026, 12, 5)


@pytest.fixture
def kutuphane() -> Kutuphane:
    return Kutuphane(
        uyeler={"U01": Uye("U01", "Ayşe")},
        kitaplar={"K01": Kitap("K01", "Nutuk", "Atatürk", 1927)},
        oduncler=[
            Odunc("U01", "K01", date(2026, 11, 20)),  # 1 gün gecikmiş
            Odunc("U01", "K01", date(2026, 11, 11)),  # 10 gün gecikmiş
            Odunc("U01", "K01", date(2026, 12, 1)),   # gecikmemiş
        ],
    )


def test_gecikenler_en_cok_gecikenden_baslar(kutuphane: Kutuphane) -> None:
    assert [s.gecikme for s in gecikenler(kutuphane, BUGUN)] == [10, 1]


def test_uye_cezasi_toplanir(kutuphane: Kutuphane) -> None:
    assert uye_cezasi(kutuphane, "U01", BUGUN) == Decimal("27.50")


def test_olmayan_uye_hata_verir(kutuphane: Kutuphane) -> None:
    with pytest.raises(UyeBulunamadi):
        uye_cezasi(kutuphane, "U99", BUGUN)


def test_json_raporu_yazilir(kutuphane: Kutuphane, tmp_path: Path) -> None:
    yol = tmp_path / "rapor.json"
    json_yaz(kutuphane, BUGUN, yol)
    veri = json.loads(yol.read_text(encoding="utf-8"))
    assert veri["toplam_ceza_tl"] == "27.50"
    assert len(veri["gecikenler"]) == 2
