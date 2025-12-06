"""
Carfax VIN Scraper Dashboard - نسخة مبسطة
لوحة تحكم لاستخراج معلومات VIN من Carfax
"""

import streamlit as st
import json
import time
import re
from datetime import datetime
import sys
import os

# إضافة المسار الحالي للـ sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from carfax_login import start_scraping_with_cookies
except ImportError as e:
    st.error(f"❌ خطأ في استيراد carfax_login: {str(e)}")
    st.stop()

# إعداد الصفحة
st.set_page_config(
    page_title="Carfax VIN Scraper",
    page_icon="🚗",
    layout="wide"
)

# العنوان الرئيسي
st.title("🚗 Carfax VIN Scraper Dashboard")
st.markdown("---")

# Sidebar للإعدادات
with st.sidebar:
    st.header("⚙️ الإعدادات")
    st.info("💡 أدخل VIN number واضغط على 'استخراج المعلومات'")
    st.markdown("---")
    if st.button("🔄 تحديث الصفحة"):
        st.rerun()

# الحالة الرئيسية
if 'browser_session' not in st.session_state:
    st.session_state.browser_session = None
    st.session_state.page = None
    st.session_state.playwright = None
    st.session_state.context = None
    st.session_state.connected = False

# قسم إدخال VIN
st.header("📝 إدخال VIN Number")

col1, col2 = st.columns([3, 1])

with col1:
    vin_number = st.text_input(
        "VIN Number",
        placeholder="أدخل VIN number هنا (مثال: 1HGCV1F11MA054039)",
        key="vin_input"
    )

with col2:
    scrape_button = st.button("🔍 استخراج المعلومات", type="primary", use_container_width=True)

# قسم الاتصال
if not st.session_state.connected and scrape_button:
    with st.spinner("جاري فتح المتصفح والاتصال بـ Carfax..."):
        try:
            # فتح المتصفح مع الكوكيز
            playwright, browser, context, page = start_scraping_with_cookies(
                url="https://www.carfaxonline.com",
                keep_browser_open=True,
                use_cookies_only=False,
                clear_cache=False
            )
            
            st.session_state.browser_session = browser
            st.session_state.page = page
            st.session_state.playwright = playwright
            st.session_state.context = context
            st.session_state.connected = True
            
            st.success("✓ تم الاتصال بـ Carfax بنجاح!")
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ خطأ في الاتصال: {str(e)}")
            import traceback
            st.code(traceback.format_exc())

