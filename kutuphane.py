import sqlite3
from datetime import datetime, timedelta

DB_ADI = "kutuphane.db"


def baglan():
    conn = sqlite3.connect(DB_ADI)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def tablolari_kur():
    conn = baglan()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS kitaplar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            baslik TEXT NOT NULL,
            yazar TEXT NOT NULL,
            toplam_adet INTEGER NOT NULL,
            mevcut_adet INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS uyeler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad TEXT NOT NULL,
            soyad TEXT NOT NULL,
            telefon TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS odunc_kayitlari (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kitap_id INTEGER NOT NULL,
            uye_id INTEGER NOT NULL,
            odunc_tarihi TEXT NOT NULL,
            son_teslim_tarihi TEXT NOT NULL,
            iade_tarihi TEXT,
            FOREIGN KEY (kitap_id) REFERENCES kitaplar(id),
            FOREIGN KEY (uye_id) REFERENCES uyeler(id)
        )
    """)

    conn.commit()
    conn.close()


def kitap_ekle(baslik, yazar, adet):
    conn = baglan()
    conn.execute(
        "INSERT INTO kitaplar (baslik, yazar, toplam_adet, mevcut_adet) VALUES (?, ?, ?, ?)",
        (baslik, yazar, adet, adet)
    )
    conn.commit()
    conn.close()


def uye_ekle(ad, soyad, telefon):
    conn = baglan()
    conn.execute(
        "INSERT INTO uyeler (ad, soyad, telefon) VALUES (?, ?, ?)",
        (ad, soyad, telefon)
    )
    conn.commit()
    conn.close()


def kitaplari_listele():
    conn = baglan()
    cur = conn.execute("SELECT id, baslik, yazar, mevcut_adet, toplam_adet FROM kitaplar ORDER BY baslik")
    satirlar = cur.fetchall()
    conn.close()
    return satirlar


def uyeleri_listele():
    conn = baglan()
    cur = conn.execute("SELECT id, ad, soyad, telefon FROM uyeler ORDER BY ad")
    satirlar = cur.fetchall()
    conn.close()
    return satirlar


def kitap_odunc_ver(kitap_id, uye_id, gun=14):
    conn = baglan()
    cur = conn.cursor()

    cur.execute("SELECT mevcut_adet FROM kitaplar WHERE id = ?", (kitap_id,))
    sonuc = cur.fetchone()

    if sonuc is None:
        conn.close()
        return "Kitap bulunamadi."

    if sonuc[0] <= 0:
        conn.close()
        return "Bu kitaptan mevcut kopya yok."

    bugun = datetime.now().strftime("%Y-%m-%d")
    son_tarih = (datetime.now() + timedelta(days=gun)).strftime("%Y-%m-%d")

    cur.execute(
        "INSERT INTO odunc_kayitlari (kitap_id, uye_id, odunc_tarihi, son_teslim_tarihi) VALUES (?, ?, ?, ?)",
        (kitap_id, uye_id, bugun, son_tarih)
    )
    cur.execute("UPDATE kitaplar SET mevcut_adet = mevcut_adet - 1 WHERE id = ?", (kitap_id,))

    conn.commit()
    conn.close()
    return f"Odunc verildi. Son teslim tarihi: {son_tarih}"


def kitap_iade_al(odunc_id):
    conn = baglan()
    cur = conn.cursor()

    cur.execute("SELECT kitap_id, iade_tarihi FROM odunc_kayitlari WHERE id = ?", (odunc_id,))
    sonuc = cur.fetchone()

    if sonuc is None:
        conn.close()
        return "Kayit bulunamadi."

    if sonuc[1] is not None:
        conn.close()
        return "Bu kitap zaten iade edilmis."

    kitap_id = sonuc[0]
    bugun = datetime.now().strftime("%Y-%m-%d")

    cur.execute("UPDATE odunc_kayitlari SET iade_tarihi = ? WHERE id = ?", (bugun, odunc_id))
    cur.execute("UPDATE kitaplar SET mevcut_adet = mevcut_adet + 1 WHERE id = ?", (kitap_id,))

    conn.commit()
    conn.close()
    return "Iade alindi."


def aktif_oduncleri_listele():
    conn = baglan()
    cur = conn.execute("""
        SELECT odunc_kayitlari.id, kitaplar.baslik, uyeler.ad, uyeler.soyad, odunc_kayitlari.son_teslim_tarihi
        FROM odunc_kayitlari
        JOIN kitaplar ON odunc_kayitlari.kitap_id = kitaplar.id
        JOIN uyeler ON odunc_kayitlari.uye_id = uyeler.id
        WHERE odunc_kayitlari.iade_tarihi IS NULL
        ORDER BY odunc_kayitlari.son_teslim_tarihi
    """)
    satirlar = cur.fetchall()
    conn.close()
    return satirlar


def gecikmis_kitaplari_listele():
    bugun = datetime.now().strftime("%Y-%m-%d")
    conn = baglan()
    cur = conn.execute("""
        SELECT odunc_kayitlari.id, kitaplar.baslik, uyeler.ad, uyeler.soyad, odunc_kayitlari.son_teslim_tarihi
        FROM odunc_kayitlari
        JOIN kitaplar ON odunc_kayitlari.kitap_id = kitaplar.id
        JOIN uyeler ON odunc_kayitlari.uye_id = uyeler.id
        WHERE odunc_kayitlari.iade_tarihi IS NULL AND odunc_kayitlari.son_teslim_tarihi < ?
        ORDER BY odunc_kayitlari.son_teslim_tarihi
    """, (bugun,))
    satirlar = cur.fetchall()
    conn.close()
    return satirlar


def menu():
    print("""
