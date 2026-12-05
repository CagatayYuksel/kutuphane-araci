"""CSV okuma katmanının testleri."""
from pathlib import Path

import pytest

from kutuphane.veri import VeriHatasi, kutuphane_yukle


def dosyalari_yaz(klasor: Path, odunc: str) -> None:
    (klasor / "uyeler.csv").write_text("uye_id,ad\nU01,Ayşe\n", encoding="utf-8")
    (klasor / "kitaplar.csv").write_text(
        "kitap_id,baslik,yazar,yil\nK01,Nutuk,Atatürk,1927\nK02,Hatalı,Biri,yıl\n",
        encoding="utf-8",
    )
    (klasor / "odunc.csv").write_text(odunc, encoding="utf-8")


def test_bozuk_satirlar_atlanir_ve_sayilir(tmp_path: Path) -> None:
    dosyalari_yaz(
        tmp_path,
        "uye_id,kitap_id,alis_tarihi\n"
        "U01,K01,2026-11-01\n"
        "U01,K01,01.11.2026\n"   # tarih biçimi hatalı
        "U01,,2026-11-01\n"      # boş alan
        "U01,K01\n"              # eksik sütun
        "U99,K01,2026-11-01\n",  # olmayan üye
    )
    kutuphane = kutuphane_yukle(tmp_path)
    assert len(kutuphane.oduncler) == 1
    assert kutuphane.atlanan == 5  # 4 ödünç + 1 kitap (yıl hatalı)


@pytest.mark.parametrize("icerik", ["", "uye,kitap,tarih\nU01,K01,2026-11-01\n"])
def test_yanlis_baslik_hata_verir(tmp_path: Path, icerik: str) -> None:
    dosyalari_yaz(tmp_path, icerik)
    with pytest.raises(VeriHatasi):
        kutuphane_yukle(tmp_path)


def test_dosya_yoksa_hata_verir(tmp_path: Path) -> None:
    with pytest.raises(VeriHatasi):
        kutuphane_yukle(tmp_path)
