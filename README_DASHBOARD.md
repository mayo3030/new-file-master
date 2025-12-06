# Carfax VIN Scraper Dashboard

## الوصف
لوحة تحكم (Dashboard) لاستخراج معلومات VIN من موقع Carfax باستخدام واجهة مستخدم بسيطة.

## المتطلبات
```bash
pip install -r requirements.txt
```

## كيفية التشغيل

### الطريقة 1: استخدام ملف Batch (Windows)
```bash
run_dashboard.bat
```

### الطريقة 2: استخدام Streamlit مباشرة
```bash
streamlit run carfax_dashboard.py
```

## الميزات
- ✅ واجهة مستخدم بسيطة وسهلة
- ✅ إدخال VIN number بسهولة
- ✅ استخراج معلومات السيارة تلقائياً
- ✅ حفظ النتائج كملف JSON
- ✅ لقطة شاشة للصفحة
- ✅ إدارة الجلسة

## الاستخدام
1. شغّل Dashboard
2. أدخل VIN number
3. اضغط "استخراج المعلومات"
4. انتظر حتى يتم استخراج المعلومات
5. حمّل النتائج

## ملاحظات
- تأكد من وجود ملفات الكوكيز (`carfax_cookies.json` أو `carfax_session.json`)
- قد تحتاج إلى تسجيل الدخول يدوياً في بعض الأحيان
- النتائج تعتمد على المعلومات المتاحة في Carfax


