from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from bs4 import BeautifulSoup
import pandas as pd
import re


def setup_driver():
    """Chrome driver'ı kurulum ayarları ile başlatır"""
    options = Options()
    #options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    # User agent ekle
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver


def temizle_fiyat(fiyat_text):
    """Fiyat metnini temizleyip float'a çevirir"""
    if not fiyat_text or fiyat_text.strip() == "":
        return 0.0

    # Sadece rakamları, virgül ve noktaları tut
    fiyat_temiz = re.sub(r'[^\d,.]', '', fiyat_text.strip())

    if not fiyat_temiz:
        return 0.0

    # Farklı formatları handle et
    try:
        # 1. Sadece rakam: "1234" -> 1234.0
        if ',' not in fiyat_temiz and '.' not in fiyat_temiz:
            return float(fiyat_temiz)

        # 2. Virgül varsa Türk formatı: "123,45" -> 123.45
        elif ',' in fiyat_temiz and '.' not in fiyat_temiz:
            parts = fiyat_temiz.split(',')
            if len(parts) == 2 and len(parts[1]) <= 2 and parts[1].isdigit():
                return float(parts[0] + '.' + parts[1])
            else:
                return float(fiyat_temiz.replace(',', ''))

        # 3. Nokta varsa Anglo formatı: "123.45" -> 123.45
        elif '.' in fiyat_temiz and ',' not in fiyat_temiz:
            parts = fiyat_temiz.split('.')
            if len(parts) == 2 and len(parts[1]) <= 2:
                return float(fiyat_temiz)
            else:
                return float(fiyat_temiz.replace('.', ''))

        # 4. Hem virgül hem nokta var
        else:
            son_virgul = fiyat_temiz.rfind(',')
            son_nokta = fiyat_temiz.rfind('.')

            if son_virgul > son_nokta:
                fiyat_temiz = fiyat_temiz.replace('.', '').replace(',', '.')
                return float(fiyat_temiz)
            else:
                fiyat_temiz = fiyat_temiz.replace(',', '')
                return float(fiyat_temiz)

    except (ValueError, AttributeError):
        try:
            sadece_rakamlar = re.sub(r'[^\d]', '', fiyat_text)
            if sadece_rakamlar:
                return float(sadece_rakamlar) / 100
        except:
            pass

    return 0.0


def normalize_text(text):
    """Türkçe karakterleri normalize eder ve küçük harfe çevirir"""
    if not text:
        return ""

    # Türkçe karakterleri değiştir
    replacements = {
        'ı': 'i', 'İ': 'i', 'ğ': 'g', 'Ğ': 'g', 'ü': 'u', 'Ü': 'u',
        'ş': 's', 'Ş': 's', 'ö': 'o', 'Ö': 'o', 'ç': 'c', 'Ç': 'c'
    }

    text_lower = text.lower().strip()
    for old, new in replacements.items():
        text_lower = text_lower.replace(old, new)

    return text_lower

# ... (diğer fonksiyonlarınız burada) ...

