from playwright.sync_api import sync_playwright
import json
import time
import requests
import logging
import os
from pathlib import Path

# إعدادات Bright Data
BRIGHT_DATA_API_KEY = "3c70c41c-91ff-4ab3-b124-8f24ef695c40"
BRIGHT_DATA_ZONE = "carfaxturbo"
# إذا كان لديك customer_id من Bright Data، أضفه هنا (مثل: "hl_xxxxx")
BRIGHT_DATA_CUSTOMER_ID = None  # يمكنك تغيير هذا إذا كان لديك customer_id
# Zone Password (قد يكون مختلف عن API key) - اتركه None لاستخدام API key
BRIGHT_DATA_ZONE_PASSWORD = None
# إعدادات البروكسي
BRIGHT_DATA_PROXY_SERVER = "brd.superproxy.io"
BRIGHT_DATA_PROXY_PORT = "22225"
# خيارات إضافية
FORCE_PROXY = False  # إذا كان True، سيفشل السكريبت إذا فشل البروكسي
PROXY_CONFIG_FILE = "bright_data_proxy_config.json"
LOG_FILE = "carfax_proxy.log"

# إعداد Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def parse_netscape_cookie_file(file_path):
    """
    تحويل ملف Netscape cookie format إلى تنسيق Playwright cookies
    
    Args:
        file_path: مسار ملف Netscape cookie
    
    Returns:
        list: قائمة بالكوكيز بتنسيق Playwright
    """
    cookies = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            
            # تخطي الأسطر الفارغة والتعليقات
            if not line or line.startswith('#'):
                continue
            
            # تنسيق Netscape: domain, flag, path, secure, expiration, name, value
            # domain	flag	path	secure	expiration	name	value
            parts = line.split('\t')
            
            if len(parts) >= 7:
                domain = parts[0].strip()
                flag = parts[1].strip()  # TRUE/FALSE (subdomain)
                path = parts[2].strip()
                secure = parts[3].strip()  # TRUE/FALSE
                expiration = parts[4].strip()
                name = parts[5].strip()
                value = parts[6].strip()
                
                # بناء cookie object بتنسيق Playwright
                cookie = {
                    "name": name,
                    "value": value,
                    "domain": domain,
                    "path": path,
                    "httpOnly": False,  # Netscape format لا يحدد هذا
                    "secure": secure.upper() == "TRUE",
                    "sameSite": "Lax"  # افتراضي
                }
                
                # تحويل expiration timestamp إلى epoch (Playwright يتوقع epoch timestamp)
                try:
                    expiration_time = int(expiration)
                    # إذا كان 0، يعني session cookie (لا تنتهي) - لا نضيف expires
                    if expiration_time > 0:
                        cookie["expires"] = expiration_time
                except:
                    # إذا فشل التحويل، نترك cookie بدون expires (session cookie)
                    pass
                
                cookies.append(cookie)
        
        logger.info(f"تم تحويل {len(cookies)} كوكي من ملف Netscape format")
        return cookies
        
    except Exception as e:
        logger.error(f"خطأ في تحويل ملف Netscape cookie: {str(e)}")
        raise

def convert_netscape_to_playwright(netscape_file, output_file="carfax_cookies.json"):
    """
    تحويل ملف Netscape cookie إلى تنسيق Playwright وحفظه
    
    Args:
        netscape_file: مسار ملف Netscape cookie
        output_file: ملف الإخراج (JSON)
    
    Returns:
        list: قائمة بالكوكيز المحولة
    """
    logger.info(f"جاري تحويل ملف Netscape cookie: {netscape_file}")
    
    cookies = parse_netscape_cookie_file(netscape_file)
    
    # حفظ الكوكيز في ملف JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, indent=4)
    
    logger.info(f"✓ تم حفظ {len(cookies)} كوكي في {output_file}")
    
    return cookies

def load_cookies_from_netscape(netscape_file="carfax_cookies_netscape.txt"):
    """
    تحميل الكوكيز من ملف Netscape وتحويلها إلى تنسيق Playwright
    
    Args:
        netscape_file: مسار ملف Netscape cookie
    
    Returns:
        list: قائمة بالكوكيز بتنسيق Playwright
    """
    if not os.path.exists(netscape_file):
        logger.warning(f"ملف Netscape cookie غير موجود: {netscape_file}")
        return None
    
    cookies = parse_netscape_cookie_file(netscape_file)
    
    # حفظ الكوكيز المحولة في ملف JSON للاستخدام المستقبلي
    convert_netscape_to_playwright(netscape_file, "carfax_cookies.json")
    
    return cookies

