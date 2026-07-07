"""
Gemini API ile PDF Belgesi Özetleme Uygulaması
==============================================

Ödevin Amacı:
    Bu uygulamanın amacı, Python üzerinden Google Gemini API'sini kullanarak
    herhangi bir PDF belgesinin içeriğini okumak ve bu belgeyi Türkçe olarak,
    belirli alt başlıklar (amaç, ana maddeler, sonuçlar, dikkat edilecek hususlar)
    altında tutarlı ve yapılandırılmış şekilde özetlemektir.

Adımlar:
    1. Gerekli kütüphaneleri (os, sys, pypdf, dotenv, google-genai) içeriye aktar.
    2. .env dosyasından GEMINI_API_KEY ve model yapılandırmasını güvenli bir şekilde oku.
    3. Kullanıcıdan veya komut satırından hedef PDF dosyasının yolunu al.
    4. pypdf kütüphanesi ile PDF dosyasındaki sayfaların metinlerini ayrıştır ve birleştir.
    5. Metin okuma sırasında olası hataları (dosya bulunamaması, bozuk dosya vb.) yakala.
    6. Gemini API için düşük temperature (tutarlılık için) ve sistem mesajı içeren modeli yapılandır.
    7. PDF metnini ve yapılandırılmış özet talimatlarını (prompt) Gemini modeline gönder.
    8. Gelen yanıtı ve token kullanım bilgilerini terminalde düzenli ve estetik bir formatta göster.

Gereksinimler ve Kurulum (Pip Kurulumları):
    Bu uygulamanın çalışması için aşağıdaki kütüphanelerin kurulması gerekmektedir:
    
    $ pip install google-genai python-dotenv pypdf

    Not: google-genai, Google'ın en güncel resmi Python SDK'sıdır.
"""

import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pypdf import PdfReader, errors


def api_ayarlarini_yukle():
    """
    .env dosyasından API anahtarını ve model adını okur.
    API anahtarı bulunamazsa kullanıcıya anlaşılır bir hata gösterir ve programı sonlandırır.
    """
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("\n[HATA] GEMINI_API_KEY bulunamadı!")
        print("Lütfen projenin ana dizininde bir '.env' dosyası oluşturun ve içerisine:")
        print("GEMINI_API_KEY=izin_api_anahtarınız\nşeklinde API anahtarınızı ekleyin.\n")
        sys.exit(1)
        
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    return api_key, model_name


def pdf_metnini_oku(pdf_yolu):
    """
    Verilen dosya yolundaki PDF belgesini okur ve sayfalardaki metinleri birleştirerek döndürür.
    Herhangi bir okuma hatasında (dosya yok, bozuk, şifreli vb.) açıklayıcı mesaj gösterip programı durdurur.
    """
    if not os.path.exists(pdf_yolu):
        print(f"\n[HATA] '{pdf_yolu}' konumunda PDF dosyası bulunamadı!")
        print("Lütfen dosya yolunu ve adını kontrol ederek tekrar deneyiniz.\n")
        sys.exit(1)

    print(f"\n[BİLGİ] '{pdf_yolu}' dosyası okunuyor...")
    
    try:
        reader = PdfReader(pdf_yolu)
        
        if len(reader.pages) == 0:
            print(f"\n[HATA] '{pdf_yolu}' dosyası boş görünüyor (sayfa bulunamadı).\n")
            sys.exit(1)
            
        tam_metin = ""
        for sayfa_no, sayfa in enumerate(reader.pages, start=1):
            sayfa_metni = sayfa.extract_text()
            if sayfa_metni:
                tam_metin += f"\n--- Sayfa {sayfa_no} ---\n" + sayfa_metni
                
        # Eğer PDF tarama (scanned) bir görselden ibaretse metin çıkmayabilir
        if not tam_metin.strip():
            print(f"\n[HATA] '{pdf_yolu}' dosyasından metin çıkarılamadı!")
            print("Belge sadece tarama görsellerinden oluşuyor olabilir veya metin katmanı içermiyor.\n")
            sys.exit(1)
            
        print(f"[BAŞARILI] Toplam {len(reader.pages)} sayfa ve {len(tam_metin)} karakter metin başarıyla okundu.")
        return tam_metin

    except errors.PdfReadError:
        print(f"\n[HATA] '{pdf_yolu}' dosyası bozuk veya geçerli bir PDF formatında değil formatta!\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n[HATA] PDF okuma sırasında beklenmeyen bir hata oluştu: {str(e)}\n")
        sys.exit(1)


