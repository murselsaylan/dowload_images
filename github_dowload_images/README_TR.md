# Asenkron Resim İndirici

`download_images.py`, elinizdeki izinli resim linklerini okuyup hepsini sırayla indiren basit bir komut satırı aracıdır.

## Ne İşe Yarar?
- Aynı anda birden fazla resmi indirir ve bekleme süresini kısaltır.
- Dosya adlarını otomatik temizler, URL'de isim yoksa uygun bir ad üretir.
- Aynı dosya varsa tekrar indirmez; yarım kalan çalışmayı yeniden başlatabilirsiniz.

## Gerekli Olanlar
- Python 3.9 veya üzeri
- `pip install -r requirements.txt` ile kurulan paketler

## Kurulum Adımları
```powershell
# (İsteğe bağlı) sanal ortam aç
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Gerekli paketleri kur
pip install -r requirements.txt
```

## URLs Dosyasını Hazırlama
`urls.txt` içinde her satıra bir resim adresi yazın. Yorum eklemek isterseniz satırı `#` ile başlatın.

Örnek içerik:
```
# Profil görselleri
https://site.com/img1.jpg
https://site.com/img2.png
```

## Temel Kullanım
Aşağıdaki komut Windows PowerShell üzerinde çalıştırılır:

```powershell
python download_images.py --urls urls.txt --out downloads --concurrency 16
```

### Diğer Terminal Komutları
- URL dosyasını farklı bir konumdan okumak:
  ```powershell
  python download_images.py --urls data\liste.txt --out downloads
  ```
- Çıktıyı farklı bir klasöre almak:
  ```powershell
  python download_images.py --out C:\img_cache
  ```
- Ağınız yavaşsa eşzamanlılığı düşürmek:
  ```powershell
  python download_images.py --concurrency 4
  ```

## Pexels API ile Arama
URL listeniz hazır değilse, `search_download.py` dosyası Pexels API üzerinden seçtiğiniz anahtar kelimeye göre görseller indirir.

1. https://www.pexels.com/api/ adresinden ücretsiz API anahtarınızı alın.
2. Anahtarınızı komut satırında `--key` parametresiyle paylaşın:

```powershell
python search_download.py "middle east woman" --count 2000 --out middle_east_women --key "PEXELS_API_ANAHTARINIZ"
```

Komut, sonuçları doğrudan belirttiğiniz klasöre kaydeder; ayrıca `urls.txt` oluşturmanıza gerek kalmaz. Pexels'in kota ve lisans kurallarına mutlaka uyun.

### İpucu Adımları
1. Önce birkaç URL ile test ederek dosyaların doğru yere indiğini kontrol edin.
2. Ağınız kaldırıyorsa `--concurrency` değerini 8-16 aralığında tutun.
3. Konsoldaki `[OK]` veya `[ERR]` mesajlarını takip ederek sorunlu linkleri hızlıca görün.

## Sorun Giderme
- **`URL file not found`** hatası alırsanız, `--urls` parametresiyle verdiğiniz yolu tekrar kontrol edin.
- **`failed after 3 retries`** mesajı, uzak sunucunun isteği yanıtlamadığını gösterir; URL'yi doğrulayın ve gerekiyorsa daha düşük `--concurrency` değeri deneyin.
- Windows üzerinde ek ayar gerekmez; betik uygun event loop politikasını kendi seçer.

## Hukuki Uyarı
Sadece indirme izni olan görselleri kullanın. Platformların kullanım şartlarına uyun ve otomasyona kapalı servisleri zorlamayın.
