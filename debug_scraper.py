"""
سكريبت للتحقق من سبب عدم نجاح الـ scraping
يفتح المتصفح ويبقي الصفحة مفتوحة للفحص اليدوي
"""

from carfax_login import start_scraping_with_cookies
import time

def debug_scraping():
    """
    فتح المتصفح للتحقق من سبب عدم نجاح الـ scraping
    """
    print("\n" + "="*60)
    print("🔍 وضع Debug - فتح المتصفح للفحص")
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
        time.sleep(2)
        
        print("✓ تم فتح صفحة البحث")
        print(f"✓ الرابط الحالي: {page.url}\n")
        
        # محاولة العثور على حقل VIN
        print("جاري البحث عن حقل VIN...")
        vin_input = None
        selectors = [
            'input[name*="vin" i]',
            'input[id*="vin" i]',
            'input[placeholder*="vin" i]',
            'input[type="text"]',
            'input[name="search"]',
            'input[id="search"]',
            'input[class*="vin" i]',
            'input[class*="search" i]'
        ]
        
        found_selectors = []
        for selector in selectors:
            try:
                element = page.query_selector(selector)
                if element:
                    found_selectors.append(selector)
                    print(f"✓ تم العثور على عنصر باستخدام: {selector}")
                    if not vin_input:
                        vin_input = element
            except:
                pass
        
        if vin_input:
            print(f"\n✓ تم العثور على حقل VIN!")
            print(f"✓ Selector المستخدم: {found_selectors[0]}")
            
            # الحصول على معلومات الحقل
            try:
                input_id = vin_input.get_attribute('id')
                input_name = vin_input.get_attribute('name')
                input_placeholder = vin_input.get_attribute('placeholder')
                input_type = vin_input.get_attribute('type')
                input_class = vin_input.get_attribute('class')
                
                print(f"\nمعلومات حقل VIN:")
                print(f"  - ID: {input_id}")
                print(f"  - Name: {input_name}")
                print(f"  - Placeholder: {input_placeholder}")
                print(f"  - Type: {input_type}")
                print(f"  - Class: {input_class}")
            except Exception as e:
                print(f"⚠️ خطأ في الحصول على معلومات الحقل: {str(e)}")
        else:
            print("\n❌ لم يتم العثور على حقل VIN!")
            print("\nجاري البحث عن جميع حقول الإدخال في الصفحة...")
            
            # البحث عن جميع حقول الإدخال
            all_inputs = page.query_selector_all('input')
            print(f"\nتم العثور على {len(all_inputs)} حقل إدخال:")
            for i, inp in enumerate(all_inputs[:10], 1):  # أول 10 حقول
                try:
                    inp_id = inp.get_attribute('id') or 'N/A'
                    inp_name = inp.get_attribute('name') or 'N/A'
                    inp_type = inp.get_attribute('type') or 'N/A'
                    inp_placeholder = inp.get_attribute('placeholder') or 'N/A'
                    print(f"  {i}. ID: {inp_id}, Name: {inp_name}, Type: {inp_type}, Placeholder: {inp_placeholder}")
                except:
                    pass
        
        # البحث عن أزرار البحث
        print("\nجاري البحث عن أزرار البحث...")
        button_selectors = [
            'button[type="submit"]',
            'button:has-text("Search")',
            'button:has-text("بحث")',
            'button:has-text("Get Report")',
            'button:has-text("View Report")',
            'button[class*="search" i]',
            'button[class*="submit" i]'
        ]
        
        found_buttons = []
        for selector in button_selectors:
            try:
                button = page.query_selector(selector)
                if button:
                    found_buttons.append(selector)
                    button_text = button.inner_text()
                    print(f"✓ تم العثور على زر: {selector} - النص: {button_text}")
            except:
                pass
        
        if not found_buttons:
            print("❌ لم يتم العثور على أزرار البحث!")
            # البحث عن جميع الأزرار
            all_buttons = page.query_selector_all('button')
            print(f"\nتم العثور على {len(all_buttons)} زر:")
            for i, btn in enumerate(all_buttons[:10], 1):  # أول 10 أزرار
                try:
                    btn_text = btn.inner_text()[:50] or 'N/A'
                    btn_type = btn.get_attribute('type') or 'N/A'
                    print(f"  {i}. النص: {btn_text}, Type: {btn_type}")
                except:
                    pass
        
        # الحصول على HTML الصفحة للفحص
        print("\n" + "="*60)
        print("📄 معلومات الصفحة:")
        print("="*60)
        print(f"Title: {page.title()}")
        print(f"URL: {page.url}")
        
        # حفظ HTML للفحص
        html_content = page.content()
        with open('debug_page.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"\n✓ تم حفظ HTML الصفحة في: debug_page.html")
        
        print("\n" + "="*60)
        print("🔍 المتصفح مفتوح الآن - يمكنك فحص الصفحة يدوياً")
        print("="*60)
        print("\nيمكنك:")
        print("1. فحص حقل VIN في الصفحة")
        print("2. فحص أزرار البحث")
        print("3. فحص ملف debug_page.html للاطلاع على HTML")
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
    debug_scraping()


