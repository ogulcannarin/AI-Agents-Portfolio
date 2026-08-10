import os
import sqlite3
import requests
from googlesearch import search
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
from playwright.sync_api import sync_playwright

# Load environment variables (API Key)
load_dotenv()

DB_NAME = "aydin_cafes.db"

# LLM için Yapılandırılmış Çıktı (Structured Output) Sınıfı
class CafeInfo(BaseModel):
    coffee_name: str = Field(description="Filtre kahve ürün adı (Filtre Kahve, V60, vb.)")
    price: str = Field(description="Fiyatı (örn: 140 TL) veya bulamazsan 'Fiyat bulunamadı'")
    source: str = Field(description="Fiyatın bulunduğu kaynak (URL veya site adı)")
    menu_date: str = Field(description="Menü/Fiyat güncellik bilgisi (örn: 2024, Güncel, vb.)")

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS cafes (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS prices (id INTEGER PRIMARY KEY AUTOINCREMENT, cafe_id INTEGER NOT NULL, coffee_name TEXT, price TEXT, source TEXT, menu_date TEXT, last_updated DATETIME, FOREIGN KEY(cafe_id) REFERENCES cafes(id))''')
    conn.commit()
    conn.close()

def get_or_fetch_cafes():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM cafes")
    saved_cafes = cursor.fetchall()
    
    if saved_cafes:
        print("Veritabanından kafeler yükleniyor...")
        conn.close()
        return saved_cafes
        
    print("Veritabanı boş. Aydın Efeler'deki kafeler aranıyor (OpenStreetMap)...")
    overpass_url = "http://overpass-api.de/api/interpreter"
    overpass_query = """
    [out:json];
    node["amenity"="cafe"](37.8300,27.8200,37.8550,27.8550);
    out 50;
    """
    
    cafes = []
    try:
        response = requests.post(overpass_url, data={'data': overpass_query}, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        for element in data.get('elements', []):
            tags = element.get('tags', {})
            if 'name' in tags:
                name = tags['name']
                if name not in cafes:
                    cafes.append(name)
    except Exception as e:
        print(f"Overpass API hatasi: {e}. Yedek kafeler kullaniliyor.")
        cafes = ["Dali Coffee", "Buff Brew", "The Company Coffee"]
                
    selected_cafes = cafes[:3] if len(cafes) >= 3 else cafes
    for name in selected_cafes:
        cursor.execute("INSERT OR IGNORE INTO cafes (name) VALUES (?)", (name,))
        
    conn.commit()
    cursor.execute("SELECT id, name FROM cafes")
    new_saved_cafes = cursor.fetchall()
    conn.close()
    
    print(f"Bulunan ve veritabanına kaydedilen kafeler: {', '.join([c[1] for c in new_saved_cafes])}\n")
    return new_saved_cafes

def fetch_url_content_playwright(browser, url):
    """Playwright kullanarak URL'ye gider, sayfanın yüklenmesini bekler ve metni çeker."""
    try:
        page = browser.new_page()
        page.set_default_timeout(10000) # 10 saniye zaman aşımı
        # networkidle sayfanın tamamen yüklendiğinden (JS vs.) emin olmak içindir
        page.goto(url, wait_until="domcontentloaded")
        
        # Sayfanın text içeriğini alıyoruz
        text = page.evaluate("document.body.innerText")
        page.close()
        
        # Çok uzun metinleri kısalt
        if text:
            return text[:4000]
        return ""
    except Exception as e:
        print(f"  URL okunamadı ({url}): {e}")
        return ""

def crawl_cafe_info(browser, cafe_name):
    """Google'da arama yapıp çıkan sitelerin içine girerek bilgi toplar."""
    print(f"{cafe_name} için web'de menü taranıyor (Playwright ile Dinamik Tarama)...")
    query = f"{cafe_name} Aydın Efeler filtre kahve fiyat menü"
    aggregated_text = ""
    
    try:
        urls = list(search(query, num_results=3, sleep_interval=2))
    except:
        urls = []
        
    if not urls:
        # Google arama engeline (429 Rate Limit) takıldıysak doğrudan mekan arama linkleri üret
        slug = cafe_name.replace(" ", "%20")
        urls = [
            f"https://www.tripadvisor.com.tr/Search?q={slug}%20Aydin",
            f"https://foursquare.com/explore?q={slug}&near=Aydin"
        ]
        print("  -> Google Arama limiti aşıldı, alternatif mekan sitelerine yönlendiriliyor...")
        
    try:
        
        for url in urls:
            print(f"  Geziliyor: {url}")
            content = fetch_url_content_playwright(browser, url)
            if content:
                aggregated_text += f"\n\nKaynak: {url}\nİçerik:\n{content}"
                
    except Exception as e:
        print(f"Arama veya kazıma hatası ({cafe_name}): {e}")
        
    return aggregated_text

def extract_price_with_openai(client, cafe_name, search_text):
    prompt = f"""
    Sen bir yerel işletme ve menü araştırma ajanısın. 
    Aşağıda Playwright ile web'den dinamik kazınmış metinler bulunmaktadır. 
    "{cafe_name}" (Aydın Efeler'deki bir kafe) için "Filtre Kahve" 
    (V60, Chemex, Batch Brew vb. dahil; espresso, americano, latte HARİÇ) fiyatını bul.
    Net fiyat bulamazsan 'Fiyat bulunamadı' yaz. Asla fiyat uydurma.
    
    Web'den Kazınan Metinler:
    {search_text[:20000]} # Limit token
    """
    
    try:
        completion = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that extracts precise pricing information from search results."},
                {"role": "user", "content": prompt}
            ],
            response_format=CafeInfo,
            temperature=0.1
        )
        return completion.choices[0].message.parsed
    except Exception as e:
        print(f"LLM Hatası ({cafe_name}): {e}")
        return CafeInfo(coffee_name="Filtre Kahve", price="Fiyat bulunamadı", source="Bilinmiyor", menu_date="Bilinmiyor")

def save_price_to_db(cafe_id, parsed_info):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("DELETE FROM prices WHERE cafe_id = ?", (cafe_id,))
    cursor.execute('''
    INSERT INTO prices (cafe_id, coffee_name, price, source, menu_date, last_updated)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (cafe_id, parsed_info.coffee_name, parsed_info.price, parsed_info.source, parsed_info.menu_date, now))
    conn.commit()
    conn.close()

