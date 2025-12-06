"""
Carfax VIN Scraper - نسخة محسنة
استخدام Selectors الصحيحة التي تم اكتشافها
"""

from carfax_login import start_scraping_with_cookies
import time
import json
from datetime import datetime

def scrape_vin_improved(vin_number):
    """
    استخراج معلومات VIN باستخدام Selectors الصحيحة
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
        print("جاري الانتقال إلى صفحة البحث...")
        page.goto("https://www.carfaxonline.com/vhr")
        page.wait_for_load_state('networkidle')
        time.sleep(3)  # انتظار أطول
        
        print(f"✓ الرابط الحالي: {page.url}\n")
        
        # البحث عن حقل VIN باستخدام ID الصحيح
        print("جاري البحث عن حقل VIN...")
        try:
            # استخدام ID الصحيح
            vin_input = page.wait_for_selector('input[id="vin"]', timeout=10000)
            print("✓ تم العثور على حقل VIN باستخدام input[id='vin']")
        except:
            # محاولة selectors أخرى
            try:
                vin_input = page.wait_for_selector('input[placeholder*="VIN" i]', timeout=5000)
                print("✓ تم العثور على حقل VIN باستخدام placeholder")
            except:
                vin_input = page.query_selector('input[type="text"]')
                print("✓ تم العثور على حقل VIN باستخدام input[type='text']")
        
        if not vin_input:
            print("❌ لم يتم العثور على حقل VIN")
            print("\nالمتصفح سيبقى مفتوحاً للفحص اليدوي...")
            input("اضغط Enter لإغلاق المتصفح...")
            browser.close()
            playwright.stop()
            return
        
        # إدخال VIN
        print(f"جاري إدخال VIN: {vin_number}...")
        # في Playwright، fill() يقوم بمسح الحقل وإدخال النص تلقائياً
        vin_input.fill(vin_number)
        time.sleep(1)
        print("✓ تم إدخال VIN\n")
        
        # البحث عن زر البحث
        print("جاري البحث عن زر البحث...")
        try:
            # استخدام Selector الصحيح
            search_button = page.wait_for_selector('button[type="submit"]', timeout=5000)
            button_text = search_button.inner_text()
            print(f"✓ تم العثور على زر البحث: '{button_text}'")
        except:
            search_button = page.query_selector('button:has-text("Get Report")')
            if search_button:
                print("✓ تم العثور على زر 'Get Report'")
            else:
                print("⚠️ لم يتم العثور على زر البحث - جاري محاولة Enter")
                vin_input.press('Enter')
                page.wait_for_load_state('networkidle')
                time.sleep(5)
                print(f"✓ الرابط بعد البحث: {page.url}\n")
                
                # حفظ HTML للفحص
                html_content = page.content()
                with open('after_search.html', 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print("✓ تم حفظ HTML بعد البحث في: after_search.html")
                
                print("\nالمتصفح مفتوح - يمكنك فحص الصفحة يدوياً")
                input("اضغط Enter لإغلاق المتصفح...")
                browser.close()
                playwright.stop()
                return
        
        # الضغط على زر البحث
        if search_button:
            print("جاري الضغط على زر البحث...")
            search_button.click()
            
            # انتظار تحميل الصفحة
            print("جاري انتظار تحميل الصفحة...")
            try:
                page.wait_for_load_state('networkidle', timeout=15000)
            except:
                pass
            time.sleep(5)  # انتظار إضافي
            
            print(f"✓ الرابط بعد البحث: {page.url}\n")
        
        # حفظ HTML للفحص
        html_content = page.content()
        with open('after_search.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        print("✓ تم حفظ HTML بعد البحث في: after_search.html")
        
        # استخراج المعلومات
        print("جاري استخراج المعلومات...")
        page_title = page.title()
        current_url = page.url
        
        # الحصول على نص الصفحة
        try:
            page_text = page.evaluate("() => document.body.innerText")
        except:
            page_text = ""
        
        print(f"\n{'='*60}")
        print("📊 النتائج:")
        print(f"{'='*60}")
        print(f"VIN Number: {vin_number}")
        print(f"URL: {current_url}")
        print(f"Title: {page_title}")
        
        # التحقق من وجود خطأ
        if "not found" in page_title.lower() or "error" in page_text.lower():
            print("\n⚠️ يبدو أن هناك خطأ في الصفحة!")
            print("قد يكون VIN غير صحيح أو الصفحة تحتاج إلى وقت أكثر للتحميل")
        
        print(f"\n{'='*60}")
        print("محتوى الصفحة (أول 2000 حرف):")
        print(f"{'='*60}")
        print(page_text[:2000])
        print(f"\n{'='*60}\n")
        
        # حفظ النتائج
        results = {
            "vin": vin_number,
            "url": current_url,
            "title": page_title,
            "timestamp": datetime.now().isoformat(),
            "page_text": page_text[:50000]
        }
        
        filename = f"carfax_vin_{vin_number}_{int(time.time())}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"✓ تم حفظ النتائج في: {filename}\n")
        
        # إبقاء المتصفح مفتوحاً للفحص
        print("="*60)
        print("🔍 المتصفح مفتوح الآن - يمكنك فحص الصفحة يدوياً")
        print("="*60)
        print("\nيمكنك:")
        print("1. فحص الصفحة في المتصفح")
        print("2. فحص ملف after_search.html")
        print("3. التحقق من أن VIN صحيح")
        print("\nاضغط Enter لإغلاق المتصفح...")
        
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
    print("🚗 Carfax VIN Scraper - نسخة محسنة")
    print("="*60 + "\n")
    
    vin_number = input("أدخل VIN number (أو اضغط Enter للخروج): ").strip()
    
    if vin_number:
        scrape_vin_improved(vin_number)
    else:
        print("تم الإلغاء")