1) Kitap ekle
2) Uye ekle
3) Kitaplari listele
4) Uyeleri listele
5) Kitap odunc ver
6) Kitap iade al
7) Aktif oduncleri listele
8) Gecikmis kitaplari listele
0) Cikis
""")
    return input("Secim: ").strip()


def calistir():
    tablolari_kur()

    while True:
        secim = menu()

        if secim == "1":
            baslik = input("Baslik: ").strip()
            yazar = input("Yazar: ").strip()
            adet = int(input("Adet: ").strip())
            kitap_ekle(baslik, yazar, adet)
            print("Kitap eklendi.\n")

        elif secim == "2":
            ad = input("Ad: ").strip()
            soyad = input("Soyad: ").strip()
            telefon = input("Telefon: ").strip()
            uye_ekle(ad, soyad, telefon)
            print("Uye eklendi.\n")

        elif secim == "3":
            for kid, baslik, yazar, mevcut, toplam in kitaplari_listele():
                print(f"{kid}: {baslik} - {yazar} ({mevcut}/{toplam} musait)")
            print()

        elif secim == "4":
            for uid, ad, soyad, telefon in uyeleri_listele():
                print(f"{uid}: {ad} {soyad} - {telefon}")
            print()

        elif secim == "5":
            kitap_id = int(input("Kitap ID: ").strip())
            uye_id = int(input("Uye ID: ").strip())
            print(kitap_odunc_ver(kitap_id, uye_id))
            print()

        elif secim == "6":
            odunc_id = int(input("Odunc kayit ID: ").strip())
            print(kitap_iade_al(odunc_id))
            print()

        elif secim == "7":
            for oid, baslik, ad, soyad, son_tarih in aktif_oduncleri_listele():
                print(f"{oid}: {baslik} - {ad} {soyad} (son teslim: {son_tarih})")
            print()

        elif secim == "8":
            gecikmisler = gecikmis_kitaplari_listele()
            if not gecikmisler:
                print("Gecikmis kitap yok.\n")
            for oid, baslik, ad, soyad, son_tarih in gecikmisler:
                print(f"{oid}: {baslik} - {ad} {soyad} (son teslim: {son_tarih})")
            print()

        elif secim == "0":
            print("Cikis yapiliyor.")
            break

        else:
            print("Gecersiz secim.\n")


if __name__ == "__main__":
    calistir()