def get_bright_data_proxy_config(username_format=None, customer_id=None, password_type='api_key'):
    """
    الحصول على إعدادات بروكسي Bright Data
    
    Args:
        username_format: صيغة اسم المستخدم:
            - 'customer': brd-customer-{customer_id}-zone-{zone_name}
            - 'zone': zone-{zone_name}
            - 'zone_name_only': {zone_name} فقط
            - 'api_key': استخدام API key كاسم مستخدم
            - None: الصيغة الافتراضية (zone)
        customer_id: معرف العميل (customer_id) إذا كان متوفراً
        password_type: نوع كلمة المرور ('api_key' أو 'zone_password')
    
    Returns:
        dict: إعدادات البروكسي
    """
    # بناء عنوان البروكسي
    proxy_server = f"{BRIGHT_DATA_PROXY_SERVER}:{BRIGHT_DATA_PROXY_PORT}"
    
    # تحديد كلمة المرور
    if password_type == 'zone_password' and BRIGHT_DATA_ZONE_PASSWORD:
        password = BRIGHT_DATA_ZONE_PASSWORD
    else:
        password = BRIGHT_DATA_API_KEY
    
    # بناء اسم المستخدم حسب الصيغة
    if username_format == 'customer' and customer_id:
        username = f"brd-customer-{customer_id}-zone-{BRIGHT_DATA_ZONE}"
    elif username_format == 'zone':
        username = f"zone-{BRIGHT_DATA_ZONE}"
    elif username_format == 'zone_name_only':
        username = BRIGHT_DATA_ZONE
    elif username_format == 'api_key':
        username = BRIGHT_DATA_API_KEY
    else:
        # الصيغة الافتراضية - zone فقط
        username = f"zone-{BRIGHT_DATA_ZONE}"
    
    proxy_config = {
        "server": f"http://{proxy_server}",
        "username": username,
        "password": password
    }
    
    logger.debug(f"إعدادات البروكسي: username_format={username_format}, password_type={password_type}")
    
    return proxy_config

def save_successful_proxy_config(proxy_config):
    """
    حفظ إعدادات البروكسي الناجحة في ملف JSON
    
    Args:
        proxy_config: إعدادات البروكسي الناجحة
    """
    try:
        config_data = {
            "proxy_config": proxy_config,
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "zone": BRIGHT_DATA_ZONE
        }
        with open(PROXY_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=4)
        logger.info(f"تم حفظ إعدادات البروكسي الناجحة في {PROXY_CONFIG_FILE}")
        return True
    except Exception as e:
        logger.error(f"فشل حفظ إعدادات البروكسي: {str(e)}")
        return False

