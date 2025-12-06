"""
Carfax VIN Scraper Dashboard
لوحة تحكم لاستخراج معلومات VIN من Carfax
"""

import streamlit as st
import json
import time
from carfax_login import start_scraping_with_cookies, scrape_carfax_data
import logging
import re
from datetime import datetime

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
    
    use_proxy = st.checkbox("استخدام البروكسي", value=False)
    headless_mode = st.checkbox("وضع Headless (إخفاء المتصفح)", value=False)
    
    st.markdown("---")
    st.info("💡 أدخل VIN number واضغط على 'استخراج المعلومات'")

# الحالة الرئيسية
if 'browser_session' not in st.session_state:
    st.session_state.browser_session = None
    st.session_state.page = None
    st.session_state.playwright = None
    st.session_state.context = None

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

# قسم النتائج
if scrape_button and vin_number:
    if not vin_number.strip():
        st.error("⚠️ يرجى إدخال VIN number")
    else:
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
                
                st.success("✓ تم الاتصال بـ Carfax بنجاح!")
                
            except Exception as e:
                st.error(f"❌ خطأ في الاتصال: {str(e)}")
                st.stop()
        
        # البحث عن VIN
        with st.spinner(f"جاري البحث عن معلومات VIN: {vin_number}..."):
            try:
                # الانتقال إلى صفحة البحث
                page.goto("https://www.carfaxonline.com/vhr")
                page.wait_for_load_state('networkidle')
                time.sleep(2)
                
                # البحث عن حقل VIN وإدخال الرقم
                try:
                    # محاولة عدة طرق للعثور على حقل VIN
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
                                break
                        except:
                            continue
                    
                    if vin_input:
                        vin_input.fill(vin_number)
                        st.info(f"✓ تم إدخال VIN: {vin_number}")
                        
                        # البحث عن زر البحث والضغط عليه
                        search_button = None
                        button_selectors = [
                            'button[type="submit"]',
                            'button:has-text("Search")',
                            'button:has-text("بحث")',
                            'button:has-text("Get Report")',
                            'button:has-text("View Report")'
                        ]
                        
                        for selector in button_selectors:
                            try:
                                search_button = page.query_selector(selector)
                                if search_button:
                                    break
                            except:
                                continue
                        
                        if search_button:
                            search_button.click()
                            page.wait_for_load_state('networkidle')
                            time.sleep(3)
                            st.success("✓ تم البحث بنجاح!")
                        else:
                            st.warning("⚠️ لم يتم العثور على زر البحث - جاري محاولة Enter")
                            vin_input.press('Enter')
                            page.wait_for_load_state('networkidle')
                            time.sleep(3)
                    else:
                        st.error("❌ لم يتم العثور على حقل VIN")
                        st.stop()
                        
                except Exception as e:
                    st.error(f"❌ خطأ في البحث: {str(e)}")
                    st.stop()
                
                # استخراج المعلومات
                with st.spinner("جاري استخراج المعلومات..."):
                    try:
                        # انتظار تحميل الصفحة
                        page.wait_for_load_state('networkidle')
                        time.sleep(2)
                        
                        # الحصول على محتوى الصفحة
                        page_content = page.content()
                        current_url = page.url
                        
                        # استخراج المعلومات الأساسية
                        st.header("📊 النتائج")
                        
                        # معلومات الصفحة
                        st.subheader("🔗 معلومات الصفحة")
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("VIN Number", vin_number)
                        with col2:
                            st.metric("URL", current_url)
                        
                        # محاولة استخراج معلومات إضافية من الصفحة
                        st.subheader("📋 معلومات السيارة")
                        
                        vehicle_data = {}
                        
                        # البحث عن عناصر المعلومات في الصفحة
                        try:
                            # استخراج معلومات أساسية
                            page_title = page.title()
                            vehicle_data['title'] = page_title
                            
                            # محاولة استخراج معلومات من النصوص
                            page_text = page.inner_text()
                            
                            # البحث عن معلومات محددة باستخدام regex
                            # Year, Make, Model
                            year_make_model = re.search(r'(\d{4})\s+([A-Za-z]+)\s+([A-Za-z\s]+)', page_text)
                            if year_make_model:
                                vehicle_data['year'] = year_make_model.group(1)
                                vehicle_data['make'] = year_make_model.group(2)
                                vehicle_data['model'] = year_make_model.group(3)
                            
                            # Mileage
                            mileage = re.search(r'(\d{1,3}(?:,\d{3})*)\s*(?:miles|mile|mi)', page_text, re.IGNORECASE)
                            if mileage:
                                vehicle_data['mileage'] = mileage.group(1)
                            
                            # عرض المعلومات المستخرجة
                            if vehicle_data:
                                col1, col2, col3 = st.columns(3)
                                if 'year' in vehicle_data:
                                    with col1:
                                        st.metric("السنة", vehicle_data.get('year', 'N/A'))
                                if 'make' in vehicle_data:
                                    with col2:
                                        st.metric("الماركة", vehicle_data.get('make', 'N/A'))
                                if 'model' in vehicle_data:
                                    with col3:
                                        st.metric("الموديل", vehicle_data.get('model', 'N/A'))
                                if 'mileage' in vehicle_data:
                                    st.metric("المسافة المقطوعة", f"{vehicle_data.get('mileage', 'N/A')} miles")
                            
                            # محاولة استخراج النصوص الرئيسية
                            main_content = page.query_selector('main, .main-content, .vehicle-info, .report-content, .vhr-content')
                            if main_content:
                                text_content = main_content.inner_text()
                                if text_content:
                                    st.subheader("📄 محتوى التقرير")
                                    st.text_area("", text_content, height=400, key="report_content")
                            
                            # محاولة استخراج الجداول
                            tables = page.query_selector_all('table')
                            if tables:
                                st.subheader("📊 الجداول")
                                for i, table in enumerate(tables, 1):
                                    with st.expander(f"جدول {i}"):
                                        table_html = table.inner_html()
                                        st.markdown(table_html, unsafe_allow_html=True)
                            
                            # محاولة استخراج الصور
                            images = page.query_selector_all('img[src*="vehicle"], img[alt*="vehicle"], img[alt*="car"], img[src*="vin"]')
                            if images:
                                st.subheader("🖼️ الصور")
                                image_cols = st.columns(min(3, len(images)))
                                for idx, img in enumerate(images[:6]):  # أول 6 صور
                                    img_src = img.get_attribute('src')
                                    if img_src and img_src.startswith('http'):
                                        with image_cols[idx % 3]:
                                            try:
                                                st.image(img_src, width=200, caption=img.get_attribute('alt') or f"صورة {idx+1}")
                                            except:
                                                pass
                            
                                # حفظ البيانات المستخرجة
                            if 'vehicle_data' not in locals():
                                vehicle_data = {}
                            vehicle_data['page_text'] = page_text[:10000] if 'page_text' in locals() else ""
                            vehicle_data['url'] = current_url
                            vehicle_data['timestamp'] = datetime.now().isoformat()
                            
                        except Exception as e:
                            st.warning(f"⚠️ خطأ في استخراج بعض المعلومات: {str(e)}")
                            import traceback
                            st.code(traceback.format_exc())
                            if 'vehicle_data' not in locals():
                                vehicle_data = {}
                        
                        # حفظ النتائج
                        st.subheader("💾 حفظ النتائج")
                        # التأكد من وجود المتغيرات
                        if 'vehicle_data' not in locals():
                            vehicle_data = {}
                        if 'page_content' not in locals():
                            page_content = ""
                        
                        results = {
                            "vin": vin_number,
                            "url": current_url,
                            "timestamp": datetime.now().isoformat(),
                            "vehicle_data": vehicle_data,
                            "page_content": page_content[:10000]
                        }
                        
                        results_json = json.dumps(results, indent=2, ensure_ascii=False)
                        st.download_button(
                            label="📥 تحميل النتائج (JSON)",
                            data=results_json,
                            file_name=f"carfax_vin_{vin_number}_{int(time.time())}.json",
                            mime="application/json"
                        )
                        
                        # عرض ملخص
                        st.success(f"✅ تم استخراج معلومات VIN: {vin_number} بنجاح!")
                        
                    except Exception as e:
                        st.error(f"❌ خطأ في استخراج المعلومات: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
                
            except Exception as e:
                st.error(f"❌ خطأ عام: {str(e)}")
                import traceback
                st.code(traceback.format_exc())

# قسم إدارة الجلسة
st.markdown("---")
st.header("🔧 إدارة الجلسة")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 تحديث الصفحة"):
        if st.session_state.page:
            try:
                st.session_state.page.reload()
                st.success("✓ تم تحديث الصفحة")
            except Exception as e:
                st.error(f"❌ خطأ: {str(e)}")

with col2:
    if st.button("📸 لقطة شاشة"):
        if st.session_state.page:
            try:
                screenshot = st.session_state.page.screenshot()
                st.image(screenshot, caption="لقطة شاشة الصفحة الحالية")
            except Exception as e:
                st.error(f"❌ خطأ: {str(e)}")

with col3:
    if st.button("🚪 إغلاق المتصفح"):
        if st.session_state.browser_session:
            try:
                st.session_state.browser_session.close()
                st.session_state.playwright.stop()
                st.session_state.browser_session = None
                st.session_state.page = None
                st.success("✓ تم إغلاق المتصفح")
                st.rerun()
            except Exception as e:
                st.error(f"❌ خطأ: {str(e)}")

# معلومات إضافية
st.markdown("---")
with st.expander("ℹ️ معلومات إضافية"):
    st.markdown("""
    ### كيفية الاستخدام:
    1. أدخل VIN number في الحقل أعلاه
    2. اضغط على "استخراج المعلومات"
    3. انتظر حتى يتم استخراج المعلومات
    4. يمكنك تحميل النتائج كملف JSON
    
    ### ملاحظات:
    - تأكد من أن الكوكيز صالحة
    - قد تحتاج إلى تسجيل الدخول يدوياً في بعض الأحيان
    - النتائج تعتمد على المعلومات المتاحة في Carfax
    """)