# GÜNCEL VE KAPSAMLI VERSİYON
def validate_field_value(field_name, value):
    """Her alan için değerin uygun olup olmadığını Regex ile kontrol eder (Daha profesyonel ve Kapsamlı)"""
    if not value or len(value.strip()) == 0:
        return False

    value_normalized = normalize_text(value)

    # ANA GÜNCELLEME: Tüm geri bildirimlere göre desenler zenginleştirildi.
    field_validators = {
        'Kapatıcılık': {
            'valid_patterns': [r'\b(tam|full|high|yuksek|yogun)\b', r'\b(orta|medium)\b',
                               r'\b(hafif|az|light|low|dusuk)\b'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'zor', 'krem', 'likit', 'stick', 'ml', 'gr', 'adet',
                                 'urun', 'fondoten']
        },
        'Cilt Tipi': {
            # GÜNCELLEME: "tüm cilt" gibi birleşik ifadeleri yakalamak için desen güçlendirildi.
            'valid_patterns': [r'\b(tum|butun|her|all)\s*cilt', r'\b(karma|kombine|mixed)\b', r'\b(yagili|oily)\b',
                               r'\b(kuru|dry)\b', r'\b(hassas|sensitive)\b', r'\b(normal)\b'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'krem', 'likit', 'ml', 'gr', 'mat', 'parlak', 'saten',
                                 'stick']
        },
        'SPF': {
            # GÜNCELLEME: "korumasız" durumu eklendi.
            'valid_patterns': [r'spf\s*\d+', r'\b(gunes|koruma|protection|faktor)\b', r'\b(korumasiz)\b'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'krem', 'likit', 'ml', 'gr', 'mat', 'parlak']
        },
        'Form': {
            # GÜNCELLEME: "yumuşak" ve "doku" kelimeleri eklendi.
            'valid_patterns': [r'\b(krem|cream)\b', r'\b(likit|sivi|liquid)\b', r'\b(stick|cubuk)\b',
                               r'\b(pudra|powder)\b', r'\b(kompakt|compact)\b', r'\b(mousse|kopuk)\b', r'\b(jel|gel)\b',
                               r'\b(serum)\b', r'\b(yumusak|doku)\b'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'zor', 'ml', 'gr', 'adet', 'mat', 'parlak', 'saten']
        },
        'Menşei': {
            # GÜNCELLEME: İki harfli ülke kodları (tr, fr, it, de) eklendi.
            'valid_patterns': [r'\b(turkiye|turkey|tr)\b', r'\b(almanya|germany|de)\b', r'\b(fransa|france|fr)\b',
                               r'\b(italya|italy|it)\b', r'\b(abd|usa|amerika)\b', r'\b(kore|korea)\b',
                               r'\b(japonya|japan)\b', r'\b(cin|china)\b'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'krem', 'likit', 'ml', 'gr', 'mat', 'parlak']
        },
        'Renk': {
            'valid_patterns': [
                r'\b(bej|pembe|sari|kahve|acik|koyu|orta|nude|ivory|beige|tan|golden|rose|sand|fildisi)\b'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'krem', 'likit', 'ml', 'gr', 'stick', r'populer'] # GÜNCELLEME: "popüler" de geçersiz sayıldı.
        },
        'Görünüm': {
            'valid_patterns': [r'\b(mat|matte)\b', r'\b(parlak|glossy|dewy|luminous|radiant|isiltili|aydinlik)\b',
                               r'\b(saten|satin)\b', r'\b(dogal|natural)\b', r'yari\s*mat'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'krem', 'likit', 'ml', 'gr', 'stick', 'adet']
        },
        'Suya/Tere Dayanıklılık': {
            # GÜNCELLEME: Olumsuz ama geçerli durumlar eklendi.
            'valid_patterns': [r'\b(evet|var|dayanikli|resistant|waterproof)\b', r'\b(yok|hayir|degil)\b'],
            'invalid_keywords': ['tup', 'uygulama', 'kolay', 'krem', 'likit', 'ml', 'gr']
        }
    }

    if field_name not in field_validators:
        return True

    validator = field_validators[field_name]

    # 1. Adım: Geçersiz kelimeleri kontrol et
    for invalid_word_pattern in validator.get('invalid_keywords', []):
        if re.search(invalid_word_pattern, value_normalized):
            return False

    # 2. Adım: Geçerli DESENLERİ ara
    has_valid = False
    for pattern in validator.get('valid_patterns', []):
        if re.search(pattern, value_normalized):
            has_valid = True
            break

    # 3. Adım: Diğer kuralları uygula
    if len(value) > 50:
        return False

    number_count = len(re.findall(r'\d', value))
    if field_name in ['Cilt Tipi', 'Görünüm', 'Kapatıcılık'] and number_count > len(value) / 3:
        return False

    return has_valid


