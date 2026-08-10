<div align="center">
  <img src="mimari.png" alt="Agentic AI Mimari Şeması" width="800"/>
  <h1>☕ Aydın Kafe - Agentic AI</h1>
  <p><em>Filtre Kahve Fiyat Karşılaştırma Ajanı</em></p>

  ![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
  ![Playwright](https://img.shields.io/badge/Playwright-Web%20Scraping-green.svg)
  ![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-orange.svg)
  ![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey.svg)
</div>

Bu proje, **Aydın Efeler'deki** en iyi kafeleri bulup menülerindeki filtre kahve (V60, Chemex, Batch Brew vb.) fiyatlarını tamamen otonom bir şekilde araştıran, karşılaştıran ve raporlayan bir **Agentic AI (Otonom Yapay Zeka Ajanı)** uygulamasıdır.

## 🧠 Reasoning (Akıl Yürütme) ve Agentic AI Nedir?

Bu projenin temelinde yatan en önemli kavram **Reasoning (Akıl Yürütme)** yeteneğidir. 

Standart bir LLM'e (Büyük Dil Modeli) "Aydın'daki en ucuz filtre kahve nerede?" diye sorduğunuzda ezberlenmiş veya halüsinasyon verilerle cevap verebilir. Ancak **Agentic AI**, "Reasoning" becerisini kullanarak karmaşık bir problemi insan gibi alt adımlara böler:

1. **Düşünme ve Planlama:** Ajanımız önce "Aydın'daki kafeleri bulmalıyım" diyerek OpenStreetMap (Overpass API) veritabanına bağlanır.
2. **Araç Kullanımı (Tool Use) & Fallback (B Planı):** Kafelerin menülerini bulmak için Google'ı kullanır. Eğer Google'dan engel (Rate Limit) yerse, *akıl yürüterek* doğrudan Foursquare veya TripAdvisor linkleri üretir.
3. **Web Gezgini (Playwright):** Ürettiği linklere arka planda kendi kendine girer, sayfanın JavaScript ile tamamen yüklenmesini bekler, sayfayı insan gibi okur ve kazır.
4. **Çıkarım ve Karar Verme:** Okuduğu binlerce kelimelik HTML yığını arasından sadece "Filtre Kahve"yi bulur (Espresso veya Latte'yi atlar).
5. **Sentezleme (Synthesis):** Veritabanından eski kayıtları kontrol eder, yeni verilerle karşılaştırır, en ucuz seçeneğin yüzdesel avantajını hesaplar ve nihai tabloyu çıkarır.

İşte bu otonom problem çözme sürecine **Reasoning** diyoruz!

---

## 🚀 Proje Mimarisi (V4)

* **SQLite:** API limitlerini korumak için çekilen kafe verilerini yerel olarak önbellekler.
* **OpenStreetMap (Overpass API):** Belirlenen bounding box (koordinat) içindeki işletmeleri saptar.
* **Google Search & Playwright (Web Crawler):** İnternet sitelerine "headless Chromium" (gizli tarayıcı) ile girerek JavaScript tabanlı kısıtlamaları aşar.
* **OpenAI API (`gpt-4o-mini`):** Pydantic tabanlı "Structured Output" mimarisiyle, sitelerden kazınan karmaşık metinleri %100 doğrulukla JSON formatına çevirir.

## 📂 Proje Yapısı

```text
├── main.py             # Ajanın ve tarayıcının çalıştığı ana Python dosyası
├── requirements.txt    # Kurulması gereken bağımlılıklar
├── .env.example        # Örnek ortam değişkenleri dosyası
├── .gitignore          # Güvenlik için git harici tutulanlar
└── README.md           # Proje dokümantasyonu
```

## 🛠️ Kurulum ve Çalıştırma

**1. Depoyu Klonlayın ve Bağımlılıkları Kurun:**
```bash
git clone https://github.com/KULLANICI_ADINIZ/aydin-kafe-agentic-ai.git
cd aydin-kafe-agentic-ai
pip install -r requirements.txt
```

**2. Playwright (Web Tarayıcısı) Motorunu Kurun:**
```bash
python -m playwright install chromium
```

**3. API Anahtarınızı Tanımlayın:**
Proje dizininde `.env` isimli bir dosya oluşturun ve içine OpenAI anahtarınızı ekleyin (Bunu asla GitHub'a yüklemeyin, `.gitignore` dosyasında engellenmiştir):
```env
OPENAI_API_KEY=sk-proj-sizin_api_anahtariniz
```

**4. Ajanı Başlatın:**
```bash
python main.py
```

## 📊 Örnek Çıktı Tablosu

```text
================================================================================
FİLTRE KAHVE FİYAT KARŞILAŞTIRMASI (PLAYWRIGHT ONAYLI)
================================================================================
| Sıra | Kafe                 | Filtre Kahve    | Fiyat           | Menü Kaynağı                        |
|------|----------------------|-----------------|-----------------|-------------------------------------|
| 1    | Sors Coffee Roastery | V60             | 120 TL          | https://foursquare.com/explore...   |
| 2    | Muzip Cafe           | Filtre Kahve    | 140 TL          | https://tripadvisor.com.tr/Sear...  |
| 3    | Dali Coffee Co.      | Filter Coffee   | 160 TL          | https://dalicoffee.co               |

### Sonuç
* En ucuz filtre kahve: **Sors Coffee Roastery — 120.0 TL**
* En pahalı filtre kahve: **Dali Coffee Co. — 160.0 TL**
* Fiyat farkı: **40 TL**
* En ucuz seçenek, en pahalı seçeneğe göre **%25 daha ucuz.**
================================================================================
```

---
> **Uyarı:** Sıkıştırılmış zaman dilimlerinde Google Arama'ya çok fazla istek atıldığında HTTP 429 (Rate Limit) yenebilir. Kodda bu durum için *fallback (yedek)* senaryosu yazılmıştır. Meydana gelirse ajan, taramaya kendi ürettiği TripAdvisor linklerinden devam eder.

---
*Bu proje, Agentic Workflow ve Reasoning kavramlarının gücünü göstermek amacıyla tasarlanmıştır.*
