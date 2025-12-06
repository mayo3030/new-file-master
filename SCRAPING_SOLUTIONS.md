# حلول استخراج البيانات من Carfax

## 📋 المشكلة الحالية

بعد إدخال VIN والبحث، الموقع يعرض "Page Not Found" أو "An unexpected error has occurred".

## ✅ الحلول المتاحة

### **الحل 1: استخدام السكريبت المحسّن (`vin_scraper_advanced.py`)**

هذا السكريبت يجرب عدة طرق مختلفة تلقائياً:

```bash
python vin_scraper_advanced.py
```

**المميزات:**
- ✅ يجرب الانتقال مباشرة إلى رابط VIN (عدة صيغ مختلفة)
- ✅ يستخدم JavaScript لتنفيذ البحث
- ✅ يراقب Network requests لمعرفة API calls
- ✅ ينتظر أطول مع مراقبة التغييرات
- ✅ يحفظ HTML و JSON للفحص
- ✅ يسجل logs مفصلة في `vin_scraper.log`

**الطرق التي يجربها:**
1. `https://www.carfaxonline.com/vhr/{VIN}`
2. `https://www.carfaxonline.com/vhr?vin={VIN}`
3. `https://www.carfaxonline.com/vhr/report/{VIN}`
4. استخدام صفحة البحث مع JavaScript
5. إرسال النموذج برمجياً

### **الحل 2: استخدام Dashboard المحسّن (`carfax_dashboard_simple.py`)**

```bash
streamlit run carfax_dashboard_simple.py
```

**المميزات:**
- ✅ واجهة سهلة الاستخدام
- ✅ يجرب طرق متعددة تلقائياً
- ✅ يحفظ HTML و JSON
- ✅ يعرض معلومات مفصلة عن العملية

### **الحل 3: فتح المتصفح يدوياً والفحص**

استخدم `debug_scraper.py` لفتح المتصفح وفحص الصفحة يدوياً:

```bash
python debug_scraper.py
```

**ما يمكنك فحصه:**
1. **Network Tab (F12)** - لمعرفة API calls:
   - افتح DevTools (F12)
   - اذهب إلى Network tab
   - أدخل VIN يدوياً
   - راقب الطلبات المرسلة
   - ابحث عن requests تحتوي على "api" أو "search" أو "vhr"

2. **Console Tab** - للتحقق من JavaScript errors:
   - افتح Console tab
   - ابحث عن أي أخطاء JavaScript

3. **Elements Tab** - لفحص HTML:
   - افحص حقل VIN
   - افحص أزرار البحث
   - افحص النماذج (forms)

### **الحل 4: استخدام API مباشرة (إن كان متوفراً)**

من HTML الصفحة، يبدو أن الموقع يستخدم:
- `https://dealers.carfax.com/api/`
- `https://helix.carfax.com/search/v2/`

يمكنك محاولة استخدام هذه APIs مباشرة باستخدام `requests`:

```python
import requests

# مثال (يحتاج إلى cookies من المتصفح)
headers = {
    'Cookie': '...',  # من المتصفح
    'User-Agent': '...'
}

response = requests.get(
    'https://helix.carfax.com/search/v2/...',
    headers=headers
)
```

### **الحل 5: استخدام Selenium بدلاً من Playwright**

إذا استمرت المشاكل مع Playwright، يمكن تجربة Selenium:

```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

driver = webdriver.Chrome()
driver.get("https://www.carfaxonline.com/vhr")
# ... إلخ
```

## 🔍 خطوات استكشاف الأخطاء

### 1. التحقق من VIN
- تأكد أن VIN صحيح (17 حرف)
- جرب VIN آخر معروف أنه موجود في Carfax

### 2. التحقق من الجلسة
- تأكد أن الكوكيز صالحة
- جرب تسجيل الدخول يدوياً مرة أخرى
- احفظ الكوكيز الجديدة

### 3. فحص Network Requests
- افتح المتصفح مع `debug_scraper.py`
- أدخل VIN يدوياً
- راقب Network tab
- ابحث عن:
  - API endpoints المستخدمة
  - Headers المطلوبة
  - Parameters المرسلة

### 4. فحص JavaScript
- افتح Console tab
- ابحث عن أخطاء
- جرب تنفيذ JavaScript يدوياً

### 5. التحقق من Timing
- قد يحتاج الموقع وقت أطول للتحميل
- جرب زيادة وقت الانتظار
- استخدم `wait_for_selector` بدلاً من `time.sleep`

## 📝 ملاحظات مهمة

1. **VIN غير موجود**: إذا كان VIN غير موجود في قاعدة بيانات Carfax، سيظهر "Page Not Found"

2. **حماية Bot**: الموقع قد يكتشف أنك تستخدم bot ويمنع الوصول

3. **Rate Limiting**: قد يكون هناك حد لعدد الطلبات

4. **Session Expiry**: الجلسة قد تنتهي صلاحيتها

## 🚀 التوصيات

1. **ابدأ بـ `vin_scraper_advanced.py`** - يجرب جميع الطرق تلقائياً
2. **افحص Network requests** - لمعرفة كيف يعمل الموقع فعلياً
3. **استخدم VIN صحيح** - تأكد أن VIN موجود في Carfax
4. **احفظ HTML** - للفحص اللاحق
5. **راجع Logs** - في `vin_scraper.log` للتفاصيل

## 📞 إذا استمرت المشاكل

1. افتح المتصفح يدوياً
2. سجّل الدخول يدوياً
3. أدخل VIN يدوياً
4. راقب ما يحدث
5. احفظ Network requests
6. شارك المعلومات للتحليل


