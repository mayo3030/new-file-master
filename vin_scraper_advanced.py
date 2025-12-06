"""
Carfax VIN Scraper - نسخة محسنة مع حلول بديلة متعددة
يحاول عدة طرق مختلفة لاستخراج معلومات VIN
"""

from carfax_login import start_scraping_with_cookies
import time
import json
from datetime import datetime
import logging

# إعداد logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vin_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def scrape_vin_advanced(vin_number, keep_browser_open_for_inspection=False, headless=True):
    """
    استخراج معلومات VIN باستخدام طرق متعددة
    
    Args:
        vin_number: رقم VIN للبحث عنه
        keep_browser_open_for_inspection: إذا كان True، سيبقى المتصفح مفتوحاً وينتظر input
        headless: إذا كان True، سيعمل المتصفح في وضع headless (بدون واجهة مرئية)
    """
    logger.info(f"{'='*60}")
    logger.info(f"🚗 بدء استخراج معلومات VIN: {vin_number}")
    logger.info(f"{'='*60}\n")
    
    playwright = None
    browser = None
    context = None
    page = None
    
    try:
        # فتح المتصفح
        logger.info("جاري فتح المتصفح والاتصال بـ Carfax...")
        playwright, browser, context, page = start_scraping_with_cookies(
            url="https://www.carfaxonline.com",
            keep_browser_open=True,
            use_cookies_only=False,
            clear_cache=False,
            headless=headless
        )
        
        logger.info("✓ تم الاتصال بـ Carfax بنجاح!\n")
        
        # مراقبة Network requests
        network_responses = []
        def handle_response(response):
            network_responses.append({
                'url': response.url,
                'status': response.status,
                'method': response.request.method if response.request else 'N/A',
                'timestamp': time.time()
            })
            # طباعة API calls المهمة
            if 'api' in response.url.lower() or 'search' in response.url.lower() or 'vhr' in response.url.lower():
                logger.info(f"🌐 API Call: {response.request.method if response.request else 'N/A'} {response.url} - Status: {response.status}")
        
        page.on('response', handle_response)
        
        success = False
        final_url = None
        final_title = None
        
        # الطريقة 1: محاولة الانتقال مباشرة إلى رابط VIN
        logger.info("="*60)
        logger.info("الطريقة 1: محاولة الانتقال مباشرة إلى رابط VIN...")
        logger.info("="*60)
        
        vin_urls = [
            f"https://www.carfaxonline.com/vhr/{vin_number}",
            f"https://www.carfaxonline.com/vhr?vin={vin_number}",
            f"https://www.carfaxonline.com/vhr/{vin_number}~{int(time.time())}",
            f"https://www.carfaxonline.com/vhr/report/{vin_number}",
            f"https://www.carfaxonline.com/vhr/vehicle/{vin_number}"
        ]
        
        for vin_url in vin_urls:
            try:
                logger.info(f"جاري تجربة: {vin_url}")
                page.goto(vin_url, wait_until='networkidle', timeout=30000)
                time.sleep(3)
                
                current_url = page.url
                page_title = page.title()
                
                logger.info(f"الرابط الحالي: {current_url}")
                logger.info(f"عنوان الصفحة: {page_title}")
                
                if "not found" not in page_title.lower() and "error" not in page_title.lower() and "page not found" not in page_title.lower():
                    logger.info(f"✓ نجحت الطريقة 1! الرابط: {current_url}")
                    success = True
                    final_url = current_url
                    final_title = page_title
                    break
                else:
                    logger.warning(f"⚠️ الصفحة تعرض خطأ: {page_title}")
            except Exception as e:
                logger.warning(f"⚠️ فشل في تجربة {vin_url}: {str(e)}")
                continue
        
        if not success:
            # الطريقة 2: استخدام صفحة البحث مع JavaScript
            logger.info("\n" + "="*60)
            logger.info("الطريقة 2: استخدام صفحة البحث مع JavaScript...")
            logger.info("="*60)
            
            try:
                page.goto("https://www.carfaxonline.com/vhr", wait_until='networkidle', timeout=30000)
                time.sleep(3)
                logger.info(f"✓ تم فتح صفحة البحث: {page.url}")
                
                # البحث عن حقل VIN بطرق متعددة
                vin_input = None
                vin_selectors = [
                    'input[id="vin"]',
                    'input[name="vin"]',
                    'input[id*="vin" i]',
                    'input[name*="vin" i]',
                    'input[placeholder*="vin" i]',
                    'input[type="text"]'
                ]
                
                for selector in vin_selectors:
                    try:
                        vin_input = page.query_selector(selector)
                        if vin_input:
                            logger.info(f"✓ تم العثور على حقل VIN باستخدام: {selector}")
                            break
                    except:
                        continue
                
                if vin_input:
                    logger.info(f"جاري إدخال VIN: {vin_number}")
                    
                    # استخدام JavaScript لتنفيذ البحث بشكل كامل
                    logger.info("جاري تنفيذ البحث باستخدام JavaScript...")
                    result = page.evaluate(f"""
                        () => {{
                            const vinInput = document.querySelector('input[id="vin"]') || 
                                           document.querySelector('input[name*="vin" i]') ||
                                           document.querySelector('input[placeholder*="vin" i]');
                            
                            if (!vinInput) {{
                                return {{ success: false, error: 'لم يتم العثور على حقل VIN' }};
                            }}
                            
                            // إدخال VIN
                            vinInput.value = '{vin_number}';
                            vinInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                            vinInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            // البحث عن زر البحث
                            const submitButton = document.querySelector('button[type="submit"]') ||
                                                document.querySelector('button:has-text("Get Report")') ||
                                                document.querySelector('button:has-text("Search")') ||
                                                document.querySelector('form button');
                            
                            if (submitButton) {{
                                submitButton.click();
                                return {{ success: true, method: 'button_click' }};
                            }}
                            
                            // محاولة إرسال النموذج
                            const form = vinInput.closest('form');
                            if (form) {{
                                form.dispatchEvent(new Event('submit', {{ bubbles: true, cancelable: true }}));
                                return {{ success: true, method: 'form_submit' }};
                            }}
                            
                            // محاولة Enter
                            vinInput.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'Enter', bubbles: true }}));
                            vinInput.dispatchEvent(new KeyboardEvent('keyup', {{ key: 'Enter', bubbles: true }}));
                            
                            return {{ success: true, method: 'enter_key' }};
                        }}
                    """)
                    
                    logger.info(f"نتيجة JavaScript: {result}")
                    
                    # انتظار أطول مع مراقبة التغييرات
                    logger.info("جاري انتظار تحميل الصفحة...")
                    for i in range(20):  # انتظار حتى 20 ثانية
                        time.sleep(1)
                        current_url = page.url
                        page_title = page.title()
                        
                        if current_url != "https://www.carfaxonline.com/vhr":
                            logger.info(f"✓ تم تغيير الرابط إلى: {current_url}")
                            if "not found" not in page_title.lower() and "error" not in page_title.lower():
                                success = True
                                final_url = current_url
                                final_title = page_title
                                break
                    
                    if not success:
                        # محاولة الانتظار أكثر
                        logger.info("جاري انتظار إضافي...")
                        page.wait_for_load_state('networkidle', timeout=15000)
                        time.sleep(5)
                        
                        current_url = page.url
                        page_title = page.title()
                        
                        if "not found" not in page_title.lower() and "error" not in page_title.lower():
                            success = True
                            final_url = current_url
                            final_title = page_title
                
                else:
                    logger.error("❌ لم يتم العثور على حقل VIN في الصفحة")
                    
            except Exception as e:
                logger.error(f"❌ خطأ في الطريقة 2: {str(e)}")
                import traceback
                logger.error(traceback.format_exc())
        
        # استخراج المعلومات النهائية
        logger.info("\n" + "="*60)
        logger.info("جاري استخراج المعلومات النهائية...")
        logger.info("="*60)
        
        if not final_url:
            final_url = page.url
        if not final_title:
            final_title = page.title()
        
        page_text = page.evaluate("() => document.body.innerText")
        page_html = page.content()
        
        # حفظ HTML للفحص
        html_filename = f"carfax_vin_{vin_number}_{int(time.time())}.html"
        with open(html_filename, 'w', encoding='utf-8') as f:
            f.write(page_html)
        logger.info(f"✓ تم حفظ HTML في: {html_filename}")
        
        # طباعة معلومات Network
        logger.info(f"\n{'='*60}")
        logger.info(f"معلومات Network Requests ({len(network_responses)} طلب):")
        logger.info(f"{'='*60}")
        api_calls = [r for r in network_responses if 'api' in r['url'].lower() or 'search' in r['url'].lower() or 'vhr' in r['url'].lower()]
        for resp in api_calls[-10:]:  # آخر 10 API calls
            logger.info(f"  - {resp['method']} {resp['url']} - Status: {resp['status']}")
        
        # حفظ النتائج
        results = {
            "vin": vin_number,
            "url": final_url,
            "title": final_title,
            "success": success,
            "timestamp": datetime.now().isoformat(),
            "page_text": page_text[:100000],  # أول 100000 حرف
            "network_responses": network_responses[-20:],  # آخر 20 استجابة
            "html_saved": html_filename
        }
        
        json_filename = f"carfax_vin_{vin_number}_{int(time.time())}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"\n{'='*60}")
        logger.info("📊 النتائج النهائية:")
        logger.info(f"{'='*60}")
        logger.info(f"VIN: {vin_number}")
        logger.info(f"URL: {final_url}")
        logger.info(f"Title: {final_title}")
        logger.info(f"Success: {success}")
        logger.info(f"✓ تم حفظ النتائج في: {json_filename}")
        
        if success:
            logger.info("✓ تم استخراج المعلومات بنجاح!")
        else:
            logger.warning("⚠️ قد تكون هناك مشكلة - يرجى فحص الملفات المحفوظة")
        
        logger.info(f"\n{'='*60}")
        logger.info("🔍 المتصفح مفتوح الآن - يمكنك فحص الصفحة يدوياً")
        logger.info(f"{'='*60}")
        logger.info("يمكنك:")
        logger.info("1. فحص الصفحة في المتصفح")
        logger.info(f"2. فحص ملف {html_filename}")
        logger.info(f"3. فحص ملف {json_filename}")
        logger.info("4. فحص ملف vin_scraper.log للـ logs التفصيلية\n")
        
        # إذا كان headless أو في webapp، لا ننتظر input
        if not keep_browser_open_for_inspection:
            browser.close()
            playwright.stop()
        else:
            input("اضغط Enter لإغلاق المتصفح...")
            browser.close()
            playwright.stop()
        
        return results
        
    except Exception as e:
        logger.error(f"❌ حدث خطأ: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        if browser:
            try:
                browser.close()
            except:
                pass
        if playwright:
            try:
                playwright.stop()
            except:
                pass
        raise

if __name__ == "__main__":
    vin_number = input("أدخل VIN number: ").strip()
    if vin_number:
        scrape_vin_advanced(vin_number, keep_browser_open_for_inspection=True, headless=False)
    else:
        print("❌ يرجى إدخال VIN number صحيح")

