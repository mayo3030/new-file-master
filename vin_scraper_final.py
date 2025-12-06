"""
Carfax VIN Scraper - النسخة النهائية
يفتح المتصفح ويبقي الصفحة مفتوحة للفحص اليدوي
"""

from carfax_login import start_scraping_with_cookies
import time

def open_browser_for_manual_check(vin_number=None):
    """
    فتح المتصفح للفحص اليدوي والتحقق من سبب عدم نجاح الـ scraping
    """
    print("\n" + "="*60)
    print("🔍 فتح المتصفح للفحص اليدوي")
    print("="*60 + "\n")
    
    try:
        # فتح المتصفح مع الكوكيز
        print("جاري فتح المتصفح والاتصال بـ Carfax...")
        playwright, browser, context, page = start_scraping_with_cookies(
            url="https://www.carfaxonline.com",
            keep_browser_open=True,
            use_cookies_only=False,
            clear_cache=False
        )
        
        print("✓ تم الاتصال بـ Carfax بنجاح!")
        print(f"✓ الرابط الحالي: {page.url}\n")
        
        # الانتقال إلى صفحة البحث
        print("جاري الانتقال إلى صفحة البحث...")
        page.goto("https://www.carfaxonline.com/vhr")
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        print(f"✓ تم فتح صفحة البحث")
        print(f"✓ الرابط الحالي: {page.url}\n")
        
        # إذا كان هناك VIN، محاولة إدخاله
        if vin_number:
            print(f"جاري البحث عن حقل VIN وإدخال: {vin_number}...")
            try:
                vin_input = page.wait_for_selector('input[id="vin"]', timeout=10000)
                vin_input.fill(vin_number)
                print(f"✓ تم إدخال VIN: {vin_number}\n")
                
                # البحث عن زر البحث
                try:
                    search_button = page.wait_for_selector('button[type="submit"]', timeout=5000)
                    button_text = search_button.inner_text()
                    print(f"✓ تم العثور على زر البحث: '{button_text}'")
                    print("\n💡 يمكنك الضغط على زر البحث يدوياً في المتصفح")
                except:
                    print("⚠️ لم يتم العثور على زر البحث - يمكنك الضغط Enter يدوياً")
            except Exception as e:
                print(f"⚠️ خطأ في إدخال VIN: {str(e)}")
                print("يمكنك إدخال VIN يدوياً في المتصفح")
        
        # حفظ HTML للفحص
        html_content = page.content()
        with open('debug_page_current.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"\n✓ تم حفظ HTML الصفحة في: debug_page_current.html")
        
        print("\n" + "="*60)
        print("🔍 المتصفح مفتوح الآن - يمكنك فحص الصفحة يدوياً")
        print("="*60)
        print("\nيمكنك:")
        print("1. فحص حقل VIN في الصفحة")
        print("2. إدخال VIN يدوياً إذا لزم الأمر")
        print("3. الضغط على زر البحث يدوياً")
        print("4. مراقبة ما يحدث بعد البحث")
        print("5. فحص ملف debug_page_current.html للاطلاع على HTML")
        print("\n💡 بعد إجراء البحث يدوياً، اضغط Enter هنا لإغلاق المتصفح")
        print("="*60 + "\n")
        
        input("اضغط Enter لإغلاق المتصفح...")
        
        browser.close()
        playwright.stop()
        print("✓ تم إغلاق المتصفح")
        
    except Exception as e:
        print(f"❌ حدث خطأ: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🔍 Carfax Browser Debug Tool")
    print("="*60 + "\n")
    
    vin_number = input("أدخل VIN number (أو اضغط Enter لفتح المتصفح فقط): ").strip()
    
    if vin_number:
        open_browser_for_manual_check(vin_number)
    else:
        open_browser_for_manual_check()