def extract_product_details_improved(soup):
    """Geliştirilmiş ve doğrulanmış ürün detay çekme fonksiyonu"""
    detay_bilgileri = {
        'Kapatıcılık': None,
        'Cilt Tipi': None,
        'SPF': None,
        'Form': None,
        'Menşei': None,
        'Renk': None,
        'Görünüm': None,
        'Suya/Tere Dayanıklılık': None,
        'RGB': None,
        'Kutu Durumu': None,
        'Ürün Güvenliği': None,
        'Puan': None,
        'Yorum Sayısı': None,
        'Stok Durumu': None
    }

    # Daha kesin anahtar kelime eşleştirmeleri
    field_mapping = {
        'Kapatıcılık': ['kapaticiplik', 'kapatici', 'coverage'],
        'Cilt Tipi': ['cilt tipi', 'cilt tipleri', 'tum cilt tipleri', 'her cilt tipi', 'skin type'],
        'SPF': ['spf', 'sun protection factor', 'gunes koruma'],
        'Form': ['form', 'formul', 'texture', 'doku', 'yapi'],
        'Menşei': ['mensei', 'menşe', 'origin', 'uretim yeri', 'made in', 'uretici ulke'],
        'Renk': ['renk', 'color', 'ton', 'shade', 'numara'],
        'Görünüm': ['gorunum', 'görünüm', 'finish', 'bitirme'],
        'Suya/Tere Dayanıklılık': ['suya dayanikli', 'tere dayanikli', 'waterproof', 'water resistant', 'su gecirmez'],
        'RGB': ['rgb', 'hex', 'renk kodu'],
        'Kutu Durumu': ['kutu durumu', 'ambalaj durumu', 'packaging'],
        'Ürün Güvenliği': ['urun guvenligi', 'guvenlik', 'safety', 'sertifika', 'test']
    }

    try:
        full_text = soup.get_text()
        full_text_normalized = normalize_text(full_text)

        print("  → Doğrulanmış veri çıkarma başlatılıyor...")

        # Strateji 1: Tablo yapılarında arama (en güvenilir)
        print("  → Strateji 1: Tablo formatında arama...")
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    key_text = normalize_text(cells[0].get_text(strip=True))
                    value_text = cells[1].get_text(strip=True)

                    if value_text and len(value_text) > 0:
                        for field_name, keywords in field_mapping.items():
                            if detay_bilgileri[field_name] is None:
                                for keyword in keywords:
                                    if keyword in key_text:
                                        # Değeri doğrula
                                        if validate_field_value(field_name, value_text):
                                            detay_bilgileri[field_name] = value_text
                                            print(f"    ✓ {field_name} (tablo - doğrulandı): {value_text}")
                                        else:
                                            print(f"    ✗ {field_name} (tablo - reddedildi): {value_text}")
                                        break
                                if detay_bilgileri[field_name]:
                                    break

        # Strateji 2: Özellik listelerinde arama (ul/li yapıları)
        print("  → Strateji 2: Liste yapılarında arama...")
        lists = soup.find_all(['ul', 'ol'])
        for ul in lists:
            items = ul.find_all('li')
            for item in items:
                item_text = item.get_text(strip=True)
                item_text_normalized = normalize_text(item_text)

                # İki nokta üstü ile ayrılan değerler
                if ':' in item_text:
                    key_part, value_part = item_text.split(':', 1)
                    key_normalized = normalize_text(key_part)
                    value_clean = value_part.strip()

                    if value_clean:
                        for field_name, keywords in field_mapping.items():
                            if detay_bilgileri[field_name] is None:
                                for keyword in keywords:
                                    if keyword in key_normalized and len(key_normalized) < 50:
                                        # Değeri doğrula
                                        if validate_field_value(field_name, value_clean):
                                            detay_bilgileri[field_name] = value_clean
                                            print(f"    ✓ {field_name} (liste - doğrulandı): {value_clean}")
                                        else:
                                            print(f"    ✗ {field_name} (liste - reddedildi): {value_clean}")
                                        break
                                if detay_bilgileri[field_name]:
                                    break

        # Strateji 3: Div/span yapılarında çok dikkatli arama
        print("  → Strateji 3: Div/Span yapılarında doğrulanmış arama...")
        all_elements = soup.find_all(['div', 'span', 'p'])

        for i, element in enumerate(all_elements):
            try:
                text = element.get_text(strip=True)
                text_normalized = normalize_text(text)

                if len(text) > 100:  # Çok uzun textleri atla
                    continue

                # İki nokta üstü format kontrolü
                if ':' in text and len(text) < 100:
                    parts = text.split(':', 1)
                    if len(parts) == 2:
                        key_part = normalize_text(parts[0])
                        value_part = parts[1].strip()

                        if value_part and len(value_part) < 50:
                            for field_name, keywords in field_mapping.items():
                                if detay_bilgileri[field_name] is None:
                                    for keyword in keywords:
                                        # Anahtar kelimenin tam eşleşmesini kontrol et
                                        if (keyword in key_part and
                                                len(key_part.replace(keyword, '').strip()) < 10):  # Az ek kelime

                                            # Değeri doğrula
                                            if validate_field_value(field_name, value_part):
                                                detay_bilgileri[field_name] = value_part
                                                print(f"    ✓ {field_name} (div - doğrulandı): {value_part}")
                                            else:
                                                print(f"    ✗ {field_name} (div - reddedildi): {value_part}")
                                            break
                                    if detay_bilgileri[field_name]:
                                        break

                # Anahtar kelime bulunursa sonraki elementleri çok dikkatli kontrol et
                for field_name, keywords in field_mapping.items():
                    if detay_bilgileri[field_name] is None:
                        for keyword in keywords:
                            # Anahtar kelimenin baskın olduğu durumlar
                            if (keyword in text_normalized and
                                    len(text) < 50 and
                                    text_normalized.count(keyword) > 0):

                                # Sonraki kardeş elementi kontrol et
                                next_sibling = element.find_next_sibling()
                                if next_sibling:
                                    sibling_text = next_sibling.get_text(strip=True)
                                    if (sibling_text and
                                            len(sibling_text) < 50 and
                                            sibling_text != text):

                                        # Bu text anahtar kelime içermiyor mu?
                                        sibling_normalized = normalize_text(sibling_text)
                                        contains_keyword = False
                                        for kw_list in field_mapping.values():
                                            for kw in kw_list:
                                                if kw in sibling_normalized:
                                                    contains_keyword = True
                                                    break
                                            if contains_keyword:
                                                break

                                        if not contains_keyword:
                                            # Değeri doğrula
                                            if validate_field_value(field_name, sibling_text):
                                                detay_bilgileri[field_name] = sibling_text
                                                print(f"    ✓ {field_name} (sibling - doğrulandı): {sibling_text}")
                                            else:
                                                print(f"    ✗ {field_name} (sibling - reddedildi): {sibling_text}")
                                            break

                                if detay_bilgileri[field_name]:
                                    break
                        if detay_bilgileri[field_name]:
                            break
            except:
                continue

        # Strateji 4: Özel değer arama (sadece belirli alanlar için)
        print("  → Strateji 4: Özel değer arama...")

        # Görünüm için özel değerler
        if detay_bilgileri['Görünüm'] is None:
            gorunum_values = ['mat', 'parlak', 'doğal', 'satin', 'yarı mat', 'matte', 'natural', 'saten', 'dewy']
            for value in gorunum_values:
                value_normalized = normalize_text(value)
                # Kelime sınırlarını kontrol et
                pattern = r'\b' + re.escape(value_normalized) + r'\b'
                if re.search(pattern, full_text_normalized):
                    detay_bilgileri['Görünüm'] = value.title()
                    print(f"    ✓ Görünüm (özel değer): {value}")
                    break

        # SPF değeri için regex
        if detay_bilgileri['SPF'] is None:
            spf_pattern = r'spf\s*(\d+)'
            match = re.search(spf_pattern, full_text_normalized)
            if match:
                spf_value = f"SPF {match.group(1)}"
                detay_bilgileri['SPF'] = spf_value
                print(f"    ✓ SPF (regex): {spf_value}")

        # Cilt tipi için özel kontrol - en katı kurallar
        if detay_bilgileri['Cilt Tipi'] is None:
            # Önce "tüm cilt tipleri" ara
            tum_cilt_patterns = [
                r'\btum cilt tiplerj?\b',
                r'\bher cilt tipi\b',
                r'\bbutun cilt tipleri\b',
                r'\ball skin types?\b'
            ]

            for pattern in tum_cilt_patterns:
                if re.search(pattern, full_text_normalized):
                    detay_bilgileri['Cilt Tipi'] = 'Tüm Cilt Tipleri'
                    print(f"    ✓ Cilt Tipi (pattern): Tüm Cilt Tipleri")
                    break

            # Eğer bulunamadıysa spesifik cilt tiplerini ara
            if detay_bilgileri['Cilt Tipi'] is None:
                spesifik_tipler = {
                    'karma': 'Karma Cilt',
                    'yagili': 'Yağlı Cilt',
                    'kuru': 'Kuru Cilt',
                    'hassas': 'Hassas Cilt',
                    'normal': 'Normal Cilt'
                }
                for key, value in spesifik_tipler.items():
                    pattern = r'\b' + key + r' cilt\b'
                    if re.search(pattern, full_text_normalized):
                        detay_bilgileri['Cilt Tipi'] = value
                        print(f"    ✓ Cilt Tipi (spesifik): {value}")
                        break

        # Puan ve yorum sayısı
        try:
            puan_patterns = [
                r'(\d+[,\.]\d+)\s*(?:puan|rating|star)',
                r'(\d+[,\.]\d+)/5',
                r'(\d+[,\.]\d+)\s*★'
            ]
            for pattern in puan_patterns:
                match = re.search(pattern, full_text)
                if match:
                    puan_str = match.group(1).replace(',', '.')
                    detay_bilgileri['Puan'] = float(puan_str)
                    print(f"    ✓ Puan: {detay_bilgileri['Puan']}")
                    break
        except:
            pass

        try:
            yorum_patterns = [
                r'(\d+)\s*(?:yorum|degerlendirme|review)',
                r'(\d+)\s*kisi degerlendirdi'
            ]
            for pattern in yorum_patterns:
                match = re.search(pattern, full_text_normalized)
                if match:
                    detay_bilgileri['Yorum Sayısı'] = int(match.group(1))
                    print(f"    ✓ Yorum Sayısı: {detay_bilgileri['Yorum Sayısı']}")
                    break
        except:
            pass

        # Stok durumu
        try:
            stok_yok_kelimeler = ['stokta yok', 'tukendi', 'mevcut degil', 'gecici olarak mevcut degil']
            stok_var = True
            for kelime in stok_yok_kelimeler:
                if kelime in full_text_normalized:
                    stok_var = False
                    break

            detay_bilgileri['Stok Durumu'] = 'Stokta Var' if stok_var else 'Tükendi'
            print(f"    ✓ Stok Durumu: {detay_bilgileri['Stok Durumu']}")
        except:
            detay_bilgileri['Stok Durumu'] = 'Bilinmiyor'

        # Final özet
        filled_count = sum(1 for v in detay_bilgileri.values() if v is not None)
        print(f"  → ✅ Doğrulanmış detay bilgileri: {filled_count}/14 özellik dolu")

        # Debug: Hangi alanların dolu olduğunu göster
        for key, value in detay_bilgileri.items():
            if value is not None:
                print(f"    • {key}: {value}")

    except Exception as e:
        print(f"  → ❌ Detay çıkarma hatası: {e}")

    return detay_bilgileri


