# إعداد Bright Data Proxy

## المشكلة الحالية
البروكسي يفشل في المصادقة (407 Invalid Auth). هذا يعني أن صيغة اسم المستخدم أو كلمة المرور غير صحيحة.

## كيفية الحصول على بيانات البروكسي الصحيحة

### 1. من Bright Data Dashboard:
- سجل الدخول إلى حسابك في Bright Data
- اذهب إلى قسم "Proxies" أو "Zones"
- ابحث عن Zone: `carfaxturbo`
- ستجد معلومات البروكسي التالية:
  - **Host**: عادة `brd.superproxy.io` أو `zproxy.lum-superproxy.io`
  - **Port**: عادة `22225`
  - **Username**: الصيغة عادة `brd-customer-{CUSTOMER_ID}-zone-{ZONE_NAME}`
  - **Password**: قد يكون API key أو zone password مختلف

### 2. Customer ID:
- Customer ID عادة يظهر في dashboard الخاص بك
- قد يكون في صيغة مثل: `hl_xxxxx` أو رقم أو نص آخر
- إذا لم تجده، جرب استخدام API key مباشرة

### 3. تحديث الكود:
بعد الحصول على المعلومات الصحيحة، قم بتحديث الملف `carfax_login.py`:

```python
# في بداية الملف
BRIGHT_DATA_CUSTOMER_ID = "your_customer_id_here"  # إذا كان متوفراً
```

أو قم بتحديث دالة `get_bright_data_proxy_config()` مباشرة.

## بديل: استخدام Bright Data API مباشرة

إذا كان البروكسي لا يعمل، يمكن استخدام Bright Data API endpoint مباشرة (لكن هذا لن يعمل مع Playwright مباشرة).

## ملاحظة
حالياً، السكريبت يعمل بدون بروكسي وتم حفظ الجلسة بنجاح. يمكنك استخدام الجلسة المحفوظة لاحقاً.