# قسم البحث عن VIN
if st.session_state.connected and scrape_button and vin_number:
    if not vin_number.strip():
        st.error("⚠️ يرجى إدخال VIN number")
    else:
        page = st.session_state.page
        
        # البحث عن VIN - طرق متعددة
        success = False
        final_url = None
        
        with st.spinner(f"جاري البحث عن معلومات VIN: {vin_number}..."):
            try:
                # الطريقة 1: محاولة الانتقال مباشرة إلى رابط VIN
                st.info("🔄 الطريقة 1: محاولة الانتقال مباشرة إلى رابط VIN...")
                vin_urls = [
                    f"https://www.carfaxonline.com/vhr/{vin_number}",
                    f"https://www.carfaxonline.com/vhr?vin={vin_number}",
                    f"https://www.carfaxonline.com/vhr/report/{vin_number}"
                ]
                
                for vin_url in vin_urls:
                    try:
                        page.goto(vin_url, wait_until='networkidle', timeout=30000)
                        time.sleep(3)
                        current_url = page.url
                        page_title = page.title()
                        
                        if "not found" not in page_title.lower() and "error" not in page_title.lower():
                            st.success(f"✓ نجحت الطريقة 1! الرابط: {current_url}")
                            success = True
                            final_url = current_url
                            break
                    except:
                        continue
                
                if not success:
                    # الطريقة 2: استخدام صفحة البحث مع JavaScript
                    st.info("🔄 الطريقة 2: استخدام صفحة البحث مع JavaScript...")
                    page.goto("https://www.carfaxonline.com/vhr", wait_until='networkidle', timeout=30000)
                    time.sleep(3)
                    
                    # البحث عن حقل VIN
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
                                st.info(f"✓ تم العثور على حقل VIN")
                                break
                        except:
                            continue
                    
                    if vin_input:
                        st.info(f"✓ تم إدخال VIN: {vin_number}")
                        
                        # استخدام JavaScript لتنفيذ البحث
                        result = page.evaluate(f"""
                            () => {{
                                const vinInput = document.querySelector('input[id="vin"]') || 
                                               document.querySelector('input[name*="vin" i]') ||
                                               document.querySelector('input[placeholder*="vin" i]');
                                
                                if (!vinInput) {{
                                    return {{ success: false, error: 'لم يتم العثور على حقل VIN' }};
                                }}
                                
                                vinInput.value = '{vin_number}';
                                vinInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                vinInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                                
                                const submitButton = document.querySelector('button[type="submit"]') ||
                                                    document.querySelector('button:has-text("Get Report")') ||
                                                    document.querySelector('form button');
                                
                                if (submitButton) {{
                                    submitButton.click();
                                    return {{ success: true, method: 'button_click' }};
                                }}
                                
                                const form = vinInput.closest('form');
                                if (form) {{
                                    form.dispatchEvent(new Event('submit', {{ bubbles: true, cancelable: true }}));
                                    return {{ success: true, method: 'form_submit' }};
                                }}
                                
                                vinInput.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'Enter', bubbles: true }}));
                                return {{ success: true, method: 'enter_key' }};
                            }}
                        """)
                        
                        # انتظار أطول مع مراقبة التغييرات
                        for i in range(20):
                            time.sleep(1)
                            current_url = page.url
                            page_title = page.title()
                            
                            if current_url != "https://www.carfaxonline.com/vhr":
                                if "not found" not in page_title.lower() and "error" not in page_title.lower():
                                    success = True
                                    final_url = current_url
                                    st.success("✓ تم البحث بنجاح!")
                                    break
                        
                        if not success:
                            page.wait_for_load_state('networkidle', timeout=15000)
                            time.sleep(5)
                            current_url = page.url
                            page_title = page.title()
                            
                            if "not found" not in page_title.lower() and "error" not in page_title.lower():
                                success = True
                                final_url = current_url
                                st.success("✓ تم البحث بنجاح!")
                    else:
                        st.error("❌ لم يتم العثور على حقل VIN")
                        
            except Exception as e:
                st.error(f"❌ خطأ في البحث: {str(e)}")
                import traceback
                st.code(traceback.format_exc())
        
        # استخراج المعلومات
        with st.spinner("جاري استخراج المعلومات..."):
            try:
                page.wait_for_load_state('networkidle', timeout=15000)
                time.sleep(3)
                
                current_url = final_url if final_url else page.url
                page_title = page.title()
                # الحصول على نص الصفحة
                page_text = page.evaluate("() => document.body.innerText")
                page_html = page.content()
                
                st.header("📊 النتائج")
                
                # معلومات الصفحة
                st.subheader("🔗 معلومات الصفحة")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("VIN Number", vin_number)
                with col2:
                    st.metric("Status", "✓ نجح" if success else "⚠️ فشل")
                with col3:
                    st.metric("URL", current_url[:40] + "..." if len(current_url) > 40 else current_url)
                
                if not success or "not found" in page_title.lower() or "error" in page_title.lower():
                    st.warning("⚠️ قد تكون هناك مشكلة - يرجى فحص الصفحة يدوياً أو التحقق من VIN")
                
                # معلومات السيارة
                st.subheader("📋 معلومات السيارة")
                
                vehicle_data = {}
                
                # البحث عن معلومات باستخدام regex
                year_match = re.search(r'(\d{4})\s+([A-Za-z]+)', page_text)
                if year_match:
                    vehicle_data['year'] = year_match.group(1)
                    vehicle_data['make'] = year_match.group(2)
                
                mileage_match = re.search(r'(\d{1,3}(?:,\d{3})*)\s*(?:miles|mile|mi)', page_text, re.IGNORECASE)
                if mileage_match:
                    vehicle_data['mileage'] = mileage_match.group(1)
                
                # عرض المعلومات
                if vehicle_data:
                    cols = st.columns(len(vehicle_data))
                    for idx, (key, value) in enumerate(vehicle_data.items()):
                        with cols[idx]:
                            st.metric(key.title(), value)
                
                # محتوى الصفحة
                st.subheader("📄 محتوى التقرير")
                st.text_area("", page_text[:5000], height=400, key="report_content")
                
                # حفظ النتائج
                st.subheader("💾 حفظ النتائج")
                
                # حفظ HTML أيضاً
                html_filename = f"carfax_vin_{vin_number}_{int(time.time())}.html"
                with open(html_filename, 'w', encoding='utf-8') as f:
                    f.write(page_html)
                st.info(f"✓ تم حفظ HTML في: {html_filename}")
                
                results = {
                    "vin": vin_number,
                    "url": current_url,
                    "title": page_title,
                    "success": success,
                    "timestamp": datetime.now().isoformat(),
                    "vehicle_data": vehicle_data,
                    "page_text": page_text[:50000],
                    "html_saved": html_filename
                }
                
                results_json = json.dumps(results, indent=2, ensure_ascii=False)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        label="📥 تحميل النتائج (JSON)",
                        data=results_json,
                        file_name=f"carfax_vin_{vin_number}_{int(time.time())}.json",
                        mime="application/json"
                    )
                with col2:
                    st.download_button(
                        label="📥 تحميل HTML",
                        data=page_html,
                        file_name=html_filename,
                        mime="text/html"
                    )
                
                st.success(f"✅ تم استخراج معلومات VIN: {vin_number} بنجاح!")
                
            except Exception as e:
                st.error(f"❌ خطأ في استخراج المعلومات: {str(e)}")
                import traceback
                st.code(traceback.format_exc())

# قسم إدارة الجلسة
st.markdown("---")
st.header("🔧 إدارة الجلسة")

col1, col2 = st.columns(2)

with col1:
    if st.button("🔄 تحديث الصفحة"):
        if st.session_state.page:
            try:
                st.session_state.page.reload()
                st.success("✓ تم تحديث الصفحة")
            except Exception as e:
                st.error(f"❌ خطأ: {str(e)}")

with col2:
    if st.button("🚪 إغلاق المتصفح"):
        if st.session_state.browser_session:
            try:
                st.session_state.browser_session.close()
                st.session_state.playwright.stop()
                st.session_state.browser_session = None
                st.session_state.page = None
                st.session_state.connected = False
                st.success("✓ تم إغلاق المتصفح")
                st.rerun()
            except Exception as e:
                st.error(f"❌ خطأ: {str(e)}")

# معلومات إضافية
st.markdown("---")
with st.expander("ℹ️ معلومات إضافية"):
    st.markdown("""
    ### كيفية الاستخدام:
    1. اضغط على "استخراج المعلومات" للاتصال بـ Carfax
    2. أدخل VIN number في الحقل
    3. اضغط على "استخراج المعلومات" مرة أخرى
    4. انتظر حتى يتم استخراج المعلومات
    5. حمّل النتائج كملف JSON
    
    ### ملاحظات:
    - تأكد من وجود ملفات الكوكيز
    - قد تحتاج إلى تسجيل الدخول يدوياً في بعض الأحيان
    - النتائج تعتمد على المعلومات المتاحة في Carfax
    """)