def urun_detay_bilgilerini_cek(driver, urun_url):
    """Ürün detay sayfasından ek bilgileri çeker"""
    try:
        print(f"  → Detay sayfasına gidiliyor...")
        driver.get(urun_url)

        # Sayfa yüklenmesini bekle
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        time.sleep(1)

        # Sayfayı scroll et
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight/3);")
        time.sleep(10)

        # Ürün bilgileri sekmesini bul ve tıkla
        try:
            tab_selectors = [
                "//div[contains(text(), 'ÜRÜN BİLGİLERİ')]",
                "//span[contains(text(), 'ÜRÜN BİLGİLERİ')]",
                "//a[contains(text(), 'ÜRÜN BİLGİLERİ')]",
                "//button[contains(text(), 'ÜRÜN BİLGİLERİ')]",
                "//*[contains(text(), 'Ürün Bilgileri')]",
            ]

            tab_clicked = False
            for selector in tab_selectors:
                try:
                    tab_element = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    driver.execute_script("arguments[0].scrollIntoView(true);", tab_element)
                    time.sleep(3)
                    driver.execute_script("arguments[0].click();", tab_element)
                    print(f"  → ÜRÜN BİLGİLERİ sekmesine tıklandı")
                    tab_clicked = True
                    time.sleep(5)
                    break
                except:
                    continue

            if not tab_clicked:
                print("  → ÜRÜN BİLGİLERİ sekmesi bulunamadı, tüm sayfayı analiz ediliyor...")
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(5)

        except Exception as e:
            print(f"  → Sekme tıklama hatası: {e}")

        # Sayfanın HTML'ini al ve analiz et
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        return extract_product_details_improved(soup)

    except Exception as e:
        print(f"  → ❌ Detay sayfası hatası: {e}")
        return {
            'Kapatıcılık': None, 'Cilt Tipi': None, 'SPF': None, 'Form': None,
            'Menşei': None, 'Renk': None, 'Görünüm': None, 'Suya/Tere Dayanıklılık': None,
            'RGB': None, 'Kutu Durumu': None, 'Ürün Güvenliği': None, 'Puan': None,
            'Yorum Sayısı': None, 'Stok Durumu': None
        }