def load_saved_proxy_config():
    """
    تحميل إعدادات البروكسي المحفوظة من ملف JSON
    
    Returns:
        dict: إعدادات البروكسي المحفوظة أو None إذا فشل التحميل
    """
    try:
        if not os.path.exists(PROXY_CONFIG_FILE):
            logger.debug(f"ملف إعدادات البروكسي غير موجود: {PROXY_CONFIG_FILE}")
            return None
        
        with open(PROXY_CONFIG_FILE, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        proxy_config = config_data.get("proxy_config")
        if proxy_config:
            logger.info(f"تم تحميل إعدادات البروكسي المحفوظة من {PROXY_CONFIG_FILE}")
            logger.debug(f"الإعدادات محفوظة منذ: {config_data.get('saved_at', 'غير معروف')}")
            return proxy_config
        return None
    except Exception as e:
        logger.warning(f"فشل تحميل إعدادات البروكسي المحفوظة: {str(e)}")
        return None

def test_proxy_connection(proxy_config, max_retries=3, retry_delay=2):
    """
    اختبار اتصال البروكسي مع retry logic
    
    Args:
        proxy_config: إعدادات البروكسي
        max_retries: عدد المحاولات
        retry_delay: التأخير بين المحاولات (بالثواني)
    
    Returns:
        tuple: (success: bool, ip_address: str or None)
    """
    server = proxy_config['server'].replace('http://', '')
    proxies = {
        "http": f"http://{proxy_config['username']}:{proxy_config['password']}@{server}",
        "https": f"http://{proxy_config['username']}:{proxy_config['password']}@{server}"
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.get(
                "https://api.ipify.org?format=json",
                proxies=proxies,
                timeout=15
            )
            ip_address = response.json()['ip']
            logger.info(f"✓ نجح الاتصال بالبروكسي - IP: {ip_address} (المحاولة {attempt + 1})")
            return True, ip_address
        except requests.exceptions.ProxyError as e:
            if attempt < max_retries - 1:
                wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                logger.warning(f"فشلت المحاولة {attempt + 1}/{max_retries}، إعادة المحاولة بعد {wait_time} ثانية...")
                time.sleep(wait_time)
            else:
                logger.error(f"فشل الاتصال بالبروكسي بعد {max_retries} محاولات: {str(e)}")
        except Exception as e:
            logger.error(f"خطأ غير متوقع في اختبار البروكسي: {str(e)}")
            return False, None
    
    return False, None

def test_bright_data_proxy():
    """
    اختبار اتصال Bright Data proxy مع محاولة جميع الصيغ المحتملة
    
    Returns:
        tuple: (success: bool, proxy_config: dict or None)
    """
    logger.info("بدء اختبار اتصال Bright Data proxy...")
    
    # محاولة تحميل الإعدادات المحفوظة أولاً
    saved_config = load_saved_proxy_config()
    if saved_config:
        logger.info("تم العثور على إعدادات بروكسي محفوظة، جاري اختبارها...")
        success, ip_address = test_proxy_connection(saved_config)
        if success:
            logger.info(f"✓ إعدادات البروكسي المحفوظة تعمل - IP: {ip_address}")
            return True, saved_config
        else:
            logger.warning("إعدادات البروكسي المحفوظة لم تعد تعمل، جاري تجربة صيغ جديدة...")
    
    # بناء قائمة بجميع الصيغ المحتملة للاختبار
    formats_to_try = []
    
    # 1. الصيغة القياسية مع customer_id (إذا كان متوفراً)
    if BRIGHT_DATA_CUSTOMER_ID:
        formats_to_try.append({
            'username_format': 'customer',
            'customer_id': BRIGHT_DATA_CUSTOMER_ID,
            'password_type': 'api_key',
            'description': f'brd-customer-{BRIGHT_DATA_CUSTOMER_ID}-zone-{BRIGHT_DATA_ZONE} مع API key'
        })
        if BRIGHT_DATA_ZONE_PASSWORD:
            formats_to_try.append({
                'username_format': 'customer',
                'customer_id': BRIGHT_DATA_CUSTOMER_ID,
                'password_type': 'zone_password',
                'description': f'brd-customer-{BRIGHT_DATA_CUSTOMER_ID}-zone-{BRIGHT_DATA_ZONE} مع Zone Password'
            })
    
    # 2. zone-{zone_name} مع API key
    formats_to_try.append({
        'username_format': 'zone',
        'customer_id': None,
        'password_type': 'api_key',
        'description': f'zone-{BRIGHT_DATA_ZONE} مع API key'
    })
    
    # 3. zone-{zone_name} مع Zone Password (إذا كان متوفراً)
    if BRIGHT_DATA_ZONE_PASSWORD:
        formats_to_try.append({
            'username_format': 'zone',
            'customer_id': None,
            'password_type': 'zone_password',
            'description': f'zone-{BRIGHT_DATA_ZONE} مع Zone Password'
        })
    
    # 4. {zone_name} فقط مع API key
    formats_to_try.append({
        'username_format': 'zone_name_only',
        'customer_id': None,
        'password_type': 'api_key',
        'description': f'{BRIGHT_DATA_ZONE} فقط مع API key'
    })
    
    # 5. {zone_name} فقط مع Zone Password (إذا كان متوفراً)
    if BRIGHT_DATA_ZONE_PASSWORD:
        formats_to_try.append({
            'username_format': 'zone_name_only',
            'customer_id': None,
            'password_type': 'zone_password',
            'description': f'{BRIGHT_DATA_ZONE} فقط مع Zone Password'
        })
    
    # 6. استخدام API key كاسم مستخدم وكلمة مرور
    formats_to_try.append({
        'username_format': 'api_key',
        'customer_id': None,
        'password_type': 'api_key',
        'description': 'API key كاسم مستخدم وكلمة مرور'
    })
    
    # تجربة جميع الصيغ
    for idx, format_info in enumerate(formats_to_try, 1):
        logger.info(f"جاري تجربة الصيغة {idx}/{len(formats_to_try)}: {format_info['description']}")
        
        try:
            proxy_config = get_bright_data_proxy_config(
                username_format=format_info['username_format'],
                customer_id=format_info['customer_id'],
                password_type=format_info['password_type']
            )
            
            success, ip_address = test_proxy_connection(proxy_config)
            
            if success:
                logger.info(f"✓ نجحت الصيغة: {format_info['description']}")
                logger.info(f"✓ IP Address: {ip_address}")
                logger.info(f"✓ Username: {proxy_config['username']}")
                
                # حفظ الإعدادات الناجحة
                save_successful_proxy_config(proxy_config)
                
                return True, proxy_config
            else:
                logger.debug(f"فشلت الصيغة: {format_info['description']}")
                
        except Exception as e:
            logger.warning(f"خطأ في تجربة الصيغة '{format_info['description']}': {str(e)}")
            continue
    
    # إذا فشلت جميع المحاولات
    logger.error("فشل جميع محاولات الاتصال بالبروكسي")
    if FORCE_PROXY:
        raise Exception("فشل الاتصال بالبروكسي و FORCE_PROXY مفعل - لا يمكن المتابعة بدون بروكسي")
    
    return False, None

def login_carfax_and_save_session():
    """
    تسجيل الدخول التلقائي إلى Carfax وحفظ الجلسة باستخدام Playwright مع Bright Data proxy
    """
    logger.info("بدء عملية تسجيل الدخول إلى Carfax...")
    
    # اختبار البروكسي أولاً
    use_proxy, proxy_config = test_bright_data_proxy()
    
    if use_proxy and proxy_config:
        logger.info(f"✓ سيتم استخدام Bright Data proxy: {BRIGHT_DATA_ZONE}")
    else:
        if FORCE_PROXY:
            logger.error("FORCE_PROXY مفعل وفشل الاتصال بالبروكسي - إيقاف العملية")
            raise Exception("فشل الاتصال بالبروكسي و FORCE_PROXY مفعل")
        logger.warning("⚠ سيتم المتابعة بدون بروكسي...")
        proxy_config = None
    
    with sync_playwright() as p:
        # إعدادات المتصفح
        launch_options = {
            "headless": False  # ضع headless=True لإخفاء المتصفح
        }
        
        # إعدادات السياق مع البروكسي
        context_options = {}
        
        if use_proxy and proxy_config:
            context_options["proxy"] = proxy_config
        
        # تشغيل المتصفح
        browser = p.chromium.launch(**launch_options)
        context = browser.new_context(**context_options)
        page = context.new_page()
        
        try:
            # فتح صفحة تسجيل الدخول
            login_url = "https://auth.carfax.com/u/login?state=hKFo2SBvVnFfUDFxN3A4R1VvX0Q1Y1JFQ0pvbnN5cmdsTVQwRaFur3VuaXZlcnNhbC1sb2dpbqN0aWTZIEQ0cmRrRTQtUDFVU1JuNWVncERLUnF3anB2R0s1QVVjo2NpZNkgdTBFUlpsZzNnbmcwOXRtY2Z4bXozWWVzeUZXV21sb00"
            logger.info("جاري فتح صفحة تسجيل الدخول...")
            page.goto(login_url)
            
            # انتظار تحميل الصفحة
            page.wait_for_load_state('networkidle')
            time.sleep(2)
            
            logger.info("جاري إدخال بيانات تسجيل الدخول...")
            
            # البحث عن حقل اسم المستخدم وإدخال البيانات
            # محاولة عدة طرق للعثور على الحقل
            try:
                page.fill('input[id="username"]', "RFox1708D@Gmail.Com")
                logger.debug("تم إدخال اسم المستخدم باستخدام input[id='username']")
            except:
                try:
                    page.fill('input[name="username"]', "RFox1708D@Gmail.Com")
                    logger.debug("تم إدخال اسم المستخدم باستخدام input[name='username']")
                except:
                    page.fill('input[type="email"]', "RFox1708D@Gmail.Com")
                    logger.debug("تم إدخال اسم المستخدم باستخدام input[type='email']")
            
            time.sleep(1)
            
            # البحث عن حقل كلمة المرور
            try:
                page.fill('input[id="password"]', "D4n1$1708-")
                logger.debug("تم إدخال كلمة المرور باستخدام input[id='password']")
            except:
                page.fill('input[name="password"]', "D4n1$1708-")
                logger.debug("تم إدخال كلمة المرور باستخدام input[name='password']")
            
            time.sleep(1)
            
            logger.info("جاري الضغط على زر تسجيل الدخول...")
            
            # الضغط على زر تسجيل الدخول
            try:
                page.click('button[type="submit"]')
                logger.debug("تم الضغط على زر تسجيل الدخول باستخدام button[type='submit']")
            except:
                try:
                    page.click('button:has-text("Sign in")')
                    logger.debug("تم الضغط على زر تسجيل الدخول باستخدام button:has-text('Sign in')")
                except:
                    page.click('button:has-text("Log in")')
                    logger.debug("تم الضغط على زر تسجيل الدخول باستخدام button:has-text('Log in')")
            
            # انتظار اكتمال تسجيل الدخول
            page.wait_for_load_state('networkidle')
            time.sleep(3)
            
            # التحقق من نجاح تسجيل الدخول
            current_url = page.url
            logger.info(f"الرابط الحالي بعد تسجيل الدخول: {current_url}")
            
            # حفظ الكوكيز (الجلسة)
            cookies = context.cookies()
            
            # حفظ الكوكيز في ملف JSON
            with open('carfax_cookies.json', 'w', encoding='utf-8') as f:
                json.dump(cookies, f, indent=4)
            
            logger.info("✓ تم حفظ الجلسة بنجاح في ملف carfax_cookies.json")
            
            # حفظ حالة المتصفح الكاملة (أفضل طريقة)
            context.storage_state(path="carfax_session.json")
            logger.info("✓ تم حفظ حالة الجلسة الكاملة في ملف carfax_session.json")
            
            # إبقاء المتصفح مفتوحاً لمدة 30 ثانية للتحقق
            logger.info("المتصفح سيبقى مفتوحاً لمدة 30 ثانية للتحقق من نجاح تسجيل الدخول...")
            time.sleep(30)
            
        except Exception as e:
            logger.error(f"حدث خطأ أثناء تسجيل الدخول: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise
        
        finally:
            browser.close()

def load_session_and_access():
    """
    تحميل الجلسة المحفوظة والوصول إلى الموقع مع البروكسي
    """
    logger.info("بدء تحميل الجلسة المحفوظة...")
    
    # اختبار البروكسي
    use_proxy, proxy_config = test_bright_data_proxy()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        
        context_options = {"storage_state": "carfax_session.json"}
        
        if use_proxy and proxy_config:
            context_options["proxy"] = proxy_config
            logger.info(f"✓ سيتم استخدام Bright Data proxy: {BRIGHT_DATA_ZONE}")
        else:
            if FORCE_PROXY:
                logger.error("FORCE_PROXY مفعل وفشل الاتصال بالبروكسي - إيقاف العملية")
                browser.close()
                raise Exception("فشل الاتصال بالبروكسي و FORCE_PROXY مفعل")
            logger.warning("⚠ سيتم المتابعة بدون بروكسي...")
        
        context = browser.new_context(**context_options)
        page = context.new_page()
        
        try:
            # فتح الموقع
            logger.info("جاري فتح الموقع باستخدام الجلسة المحفوظة...")
            page.goto("https://www.carfax.com")
            page.wait_for_load_state('networkidle')
            
            logger.info("✓ تم تحميل الجلسة بنجاح!")
            logger.info(f"الرابط الحالي: {page.url}")
            
            time.sleep(10)
            
        except Exception as e:
            logger.error(f"حدث خطأ أثناء تحميل الجلسة: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise
        
        finally:
            browser.close()

def clear_browser_cache_and_storage():
    """
    مسح الـ cache والـ storage للمتصفح (يتم تنفيذه عند إنشاء context جديد بدون storage_state)
    """
    logger.info("سيتم إنشاء سياق متصفح جديد بدون cache أو storage...")
    # في Playwright، إنشاء context جديد بدون storage_state يضمن بداية نظيفة
    return True

def validate_cookies(cookies):
    """
    التحقق من صحة الكوكيز وإزالة المنتهية الصلاحية
    
    Args:
        cookies: قائمة بالكوكيز
    
    Returns:
        list: قائمة بالكوكيز الصالحة فقط
    """
    import time
    current_time = int(time.time())
    valid_cookies = []
    
    for cookie in cookies:
        # التحقق من وجود الحقول المطلوبة
        if not all(key in cookie for key in ['name', 'value', 'domain', 'path']):
            logger.warning(f"تخطي كوكي غير صالح (ناقص حقول): {cookie.get('name', 'unknown')}")
            continue
        
        # التحقق من expiration
        if 'expires' in cookie:
            if cookie['expires'] > current_time:
                valid_cookies.append(cookie)
            else:
                logger.debug(f"تخطي كوكي منتهي: {cookie.get('name')} (expires: {cookie['expires']}, current: {current_time})")
        else:
            # session cookies (بدون expires) صالحة
            valid_cookies.append(cookie)
    
    logger.info(f"تم العثور على {len(valid_cookies)} كوكي صالح من أصل {len(cookies)}")
    return valid_cookies

def start_scraping_with_cookies(url="https://www.carfaxonline.com", keep_browser_open=True, use_cookies_only=False, clear_cache=True, headless=True):
    """
    تحميل الكوكيز المحفوظة وبدء الـ scraping مباشرة (تخطي تسجيل الدخول)
    
    Args:
        url: الرابط للبدء منه
        keep_browser_open: إذا كان True، سيبقى المتصفح مفتوحاً للـ scraping
        use_cookies_only: إذا كان True، سيستخدم الكوكيز فقط (بدون session file)
        clear_cache: إذا كان True، سيبدأ بسياق نظيف بدون cache
        headless: إذا كان True، سيعمل المتصفح في وضع headless (بدون واجهة مرئية)
    
    Returns:
        tuple: (playwright, browser, context, page) للاستخدام في scraping
               يجب الاحتفاظ بـ playwright object لتجنب إغلاق المتصفح
    """
    logger.info("بدء تحميل الكوكيز المحفوظة للـ scraping...")
    
    if clear_cache:
        clear_browser_cache_and_storage()
    
    # اختبار البروكسي (اختياري)
    use_proxy, proxy_config = test_bright_data_proxy()
    
    # إنشاء playwright instance (يجب الاحتفاظ به)
    playwright = sync_playwright().start()
    
    try:
        browser = playwright.chromium.launch(headless=headless)
        
        # إعدادات السياق مع الكوكيز المحفوظة
        context_options = {}
        cookies_to_add = None
        
        # إذا كان use_cookies_only = True، استخدم الكوكيز فقط (تخطي session file)
        if use_cookies_only:
            logger.info("استخدام الكوكيز فقط (تخطي session file)...")
            # تحميل الكوكيز من ملف JSON أو Netscape
            if os.path.exists("carfax_cookies.json"):
                with open("carfax_cookies.json", 'r', encoding='utf-8') as f:
                    cookies_to_add = json.load(f)
                logger.info("✓ تم تحميل الكوكيز من carfax_cookies.json")
            elif os.path.exists("carfax_cookies_netscape.txt"):
                logger.info("جاري تحويل الكوكيز من ملف Netscape format...")
                cookies_to_add = load_cookies_from_netscape("carfax_cookies_netscape.txt")
                if not cookies_to_add:
                    logger.warning("⚠ فشل تحويل الكوكيز من ملف Netscape format!")
                    browser.close()
                    playwright.stop()
                    raise FileNotFoundError("فشل تحويل الكوكيز من ملف Netscape format")
                logger.info("✓ تم تحميل وتحويل الكوكيز من ملف Netscape format")
            else:
                logger.warning("⚠ لم يتم العثور على ملفات الكوكيز!")
                browser.close()
                playwright.stop()
                raise FileNotFoundError("لم يتم العثور على carfax_cookies.json أو carfax_cookies_netscape.txt")
        else:
            # الطريقة العادية: محاولة تحميل session file أولاً
            if os.path.exists("carfax_session.json"):
                context_options["storage_state"] = "carfax_session.json"
                logger.info("✓ تم تحميل الجلسة من carfax_session.json")
            elif os.path.exists("carfax_cookies.json"):
                # إذا لم يكن هناك session file، استخدم cookies مباشرة
                with open("carfax_cookies.json", 'r', encoding='utf-8') as f:
                    cookies_to_add = json.load(f)
                logger.info("✓ تم تحميل الكوكيز من carfax_cookies.json")
            elif os.path.exists("carfax_cookies_netscape.txt"):
                # تحميل الكوكيز من ملف Netscape format
                logger.info("جاري تحويل الكوكيز من ملف Netscape format...")
                cookies_to_add = load_cookies_from_netscape("carfax_cookies_netscape.txt")
                if not cookies_to_add:
                    logger.warning("⚠ فشل تحويل الكوكيز من ملف Netscape format!")
                    browser.close()
                    playwright.stop()
                    raise FileNotFoundError("فشل تحويل الكوكيز من ملف Netscape format")
                logger.info("✓ تم تحميل وتحويل الكوكيز من ملف Netscape format")
            else:
                logger.warning("⚠ لم يتم العثور على ملفات الجلسة أو الكوكيز!")
                browser.close()
                playwright.stop()
                raise FileNotFoundError("لم يتم العثور على carfax_session.json أو carfax_cookies.json أو carfax_cookies_netscape.txt")
        
        # إضافة البروكسي إذا كان متوفراً
        if use_proxy and proxy_config:
            context_options["proxy"] = proxy_config
            logger.info(f"✓ سيتم استخدام Bright Data proxy: {BRIGHT_DATA_ZONE}")
        else:
            if FORCE_PROXY:
                logger.warning("⚠ FORCE_PROXY مفعل لكن البروكسي غير متوفر - سيتم المتابعة بدون بروكسي")
            else:
                logger.info("⚠ سيتم المتابعة بدون بروكسي...")
        
        # إنشاء context (بدون cookies في context_options)
        context = browser.new_context(**context_options)
        
        # إضافة الكوكيز بعد إنشاء context (إذا كانت متوفرة)
        if cookies_to_add:
            # تنظيف الكوكيز المنتهية الصلاحية
            cookies_to_add = validate_cookies(cookies_to_add)
            
            if not cookies_to_add:
                logger.warning("⚠ جميع الكوكيز منتهية الصلاحية أو غير صالحة!")
                page = context.new_page()
            else:
                # يجب فتح صفحة أولاً قبل إضافة الكوكيز
                page = context.new_page()
                # الانتقال إلى domain الصحيح أولاً (مهم جداً!)
                logger.info("جاري الانتقال إلى domain الصحيح قبل إضافة الكوكيز...")
                page.goto("https://www.carfaxonline.com")
                page.wait_for_load_state('domcontentloaded')
                
                # إضافة الكوكيز
                try:
                    context.add_cookies(cookies_to_add)
                    logger.info(f"✓ تم إضافة {len(cookies_to_add)} كوكي إلى المتصفح")
                except Exception as e:
                    logger.error(f"خطأ في إضافة الكوكيز: {str(e)}")
                    # محاولة إضافة الكوكيز واحداً تلو الآخر
                    logger.info("محاولة إضافة الكوكيز واحداً تلو الآخر...")
                    successful_cookies = 0
                    for cookie in cookies_to_add:
                        try:
                            context.add_cookies([cookie])
                            successful_cookies += 1
                        except Exception as cookie_error:
                            logger.warning(f"فشل إضافة كوكي {cookie.get('name')}: {str(cookie_error)}")
                    logger.info(f"✓ تم إضافة {successful_cookies} من أصل {len(cookies_to_add)} كوكي")
                
                # تحديث الصفحة بعد إضافة الكوكيز
                logger.info("جاري تحديث الصفحة بعد إضافة الكوكيز...")
                page.reload(wait_until='networkidle')
        else:
            page = context.new_page()
            # فتح الموقع
            logger.info(f"جاري فتح الموقع: {url}")
            page.goto(url)
            page.wait_for_load_state('networkidle')
        
        logger.info("✓ تم تحميل الجلسة بنجاح!")
        logger.info(f"الرابط الحالي: {page.url}")
        
        # انتظار قصير للتأكد من تحميل الصفحة بالكامل
        time.sleep(2)
        
        # التحقق من أن المستخدم مسجل دخول
        login_detected = False
        
        # التحقق من URL
        if "login" in page.url.lower() or "auth" in page.url.lower():
            login_detected = True
            logger.warning("⚠ يبدو أن الجلسة منتهية أو غير صالحة - تم اكتشاف صفحة تسجيل الدخول في URL")
        
        # التحقق من وجود عناصر تسجيل الدخول في الصفحة
        try:
            login_elements = page.query_selector_all('input[type="password"], button:has-text("Sign in"), button:has-text("Log in"), input[name="password"], input[id="password"]')
            if login_elements and len(login_elements) > 0:
                login_detected = True
                logger.warning(f"⚠ تم اكتشاف {len(login_elements)} عنصر تسجيل دخول في الصفحة - قد تكون الكوكيز غير صالحة")
        except Exception as e:
            logger.debug(f"خطأ في البحث عن عناصر تسجيل الدخول: {str(e)}")
        
        if not login_detected:
            logger.info("✓ يبدو أن الجلسة صالحة والوصول ناجح - لا توجد عناصر تسجيل دخول")
        else:
            logger.warning("⚠ قد تحتاج إلى تسجيل دخول جديد أو تحديث الكوكيز")
        
        if keep_browser_open:
            logger.info("المتصفح سيبقى مفتوحاً للـ scraping...")
            return playwright, browser, context, page
        else:
            time.sleep(5)
            browser.close()
            playwright.stop()
            return None, None, None, None
                
    except Exception as e:
        logger.error(f"حدث خطأ أثناء تحميل الجلسة: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        try:
            browser.close()
        except:
            pass
        try:
            playwright.stop()
        except:
            pass
        raise

def scrape_carfax_data(page, search_query=None):
    """
    مثال على دالة للـ scraping (يمكنك تخصيصها حسب احتياجاتك)
    
    Args:
        page: Playwright page object
        search_query: استعلام البحث (اختياري)
    
    Returns:
        dict: البيانات المستخرجة
    """
    logger.info("بدء عملية الـ scraping...")
    
    try:
        # مثال: البحث عن VIN أو معلومات سيارة
        if search_query:
            # ابحث عن حقل البحث وأدخل الاستعلام
            try:
                search_input = page.wait_for_selector(
                    'input[type="search"], input[name="search"], input[id="search"], input[placeholder*="search" i], input[placeholder*="VIN" i]',
                    timeout=5000
                )
                if search_input:
                    search_input.fill(search_query)
                    logger.info(f"تم إدخال استعلام البحث: {search_query}")
                    
                    # اضغط على زر البحث
                    search_button = page.query_selector('button[type="submit"], button:has-text("Search"), button:has-text("بحث")')
                    if search_button:
                        search_button.click()
                        page.wait_for_load_state('networkidle')
                        logger.info("تم الضغط على زر البحث")
            except Exception as e:
                logger.warning(f"لم يتم العثور على حقل البحث: {str(e)}")
        
        # انتظار تحميل النتائج
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # مثال: استخراج البيانات
        # يمكنك تخصيص هذا الجزء حسب ما تريد استخراجه
        title = page.title()
        current_url = page.url
        
        logger.info(f"عنوان الصفحة: {title}")
        logger.info(f"الرابط الحالي: {current_url}")
        
        # يمكنك إضافة المزيد من كود الـ scraping هنا
        # مثل: استخراج النصوص، الصور، الجداول، إلخ
        
        return {
            "title": title,
            "url": current_url,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
    except Exception as e:
        logger.error(f"حدث خطأ أثناء الـ scraping: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise

if __name__ == "__main__":
    # خيار 0: تحويل ملف Netscape cookie إلى تنسيق Playwright (استخدم هذا مرة واحدة)
    # convert_netscape_to_playwright("carfax_cookies_netscape.txt", "carfax_cookies.json")
    
    # خيار 1: تسجيل الدخول وحفظ الجلسة (استخدم هذا لتسجيل الدخول مرة أخرى)
    # login_carfax_and_save_session()
    
    # خيار 2: استخدام الكوكيز المحفوظة وبدء الـ scraping مباشرة
    # use_cookies_only=False: استخدام session file إذا كان متوفراً (أفضل)
    # clear_cache=True: مسح الـ cache والبدء بسياق نظيف
    playwright, browser, context, page = start_scraping_with_cookies(
        url="https://www.carfaxonline.com",
        keep_browser_open=True,
        use_cookies_only=False,  # استخدام session file إذا كان متوفراً
        clear_cache=True  # مسح الـ cache
    )
    
    if page:
        try:
            # مثال على الـ scraping
            # data = scrape_carfax_data(page, search_query="VIN123456789")
            
            # أو يمكنك كتابة كود الـ scraping الخاص بك هنا
            logger.info("المتصفح جاهز للـ scraping - يمكنك كتابة كود الـ scraping الخاص بك")
            
            # مثال: الانتظار لإدخال كود الـ scraping يدوياً
            input("اضغط Enter لإغلاق المتصفح...")
            
        finally:
            browser.close()
            playwright.stop()
    
    # خيار 3: استخدام الجلسة المحفوظة فقط (بدون scraping)
    # load_session_and_access()

