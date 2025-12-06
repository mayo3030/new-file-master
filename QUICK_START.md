# 🚀 دليل البدء السريع - استخراج بيانات Carfax

## ✅ الحلول المتاحة الآن

### **1. السكريبت المحسّن (موصى به) ⭐**

```bash
python vin_scraper_advanced.py
```

**مميزاته:**
- ✅ يجرب 5 طرق مختلفة تلقائياً
- ✅ يراقب Network requests
- ✅ يحفظ HTML و JSON
- ✅ يسجل logs مفصلة

### **2. Dashboard (واجهة سهلة)**

```bash
streamlit run carfax_dashboard_simple.py
```

أو:

```bash
run_dashboard.bat
```

### **3. فتح المتصفح للفحص اليدوي**

```bash
python debug_scraper.py
```

## 📋 خطوات الاستخدام

### الطريقة 1: السكريبت المحسّن

1. شغّل السكريبت:
   ```bash
   python vin_scraper_advanced.py
   ```

2. أدخل VIN number عندما يُطلب منك

3. انتظر حتى يجرب السكريبت جميع الطرق

4. افحص الملفات المحفوظة:
   - `carfax_vin_{VIN}_{timestamp}.json` - النتائج
   - `carfax_vin_{VIN}_{timestamp}.html` - HTML الصفحة
   - `vin_scraper.log` - Logs مفصلة

### الطريقة 2: Dashboard

1. شغّل Dashboard:
   ```bash
   streamlit run carfax_dashboard_simple.py
   ```

2. افتح المتصفح على `http://localhost:8501`

3. اضغط "استخراج المعلومات" للاتصال

4. أدخل VIN number

5. اضغط "استخراج المعلومات" مرة أخرى

6. حمّل النتائج

## 🔍 إذا لم يعمل

### 1. تحقق من VIN
- تأكد أن VIN صحيح (17 حرف)
- جرب VIN آخر

### 2. تحقق من الكوكيز
- تأكد من وجود `carfax_session.json` أو `carfax_cookies.json`
- إذا لم تعمل، سجّل الدخول يدوياً واحفظ الكوكيز

### 3. افتح المتصفح يدوياً
```bash
python debug_scraper.py
```
- أدخل VIN يدوياً
- راقب Network tab (F12)
- ابحث عن API calls

### 4. راجع الملفات المحفوظة
- افحص `*.html` المحفوظة
- افحص `*.json` المحفوظة
- اقرأ `vin_scraper.log`

## 📚 ملفات التوثيق

- `SCRAPING_SOLUTIONS.md` - جميع الحلول المتاحة بالتفصيل
- `README_DASHBOARD.md` - دليل Dashboard
- `DASHBOARD_FIX.md` - حلول المشاكل الشائعة

## 💡 نصائح

1. **ابدأ بالسكريبت المحسّن** - يجرب كل شيء تلقائياً
2. **احفظ HTML** - للفحص اللاحق
3. **راجع Logs** - لفهم ما يحدث
4. **جرب VIN صحيح** - تأكد أن VIN موجود في Carfax

## ❓ مشاكل شائعة

### "Page Not Found"
- VIN قد يكون غير صحيح أو غير موجود
- جرب VIN آخر
- افتح المتصفح يدوياً للتحقق

### "Session expired"
- سجّل الدخول يدوياً مرة أخرى
- احفظ الكوكيز الجديدة

### "Proxy error"
- البروكسي اختياري
- السكريبت سيعمل بدون بروكسي

## 🎯 الخطوات التالية

1. شغّل `vin_scraper_advanced.py`
2. أدخل VIN
3. انتظر النتائج
4. افحص الملفات المحفوظة
5. إذا لم يعمل، افتح `debug_scraper.py` للفحص اليدوي