def urun_bilgilerini_cek(soup):
    """Sayfadaki ürün bilgilerini çeker"""
    urun_bilgileri_listesi = []

    # Farklı ürün kart yapılarını dene
    urun_selectors = [
        "div.p-card-wrppr",
        "div[class*='product-item']",
        "div[data-id]",
        "div.product-down",
        ".p-card-chldrn-cntnr"
    ]

    urun_kartlari = []
    for selector in urun_selectors:
        urun_kartlari = soup.select(selector)
        if urun_kartlari:
            print(f"Ürünler bulundu: {selector} - {len(urun_kartlari)} adet")
            break

    if not urun_kartlari:
        print("Hiç ürün kartı bulunamadı!")
        return urun_bilgileri_listesi

    for i, urun in enumerate(urun_kartlari, 1):
        try:
            # Marka ve ürün adı için farklı seçiciler dene
            marka_selectors = [
                ".prdct-desc-cntnr-ttl",
                ".prdct-desc-cntnr-name",
                ".product-brand",
                "[class*='brand']",
                "[class*='title']",
                "span[class*='name']",
                ".p-card-chldrn-cntnr .name"
            ]

            marka = "Marka Bilgisi Yok"
            for selector in marka_selectors:
                marka_element = urun.select_one(selector)
                if marka_element and marka_element.get_text(strip=True):
                    marka = marka_element.get_text(strip=True)
                    break

            # Fiyat için farklı seçiciler dene (öncelik sırasına göre)
            fiyat_selectors = [
                # İndirimli fiyat (öncelikli)
                ".prc-box-dscntd",
                ".discounted-price",
                ".price-current",
                "[class*='discounted']",
                "[class*='current']",
                # Normal fiyat
                ".prc-box-sllng",
                "[class*='selling']",
                # Genel fiyat seçicileri
                "[class*='price']:not([class*='old']):not([class*='original'])",
                "[class*='prc']:not([class*='old'])",
                ".p-card-chldrn-cntnr .price"
            ]

            fiyat = 0.0
            eski_fiyat = 0.0

            # Önce indirimli fiyatı bul
            for selector in fiyat_selectors[:5]:
                fiyat_element = urun.select_one(selector)
                if fiyat_element:
                    fiyat_text = fiyat_element.get_text(strip=True)
                    temp_fiyat = temizle_fiyat(fiyat_text)
                    if temp_fiyat > 0:
                        fiyat = temp_fiyat
                        break

            # Eğer indirimli fiyat bulunamadıysa normal fiyat ara
            if fiyat == 0.0:
                for selector in fiyat_selectors[5:]:
                    fiyat_element = urun.select_one(selector)
                    if fiyat_element:
                        fiyat_text = fiyat_element.get_text(strip=True)
                        temp_fiyat = temizle_fiyat(fiyat_text)
                        if temp_fiyat > 0:
                            fiyat = temp_fiyat
                            break

            # Eski fiyatı da bul
            eski_fiyat_selectors = [
                ".prc-box-orgnl",
                "[class*='original']",
                "[class*='old']",
                "[class*='crossed']",
                ".old-price"
            ]

            for selector in eski_fiyat_selectors:
                eski_fiyat_element = urun.select_one(selector)
                if eski_fiyat_element:
                    eski_fiyat_text = eski_fiyat_element.get_text(strip=True)
                    temp_eski_fiyat = temizle_fiyat(eski_fiyat_text)
                    if temp_eski_fiyat > 0:
                        eski_fiyat = temp_eski_fiyat
                        break

            # Mantık kontrolü
            if eski_fiyat > 0 and fiyat > eski_fiyat:
                temp = fiyat
                fiyat = eski_fiyat
                eski_fiyat = temp

            # Mantıksız yüksek fiyatları filtrele
            if fiyat > 50000:
                fiyat = 0.0

            # Link için farklı seçiciler dene
            link_selectors = [
                "a[href]",
                "[href]"
            ]

            urun_linki = "Link Yok"
            for selector in link_selectors:
                link_element = urun.select_one(selector)
                if link_element and link_element.get('href'):
                    href = link_element['href']
                    if href.startswith('/'):
                        urun_linki = "https://www.trendyol.com" + href
                    elif href.startswith('http'):
                        urun_linki = href
                    break

            # Minimum veri kontrolü
            if (marka != "Marka Bilgisi Yok" or fiyat > 0) and urun_linki != "Link Yok":
                indirim_info = f" (İndirim: %{round(((eski_fiyat - fiyat) / eski_fiyat * 100), 1)})" if eski_fiyat > fiyat and eski_fiyat > 0 else ""
                print(f"Ürün {i}: {marka[:40]}... - {fiyat} TL{indirim_info}")

                urun_bilgileri = {
                    'Marka': marka,
                    'Ürün Adı': marka,
                    'Fiyat (TL)': fiyat,
                    'Eski Fiyat (TL)': eski_fiyat if eski_fiyat > 0 else None,
                    'İndirim Oranı (%)': round(((eski_fiyat - fiyat) / eski_fiyat * 100),
                                               1) if eski_fiyat > fiyat and eski_fiyat > 0 else None,
                    'Link': urun_linki
                }

                urun_bilgileri_listesi.append(urun_bilgileri)
            else:
                print(f"Ürün {i}: Geçersiz veri atlandı")

        except Exception as e:
            print(f"Ürün {i} işlenirken hata: {e}")
            continue

    return urun_bilgileri_listesi