def get_all_prices():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
    SELECT c.name, p.coffee_name, p.price, p.source 
    FROM cafes c
    LEFT JOIN prices p ON c.id = p.cafe_id
    ''')
    data = cursor.fetchall()
    conn.close()
    return data

def display_results(results_data):
    print("\n" + "="*80)
    print("FİLTRE KAHVE FİYAT KARŞILAŞTIRMASI (PLAYWRIGHT ONAYLI)")
    print("="*80)
    print(f"| {'Sıra':<4} | {'Kafe':<20} | {'Filtre Kahve':<15} | {'Fiyat':<15} | {'Menü Kaynağı':<35} |")
    print(f"|{'-'*6}|{'-'*22}|{'-'*17}|{'-'*17}|{'-'*37}|")
    
    valid_prices = []
    invalid_prices = []
    
    for row in results_data:
        cafe_name, coffee_name, price, source = row
        coffee_name = coffee_name or "Bilinmiyor"
        price = price or "Bilinmiyor"
        source = source or "Bilinmiyor"
        
        display_source = source if len(source) <= 35 else source[:32] + "..."
        
        price_str = price.lower()
        if "bulunama" not in price_str and any(char.isdigit() for char in price_str):
            try:
                price_val = float(''.join(filter(str.isdigit, price_str)))
                valid_prices.append((cafe_name, coffee_name, price, display_source, price_val))
            except:
                invalid_prices.append((cafe_name, coffee_name, price, display_source))
        else:
            invalid_prices.append((cafe_name, coffee_name, price, display_source))
                
    valid_prices.sort(key=lambda x: x[4])
    
    idx = 1
    for item in valid_prices:
        print(f"| {idx:<4} | {item[0]:<20} | {item[1]:<15} | {item[2]:<15} | {item[3]:<35} |")
        idx += 1
        
    for item in invalid_prices:
        print(f"| {idx:<4} | {item[0]:<20} | {item[1]:<15} | {item[2]:<15} | {item[3]:<35} |")
        idx += 1
            
    print("\n### Sonuç")
    if len(valid_prices) >= 2:
        cheapest = valid_prices[0]
        most_expensive = valid_prices[-1]
        diff = most_expensive[4] - cheapest[4]
        percentage = (diff / most_expensive[4]) * 100
        print(f"* En ucuz filtre kahve: **{cheapest[0]} — {cheapest[2]}**")
        print(f"* En pahalı filtre kahve: **{most_expensive[0]} — {most_expensive[2]}**")
        print(f"* Fiyat farkı: **{diff:g} TL**")
        print(f"* En ucuz seçenek, en pahalı seçeneğe göre **%{percentage:.0f} daha ucuz.**")
    elif len(valid_prices) == 1:
        print(f"* Sadece bir kafede fiyat bulundu: **{valid_prices[0][0]} — {valid_prices[0][2]}**")
    else:
        print("* Maalesef hiçbir kafe için net bir filtre kahve fiyatı bulunamadı.")
        
    print("="*80 + "\n")

def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("HATA: OPENAI_API_KEY ortam değişkeni bulunamadı.")
        return

    init_db()
    client = OpenAI(api_key=api_key)

    cafes = get_or_fetch_cafes()
    if not cafes:
        return

    # Playwright'i başlat
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        for cafe_id, cafe_name in cafes:
            scraped_text = crawl_cafe_info(browser, cafe_name)
            if scraped_text:
                parsed_info = extract_price_with_openai(client, cafe_name, scraped_text)
                save_price_to_db(cafe_id, parsed_info)
                print(f"  -> {cafe_name} için fiyat güncellendi: {parsed_info.price}")
            else:
                print(f"UYARI: {cafe_name} için yeterli veri kazınamadı.")
                empty_info = CafeInfo(coffee_name="Filtre Kahve", price="Fiyat bulunamadı", source="Yok", menu_date="Yok")
                save_price_to_db(cafe_id, empty_info)
                
        browser.close()
            
    final_data = get_all_prices()
    if final_data:
        display_results(final_data)

if __name__ == "__main__":
    main()
