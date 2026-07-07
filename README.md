# 📄 Google Gemini API ile PDF Belgesi Özetleme Uygulaması

Bu proje, Google'ın en güncel resmi Python SDK'sı olan **`google-genai`** ve **`pypdf`** kütüphanesi kullanılarak geliştirilmiş, herhangi bir PDF belgesini yapay zeka desteğiyle okuyup Türkçe ve yapılandırılmış şekilde özetleyen bir Python uygulamasıdır.

Ödev projesi kapsamında geliştirilen bu uygulama; belge okuma, hata yönetimi, prompt mühendisliği ve token kullanımı analizi gibi en iyi yazılım pratiklerini barındırır.

---

## 📂 Proje İçeriği ve Dosyalar

Dizin içerisinde ödev kapsamındaki temel uygulama betikleri ve destekleyici dosyalar yer almaktadır:

* **[`BaranHaydar_gemini_belge_ozetleme.py`](file:///Users/baran/Desktop/kod/BaranHaydar_gemini_belge_ozetleme.py) & [`assignment_gemini_document_summary.py`](file:///Users/baran/Desktop/kod/assignment_gemini_document_summary.py)**
  * **Açıklama:** PDF belgesinden metin çıkaran, Gemini modeline özel prompt ve düşük temperature ayarı ile gönderen ve gelen yapılandırılmış özeti terminalde estetik bir formatta gösteren ana uygulama dosyalarıdır. Her iki dosya da aynı işlevselliğe ve çözüm yapısına sahiptir.
* **[`ornek_belge.pdf`](file:///Users/baran/Desktop/kod/ornek_belge.pdf)**
  * **Açıklama:** Uygulamanın test edilmesi ve çalıştırılması için dizinde hazır olarak sunulan örnek PDF dokümanı.
* **[`requirements.txt`](file:///Users/baran/Desktop/kod/requirements.txt)**
  * **Açıklama:** Projenin çalışması için ihtiyaç duyulan Python bağımlılıklarının listesi.

---

## ✨ Öne Çıkan Özellikler

1. **📄 Güçlü PDF Metin Ayrıştırma (`pypdf`):**
   * Verilen dosya yolundaki PDF belgesi sayfa sayfa taranarak metinleri birleştirilir.
   * Boş belgeler, bozuk dosyalar veya sadece tarama (görsel) içeren dosyalar için özel hata yakalama (exception handling) mekanizmaları devreye girer.

2. **🎯 Düşük Temperature ile Yüksek Tutarlılık:**
   * Yapay zekanın halüsinasyon (uydurma bilgi) üretmesini engellemek ve doğrudan belgedeki gerçeklere sadık kalmasını sağlamak amacıyla model temperature değeri **`0.2`** olarak yapılandırılmıştır.

3. **📌 Yapılandırılmış Türkçe Özet Çıktısı:**
   * Model, özel tasarlanmış sistem talimatları (System Instruction) sayesinde belgenin içeriğini karmaşık paragraf yığınları yerine şu net alt başlıklar altında özetler:
     * 📌 **Belgenin Temel Amacı**
     * 🔑 **Öne Çıkan Ana Maddeler**
     * 🏁 **Ulaşılan Sonuçlar**
     * ⚠️ **Dikkat Edilecek Hususlar ve İstisnalar**

4. **📊 Token Kullanımı Bilgilendirmesi:**
   * Özetleme işlemi tamamlandığında; girdi (prompt) ve çıktı (completion) token sayıları ile toplam harcanan token miktarı ekranda raporlanır.

---

## 🛠️ Kullanılan Teknolojiler ve Kütüphaneler

* **[Google GenAI SDK (`google-genai`)](https://pypi.org/project/google-genai/):** Google'ın en yeni ve resmi Gemini API Python SDK'sı.
* **[PyPDF](https://pypi.org/project/pypdf/):** PDF belgelerini okuma, sayfaları ayrıştırma ve metin çıkarma işlemleri için.
* **[Python-dotenv](https://pypi.org/project/python-dotenv/):** API anahtarı ve model ayarlarının (`.env`) güvenli bir şekilde yönetilmesi için.

---

## ⚙️ Kurulum ve Hazırlık

### 1. Dizin Konumuna Gidin
```bash
cd /Users/baran/Desktop/kod
```

### 2. Sanal Ortam (Virtual Environment) Oluşturun ve Aktif Edin
```bash
# MacOS / Linux için:
python3 -m venv venv
source venv/bin/activate

# Windows için:
python -m venv venv
venv\Scripts\activate
```

### 3. Gerekli Kütüphaneleri Yükleyin
```bash
pip install -r requirements.txt
```
*(Alternatif olarak doğrudan komutla yüklemek isterseniz: `pip install google-genai python-dotenv pypdf`)*

### 4. API Anahtarını Yapılandırın (`.env` Dosyası)
Google AI Studio üzerinden alacağınız API anahtarınızı tanımlamak için proje ana dizininde `.env` adında bir dosya oluşturun ve içine şu bilgileri ekleyin:
```env
GEMINI_API_KEY="AIzaSy...Sizin_Api_Anahtarınız..."
GEMINI_MODEL="gemini-2.5-flash"
```

---

## 🚀 Kullanım ve Çalıştırma

Terminal üzerinden uygulamanızı iki farklı şekilde çalıştırabilirsiniz:

### 1. Varsayılan Örnek Belgeyi (`ornek_belge.pdf`) Özetleme
Eğer komut satırında herhangi bir dosya yolu belirtmezseniz, uygulama otomatik olarak dizindeki `ornek_belge.pdf` dosyasını okuyarak özetler:
```bash
python BaranHaydar_gemini_belge_ozetleme.py
```
*Veya alternatif olarak:*
```bash
python assignment_gemini_document_summary.py
```

### 2. Kendi Seçtiğiniz Bir PDF Dosyasını Özetleme
İstediğiniz herhangi bir PDF dosyasının yolunu parametre olarak vererek özetleme yaptırabilirsiniz:
```bash
python BaranHaydar_gemini_belge_ozetleme.py /yol/dosya_adi.pdf
```
```bash
python assignment_gemini_document_summary.py C:\Belgeler\rapor.pdf
```

---

## 👨‍💻 Geliştirici Bilgileri ve Ödev Notu
Bu proje, **Baran Haydar** tarafından Gemini API PDF özetleme ödevi / çalışması kapsamında hazırlanmıştır. Kod içerisindeki tüm fonksiyonlar, sınıflar ve akışlar PEP8 standartlarına uygun olarak detaylı Türkçe dokümantasyonlar (docstring) ve yorum satırlarıyla açıklanmıştır.
