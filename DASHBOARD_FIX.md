# إصلاح مشكلة Dashboard

## المشكلة
إذا كان Dashboard لا يعمل، جرب الخطوات التالية:

## الحلول

### 1. تشغيل Dashboard المبسط
```bash
streamlit run carfax_dashboard_simple.py
```

### 2. التحقق من المنفذ
إذا كان المنفذ 8501 مستخدماً، استخدم منفذ آخر:
```bash
streamlit run carfax_dashboard_simple.py --server.port 8502
```

### 3. التحقق من المتطلبات
```bash
pip install streamlit playwright requests
```

### 4. تشغيل في وضع Debug
```bash
streamlit run carfax_dashboard_simple.py --logger.level=debug
```

### 5. استخدام ملف Batch
```bash
run_dashboard.bat
```

## الملفات المتاحة

- `carfax_dashboard_simple.py` - نسخة مبسطة ومستقرة
- `carfax_dashboard.py` - النسخة الكاملة
- `run_dashboard.bat` - ملف تشغيل سريع

## ملاحظات

- Dashboard سيفتح في المتصفح تلقائياً على `http://localhost:8501`
- إذا لم يفتح تلقائياً، افتح المتصفح يدوياً واذهب إلى العنوان
- تأكد من وجود ملفات الكوكيز قبل الاستخدام