def main():
    driver = setup_driver()
    tum_urun_bilgileri = []
    BASE_URL = "https://www.trendyol.com/fondoten-x-c1053?pi={}"

    try:
        for sayfa_numarasi in range(1, 2):  # TEST AMAÇLI!!!!!!!!!!!!!!!!!
            url = BASE_URL.format(sayfa_numarasi)
            print(f"\n{'=' * 60}")
            print(f"Sayfa {sayfa_numarasi} taranıyor: {url}")
            print('=' * 60)

            driver.get(url)

            # Sayfanın yüklenmesini bekle
            try:
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "div[class*='p-card'], div[data-id], .product-down"))
                )
            except:
                print("Ürünler yüklenemedi, manuel bekleme...")
                time.sleep(10)

            # Scroll yaparak lazy loading'i tetikle
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(3)
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(5)

            soup = BeautifulSoup(driver.page_source, 'html.parser')
            sayfa_urunleri = urun_bilgilerini_cek(soup)

            if sayfa_urunleri:
                print(f"\nSayfa {sayfa_numarasi}: {len(sayfa_urunleri)} ürün bulundu")

                # Her ürün için detay bilgilerini çek
                for j, urun_bilgileri in enumerate(sayfa_urunleri, 1):
                    print(
                        f"\n[{j}/{len(sayfa_urunleri)}] {urun_bilgileri['Marka'][:50]}... detay bilgileri çekiliyor...")

                    detay_bilgileri = urun_detay_bilgilerini_cek(driver, urun_bilgileri['Link'])

                    # Detay bilgilerini ana bilgilere ekle
                    urun_bilgileri.update(detay_bilgileri)

                    time.sleep(1)  # Rate limiting

                tum_urun_bilgileri.extend(sayfa_urunleri)
                print(f"\nSayfa {sayfa_numarasi} tamamlandı: {len(sayfa_urunleri)} ürün")
            else:
                print(f"Sayfa {sayfa_numarasi}: Hiç ürün bulunamadı!")

            time.sleep(3)  # Sayfalar arası bekleme

    except KeyboardInterrupt:
        print("\nİşlem kullanıcı tarafından durduruldu...")
    except Exception as e:
        print(f"Genel hata: {e}")
    finally:
        driver.quit()

    # Sonuçları kaydet
    if tum_urun_bilgileri:
        df = pd.DataFrame(tum_urun_bilgileri)
        print(f"\n{'=' * 60}")
        print(f"ÖZET: Toplam {len(df)} ürün bilgisi çekildi.")
        print('=' * 60)

        # Özet istatistikler
        print(f"Marka bilgisi olan ürünler: {len(df[df['Marka'] != 'Marka Bilgisi Yok'])}")
        print(f"Fiyat bilgisi olan ürünler: {len(df[df['Fiyat (TL)'] > 0])}")
        print(f"Detaylı özellik bilgisi olan ürünler: {len(df[df['Kapatıcılık'].notna()])}")
        if len(df[df['Fiyat (TL)'] > 0]) > 0:
            print(f"Ortalama fiyat: {df[df['Fiyat (TL)'] > 0]['Fiyat (TL)'].mean():.2f} TL")

        df.to_csv('trendyol_fondotenler_detayli.csv', index=False, encoding='utf-8-sig')
        print("Veriler 'trendyol_fondotenler_detayli.csv' dosyasına kaydedildi.")

        # İlk 3 ürünü göster (tüm kolonları)
        print("\nİlk 3 ürün (tüm özellikler):")
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        pd.set_option('display.max_colwidth', 50)
        print(df.head(3).to_string(index=False))
    else:
        print("Hiç ürün verisi çekilemedi! Web sitesi yapısı değişmiş olabilir.")


if __name__ == "__main__":
    main()