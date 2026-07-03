kutuphane_takip

Basit bir kutuphane odunc takip sistemi. Python + SQLite kullaniyor, harici kutuphane gerekmiyor.

kitap ekleyebiliyorsun, uye ekleyebiliyorsun, odunc verip iade alabiliyorsun. gecikmis kitaplari da listeleyebiliyor.

calistirma

python kutuphane.py

ilk calistirmada kutuphane.db diye bir dosya olusuyor otomatik, tablolar da oradan kuruluyor.

menu acilinca 1-8 arasi secim yapip devam ediyorsun.

tablolar


kitaplar (baslik, yazar, adet)
uyeler (ad, soyad, telefon)
odunc_kayitlari (hangi kitap kimde, ne zaman alindi, son teslim tarihi, iade edildi mi)


odunc verirken 14 gun sure taniyor, suresi gecmis ve iade edilmemis kitaplar gecikmis sayiliyor.

neden yaptim

SQL pratigi yapmak icin yazdim, tek dosyada CRUD islemleri var (ekle,listele,guncelle,sil mantigi).
