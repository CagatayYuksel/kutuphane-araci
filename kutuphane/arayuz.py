"""Tkinter penceresi. Hesap yapmaz; rapor katmanını kullanıp sonucu gösterir."""
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .model import Kutuphane
from .rapor import (
    Satir,
    UyeBulunamadi,
    gecikenler,
    json_yaz,
    toplam_ceza,
    tum_oduncler,
    uye_cezasi,
)
from .veri import VeriHatasi

ODUNC_SUTUNLARI = ("Üye", "Ad", "Kitap", "Alış", "Gecikme (gün)", "Ceza (TL)")


class Pencere:
    """Ana pencere ve düğmelerin davranışları."""

    def __init__(self, kok: tk.Tk, kutuphane: Kutuphane, bugun: date) -> None:
        self.kok = kok
        self.kutuphane = kutuphane
        self.tarih = tk.StringVar(value=bugun.isoformat())
        self.uye_id = tk.StringVar()
        self.durum = tk.StringVar()
        self.gorunum = self.gecikenleri_goster  # Yenile düğmesi bunu tekrarlar

        kok.title("Kütüphane Yönetim Aracı")
        kok.geometry("900x420")

        ust = ttk.Frame(kok, padding=8)
        ust.pack(fill="x")
        ttk.Label(ust, text="Tarih (YYYY-AA-GG):").pack(side="left")
        ttk.Entry(ust, textvariable=self.tarih, width=12).pack(side="left", padx=4)
        ttk.Button(ust, text="Yenile", command=lambda: self.gorunum()).pack(side="left")
        for metin, komut in (
            ("Kitaplar", self.kitaplari_goster),
            ("Üyeler", self.uyeleri_goster),
            ("Tüm Ödünçler", self.tumunu_goster),
            ("Gecikenler", self.gecikenleri_goster),
        ):
            ttk.Button(ust, text=metin, command=komut).pack(side="right", padx=2)

        alt = ttk.Frame(kok, padding=8)
        alt.pack(side="bottom", fill="x")
        ttk.Label(alt, text="Üye ID:").pack(side="left")
        ttk.Entry(alt, textvariable=self.uye_id, width=8).pack(side="left", padx=4)
        ttk.Button(alt, text="Ceza Hesapla", command=self.ceza_goster).pack(side="left")
        ttk.Button(alt, text="JSON Kaydet", command=self.json_kaydet).pack(side="right")

        ttk.Label(kok, textvariable=self.durum, padding=(8, 0)).pack(
            side="bottom", anchor="w"
        )

        self.tablo = ttk.Treeview(kok, show="headings")
        self.tablo.pack(fill="both", expand=True, padx=8)

        self.gecikenleri_goster()

    def secili_tarih(self) -> date | None:
        """Tarih kutusunu okur; biçim yanlışsa uyarır ve None döndürür."""
        try:
            return date.fromisoformat(self.tarih.get().strip())
        except ValueError:
            messagebox.showerror("Hata", "Tarih YYYY-AA-GG biçiminde olmalı.")
            return None

    def tabloyu_doldur(self, sutunlar: tuple, satirlar: list[tuple], not_: str) -> None:
        """Tabloyu verilen sütun ve satırlarla yeniden çizer."""
        self.tablo.delete(*self.tablo.get_children())
        self.tablo["columns"] = sutunlar
        for sutun in sutunlar:
            self.tablo.heading(sutun, text=sutun)
            self.tablo.column(sutun, width=120)
        for satir in satirlar:
            self.tablo.insert("", "end", values=satir)
        self.durum.set(f"{not_} | Atlanan bozuk satır: {self.kutuphane.atlanan}")

    def oduncleri_goster(self, satirlar: list[Satir]) -> None:
        """Ödünç satırlarını toplam cezayla birlikte gösterir."""
        degerler = [
            (s.uye_id, s.uye_adi, s.kitap, s.alis_tarihi, s.gecikme, s.ceza)
            for s in satirlar
        ]
        self.tabloyu_doldur(
            ODUNC_SUTUNLARI,
            degerler,
            f"{len(satirlar)} kayıt, toplam ceza: {toplam_ceza(satirlar)} TL",
        )

    def gecikenleri_goster(self) -> None:
        """Gecikenler listesini açar."""
        self.gorunum = self.gecikenleri_goster
        if bugun := self.secili_tarih():
            self.oduncleri_goster(gecikenler(self.kutuphane, bugun))

    def tumunu_goster(self) -> None:
        """Bütün ödünçleri açar."""
        self.gorunum = self.tumunu_goster
        if bugun := self.secili_tarih():
            self.oduncleri_goster(tum_oduncler(self.kutuphane, bugun))

    def uyeleri_goster(self) -> None:
        """Üye listesini açar."""
        self.gorunum = self.uyeleri_goster
        satirlar = [(u.uye_id, u.ad) for u in self.kutuphane.uyeler.values()]
        self.tabloyu_doldur(("Üye", "Ad"), satirlar, f"{len(satirlar)} üye")

    def kitaplari_goster(self) -> None:
        """Kitap listesini açar."""
        self.gorunum = self.kitaplari_goster
        satirlar = [
            (k.kitap_id, k.baslik, k.yazar, k.yil)
            for k in self.kutuphane.kitaplar.values()
        ]
        self.tabloyu_doldur(
            ("Kitap ID", "Başlık", "Yazar", "Yıl"), satirlar, f"{len(satirlar)} kitap"
        )

    def ceza_goster(self) -> None:
        """Yazılan üyenin toplam cezasını bir bilgi kutusunda gösterir."""
        bugun = self.secili_tarih()
        if not bugun:
            return
        uye_id = self.uye_id.get().strip().upper()
        try:
            tutar = uye_cezasi(self.kutuphane, uye_id, bugun)
        except UyeBulunamadi as hata:
            messagebox.showerror("Hata", str(hata))
            return
        ad = self.kutuphane.uyeler[uye_id].ad
        messagebox.showinfo("Ceza", f"{uye_id} {ad}\nToplam ceza: {tutar} TL")

    def json_kaydet(self) -> None:
        """Dosya yeri sorup gecikme raporunu JSON olarak kaydeder."""
        bugun = self.secili_tarih()
        if not bugun:
            return
        yol = filedialog.asksaveasfilename(
            defaultextension=".json",
            initialfile="rapor.json",
            filetypes=[("JSON", "*.json")],
        )
        if not yol:
            return
        try:
            json_yaz(self.kutuphane, bugun, Path(yol))
        except VeriHatasi as hata:
            messagebox.showerror("Hata", str(hata))
            return
        self.durum.set(f"Rapor yazıldı: {yol}")


def arayuzu_baslat(kutuphane: Kutuphane, bugun: date) -> None:
    """Pencereyi açar ve kapanana kadar çalıştırır."""
    kok = tk.Tk()
    Pencere(kok, kutuphane, bugun)
    kok.mainloop()