def belge_ozeti_uret(client, model_name, pdf_metni):
    """
    Okunan PDF metnini, özel tasarlanmış sistem talimatı ve düşük temperature ayarı ile
    Gemini modeline gönderir, yapılandırılmış Türkçe belge özeti alır.
    """
    print("[BİLGİ] Gemini API'ye istek gönderiliyor ve özet oluşturuluyor (bu işlem birkaç saniye sürebilir)...")
    
    # 1. Sistem Talimatı (System Instruction)
    sistem_mesaji = (
        "Sen uzman bir belge analiz ve özetleme asistanısın. Görevin, verilen metni dikkatlice "
        "analiz edip Türkçe olarak eksiksiz, tarafsız, anlaşılır ve profesyonel bir özet çıkarmaktır. "
        "Özet oluştururken halüsinasyon (metinde olmayan bilgiyi uydurma) yapmaktan kesinlikle kaçın."
    )
    
    # 2. Model Parametrelerinin Bilinçli Ayarlanması
    # Ödev İsteri: temperature değerini düşük tutarak daha tutarlı ve olgusal (factual) bir özet üretme.
    yapilandirma = types.GenerateContentConfig(
        system_instruction=sistem_mesaji,
        temperature=0.2,       # Düşük sıcaklık: Yaratıcılıktan ziyade tutarlılık, netlik ve gerçekliğe odaklanır
        top_p=0.8,             # Kelime seçimlerinde en olası %80'lik kümeye odaklan
        max_output_tokens=2048 # Kapsamlı ve detaylı bir özet için yeterli çıktı kapasitesi
    )
    
    # 3. Prompt (İstem) Hazırlığı - Ödevde İstenen Zorunlu Bölümler
    prompt = f"""
Aşağıda bir PDF belgesinin tam metni verilmiştir. Lütfen bu belgeyi dikkatlice okuyarak aşağıdaki
4 ana bölümden oluşan yapılandırılmış, Markdown formatında düzenli bir Türkçe özet hazırla:

### 📌 Belgenin Kısa Amacı
Belgenin neden yazıldığını, ana konusunu ve hedef kitlesini 2-3 cümle ile özetle.

### 📝 Ana Maddeler
Belgede öne çıkan en önemli fikirleri, verileri ve bulguları maddeler halinde sırala.

### 🎯 Önemli Sonuçlar veya Kararlar
Belgede ulaşılan sonuçları, alınan kararları veya önerilen aksiyon adımlarını belirt.

### ⚠️ Dikkat Edilmesi Gereken Noktalar
Belgede vurgulanan riskler, uyarilar, istisnalar veya özel olarak dikkat edilmesi gereken hususları yaz (eğer belirgin bir uyarı yoksa metindeki en kritik hassas noktaları vurgula).

--- BELGE METNİ ---
{pdf_metni}
    """
    
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=yapilandirma
        )
        return response
    except Exception as e:
        print(f"\n[HATA] Gemini API çağrısı sırasında bir hata oluştu: {str(e)}\n")
        sys.exit(1)


def terminalde_duzenli_goster(response, pdf_yolu):
    """
    Gemini modelinden gelen cevabı ve token kullanım istatistiklerini terminalde
    okunabilir, estetik ve düzenli bir şekilde listeler.
    """
    cizgi_kalin = "=" * 75
    cizgi_ince = "-" * 75
    
    print("\n" + cizgi_kalin)
    print(f" 📄 BELGE ÖZETİ RAPORU : {os.path.basename(pdf_yolu)}")
    print(cizgi_kalin + "\n")
    
    if response and response.text:
        print(response.text.strip())
    else:
        print("[UYARI] Modelden boş veya geçersiz bir yanıt döndü.")
        
    print("\n" + cizgi_ince)
    
    # Token kullanım istatistikleri (varsa)
    if hasattr(response, "usage_metadata") and response.usage_metadata:
        girdi = response.usage_metadata.prompt_token_count or 0
        cikti = response.usage_metadata.candidates_token_count or 0
        toplam = response.usage_metadata.total_token_count or (girdi + cikti)
        print(f" 📊 Token İstatistikleri: Girdi: {girdi} | Çıktı: {cikti} | Toplam: {toplam}")
    print(cizgi_kalin + "\n")


def main():
    # 1. API ve Model Ayarlarını Yükle
    api_key, model_name = api_ayarlarini_yukle()
    client = genai.Client(api_key=api_key)
    
    # 2. PDF Dosya Yolunu Belirle (Komut satırı argümanı veya terminal girdisi)
    if len(sys.argv) > 1:
        pdf_yolu = sys.argv[1]
    else:
        print("=" * 75)
        print(" 🤖 GEMİNİ API İLE PDF BELGE ÖZETLEME ASİSTANI")
        print("=" * 75)
        varsayilan_pdf = "ornek_belge.pdf"
        girdi = input(f"Lütfen özetlemek istediğiniz PDF dosyasının yolunu girin\n[Varsayılan '{varsayilan_pdf}' için doğrudan ENTER'a basın]: ").strip()
        pdf_yolu = girdi if girdi else varsayilan_pdf
        
    # 3. PDF Metnini Oku
    pdf_metni = pdf_metnini_oku(pdf_yolu)
    
    # 4. Belge Özetini Üret
    response = belge_ozeti_uret(client, model_name, pdf_metni)
    
    # 5. Özeti Terminalde Göster
    terminalde_duzenli_goster(response, pdf_yolu)


if __name__ == "__main__":
    main()


# ==============================================================================
# UYGULAMANIN ÇALIŞTIRILMASI (NASIL ÇALIŞTIRILIR?):
# ==============================================================================
# 1. Yöntem (Etkileşimli Mod):
#    Terminalde doğrudan aşağıdaki komutu çalıştırın. Program size hangi PDF dosyasını
#    özetlemek istediğinizi soracak; ENTER'a basarsanız varsayılan 'ornek_belge.pdf' özetlenecektir:
#    
#    $ python assignment_gemini_document_summary.py
#
# 2. Yöntem (Argüman Verecek Çalıştırma):
#    Komut satırından doğrudan hedef PDF dosyasının yolunu vererek çalıştırabilirsiniz:
#
#    $ python assignment_gemini_document_summary.py ornek_belge.pdf
#    $ python assignment_gemini_document_summary.py /dosya/yolu/rapor.pdf
# ==============================================================================
