# دليل إعداد Bright Data Proxy

## نظرة عامة

هذا الدليل يشرح كيفية إعداد واستخدام بروكسي Bright Data مع سكريبت تسجيل الدخول التلقائي إلى Carfax.

## الصيغ المدعومة للمصادقة

السكريبت يدعم تلقائياً جميع الصيغ التالية للمصادقة مع بروكسي Bright Data:

### 1. الصيغة القياسية (مع Customer ID)
```
Username: brd-customer-{CUSTOMER_ID}-zone-{ZONE_NAME}
Password: API Key أو Zone Password
```

### 2. صيغة Zone (بدون Customer ID)
```
Username: zone-{ZONE_NAME}
Password: API Key أو Zone Password
```

### 3. صيغة Zone Name فقط
```
Username: {ZONE_NAME}
Password: API Key أو Zone Password
```

### 4. استخدام API Key مباشرة
```
Username: API Key
Password: API Key
```

## كيفية الحصول على بيانات البروكسي من Bright Data Dashboard

### الخطوة 1: تسجيل الدخول
1. سجل الدخول إلى حسابك في [Bright Data](https://brightdata.com)
2. اذهب إلى قسم **"Zones"** أو **"Proxies"**

### الخطوة 2: البحث عن Zone
1. ابحث عن Zone: `carfaxturbo`
2. اضغط على Zone للدخول إلى إعداداته

### الخطوة 3: جمع المعلومات
من صفحة Zone، ابحث عن قسم **"Proxy Access"** أو **"Connection Details"**:

- **Host/Server**: عادة `brd.superproxy.io` أو `zproxy.lum-superproxy.io`
- **Port**: عادة `22225`
- **Customer ID**: 
  - قد يكون في صفحة Profile أو Account Settings
  - قد يكون في صيغة: `hl_xxxxx` أو رقم أو نص آخر
  - إذا لم تجده، يمكنك استخدام الصيغ الأخرى بدون Customer ID
- **Zone Password**: 
  - قد يكون مختلف عن API Key
  - ابحث في إعدادات Zone عن "Password" أو "Zone Password"

### الخطوة 4: تحديث الكود
بعد الحصول على المعلومات، قم بتحديث المتغيرات في `carfax_login.py`:

```python
BRIGHT_DATA_API_KEY = "your_api_key_here"
BRIGHT_DATA_ZONE = "carfaxturbo"
BRIGHT_DATA_CUSTOMER_ID = "your_customer_id"  # إذا كان متوفراً
BRIGHT_DATA_ZONE_PASSWORD = "your_zone_password"  # إذا كان مختلف عن API key
BRIGHT_DATA_PROXY_SERVER = "brd.superproxy.io"  # إذا كان مختلف
BRIGHT_DATA_PROXY_PORT = "22225"  # إذا كان مختلف
```

## آلية العمل التلقائية

السكريبت يعمل بالطريقة التالية:

1. **محاولة تحميل الإعدادات المحفوظة**: 
   - إذا كان هناك إعدادات بروكسي محفوظة مسبقاً في `bright_data_proxy_config.json`
   - سيتم اختبارها أولاً

2. **تجربة جميع الصيغ تلقائياً**:
   - إذا لم تكن هناك إعدادات محفوظة أو فشلت
   - سيتم تجربة جميع الصيغ المحتملة بالترتيب
   - كل صيغة يتم اختبارها مع retry logic (3 محاولات مع exponential backoff)

3. **حفظ الإعدادات الناجحة**:
   - عند نجاح أي صيغة، يتم حفظها في `bright_data_proxy_config.json`
   - في المرات القادمة، سيتم استخدام الإعدادات المحفوظة مباشرة

## الخيارات المتقدمة

### FORCE_PROXY
```python
FORCE_PROXY = True  # إذا كان True، سيفشل السكريبت إذا فشل البروكسي
```

إذا كان `FORCE_PROXY = True`:
- السكريبت لن يعمل بدون بروكسي
- في حالة فشل جميع محاولات الاتصال بالبروكسي، سيتم إيقاف العملية

### Logging
جميع العمليات يتم تسجيلها في:
- **Console**: للعرض المباشر
- **File**: `carfax_proxy.log` لحفظ السجلات

مستويات الـ Logging:
- **INFO**: معلومات عامة عن العملية
- **WARNING**: تحذيرات (مثل فشل صيغة معينة)
- **ERROR**: أخطاء حرجة
- **DEBUG**: معلومات تفصيلية للتشخيص

## استكشاف الأخطاء

### المشكلة 1: 407 Invalid Auth
**السبب**: صيغة اسم المستخدم أو كلمة المرور غير صحيحة

**الحلول**:
1. تأكد من صحة Customer ID (إن كان مستخدماً)
2. جرب Zone Password بدلاً من API Key
3. تحقق من أن Zone نشط وله رصيد كافي
4. راجع ملف `carfax_proxy.log` لمعرفة الصيغ التي تم تجربتها

### المشكلة 2: Connection Timeout
**السبب**: مشكلة في الاتصال بالبروكسي

**الحلول**:
1. تحقق من إعدادات Firewall
2. تأكد من اتصال الإنترنت
3. جرب منفذ مختلف (إذا كان متوفراً)
4. تحقق من أن البروكسي متاح في منطقتك

### المشكلة 3: Customer ID غير معروف
**الحلول**:
1. ابحث في Dashboard عن "Account Settings" أو "Profile"
2. Customer ID قد يكون في:
   - عنوان URL عند تسجيل الدخول
   - صفحة Billing
   - صفحة API Keys
3. إذا لم تجده، السكريبت سيجرب الصيغ الأخرى بدون Customer ID تلقائياً

### المشكلة 4: جميع الصيغ فشلت
**الحلول**:
1. تحقق من أن API Key صحيح ونشط
2. تأكد من أن Zone `carfaxturbo` موجود ونشط
3. تحقق من الرصيد المتاح في Zone
4. راجع ملف `carfax_proxy.log` لمعرفة تفاصيل الأخطاء
5. جرب تعطيل `FORCE_PROXY` للسماح بالعمل بدون بروكسي

## اختبار البروكسي يدوياً

يمكنك اختبار البروكسي يدوياً باستخدام curl:

```bash
# اختبار الصيغة القياسية
curl --proxy brd.superproxy.io:22225 \
     --proxy-user "brd-customer-{CUSTOMER_ID}-zone-carfaxturbo:{PASSWORD}" \
     "https://api.ipify.org?format=json"

# اختبار صيغة zone
curl --proxy brd.superproxy.io:22225 \
     --proxy-user "zone-carfaxturbo:{PASSWORD}" \
     "https://api.ipify.org?format=json"
```

إذا نجح الأمر، ستظهر IP address من خلال البروكسي.

## الملفات المتعلقة

- `carfax_login.py`: السكريبت الرئيسي
- `bright_data_proxy_config.json`: إعدادات البروكسي المحفوظة (يتم إنشاؤه تلقائياً)
- `carfax_proxy.log`: ملف السجلات
- `carfax_cookies.json`: الكوكيز المحفوظة
- `carfax_session.json`: حالة الجلسة الكاملة

## ملاحظات مهمة

1. **الأمان**: لا تشارك بيانات البروكسي (Customer ID, Password, API Key) مع أحد
2. **الرصيد**: تأكد من وجود رصيد كافي في Zone
3. **الحدود**: تحقق من حدود الاستخدام في Dashboard
4. **التحديثات**: قد تتغير الصيغ مع تحديثات Bright Data - السكريبت مصمم ليتعامل مع ذلك تلقائياً

## الدعم

إذا استمرت المشاكل:
1. راجع وثائق Bright Data: https://docs.brightdata.com
2. تحقق من صفحة Zone في Dashboard
3. راجع ملف `carfax_proxy.log` للتفاصيل
4. تواصل مع دعم Bright Data


