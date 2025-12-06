"""
Carfax VIN Scraper - نسخة بسيطة بدون Dashboard
سكريبت بسيط لاستخراج معلومات VIN من Carfax
"""

from carfax_login import start_scraping_with_cookies
import time
import json
from datetime import datetime

def scrape_vin_info(vin_number):
    """
    استخراج معلومات VIN من Carfax
    
    Args:
        vin_number: رقم VIN للبحث عنه
    """
    print(f"\n{'='*60}")
    print(f"🚗 بدء استخراج معلومات VIN: {vin_number}")
    print(f"{'='*60}\n")
    
    try:
        # فتح المتصفح مع الكوكيز
        print("جاري فتح المتصفح والاتصال بـ Carfax...")
        playwright, browser, context, page = start_scraping_with_cookies(
            url="https://www.carfaxonline.com",
            keep_browser_open=True,
            use_cookies_only=False,
            clear_cache=False
        )
        
        print("✓ تم الاتصال بـ Carfax بنجاح!\n")
        
        # الانتقال إلى صفحة البحث
        print(f"جاري البحث عن VIN: {vin_number}...")
        page.goto("https://www.carfaxonline.com/vhr")
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # البحث عن حقل VIN وإدخال الرقم
        vin_input = None
        selectors = [
            'input[name*="vin" i]',
            'input[id*="vin" i]',
            'input[placeholder*="vin" i]',
            'input[type="text"]',
            'input[name="search"]',
            'input[id="search"]'
        ]
        
        for selector in selectors:
            try:
                vin_input = page.wait_for_selector(selector, timeout=3000)
                if vin_input:
                    print(f"✓ تم العثور على حقل VIN")
                    break
            except:
                continue
        
        if vin_input:
            vin_input.fill(vin_number)
            print(f"✓ تم إدخال VIN: {vin_number}")
            
            # الضغط على Enter
            vin_input.press('Enter')
            page.wait_for_load_state('networkidle')
            time.sleep(3)
            print("✓ تم البحث بنجاح!\n")
        else:
            print("❌ لم يتم العثور على حقل VIN")
            browser.close()
            playwright.stop()
            return
        
        # استخراج المعلومات
        print("جاري استخراج المعلومات...")
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        current_url = page.url
        page_title = page.title()
        # الحصول على نص الصفحة
        page_text = page.evaluate("() => document.body.innerText")
        
        print(f"\n{'='*60}")
        print("📊 النتائج:")
        print(f"{'='*60}")
        print(f"VIN Number: {vin_number}")
        print(f"URL: {current_url}")
        print(f"Title: {page_title}")
        print(f"\n{'='*60}")
        print("محتوى الصفحة (أول 1000 حرف):")
        print(f"{'='*60}")
        print(page_text[:1000])
        print(f"\n{'='*60}\n")
        
        # حفظ النتائج
        results = {
            "vin": vin_number,
            "url": current_url,
            "title": page_title,
            "timestamp": datetime.now().isoformat(),
            "page_text": page_text[:50000]  # أول 50000 حرف
        }
        
        filename = f"carfax_vin_{vin_number}_{int(time.time())}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"✓ تم حفظ النتائج في: {filename}\n")
        
        # إبقاء المتصفح مفتوحاً
        print("المتصفح سيبقى مفتوحاً - اضغط Enter لإغلاقه...")
        input()
        
        browser.close()
        playwright.stop()
        print("✓ تم إغلاق المتصفح")
        
    except Exception as e:
        print(f"❌ حدث خطأ: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚗 Carfax VIN Scraper")
    print("="*60 + "\n")
    
    vin_number = input("أدخل VIN number (أو اضغط Enter للخروج): ").strip()
    
    if vin_number:
        scrape_vin_info(vin_number)
    else:
        print("تم الإلغاء")

