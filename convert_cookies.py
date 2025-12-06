from carfax_login import convert_netscape_to_playwright

# تحويل ملف Netscape cookie إلى تنسيق Playwright
convert_netscape_to_playwright("carfax_cookies_netscape.txt", "carfax_cookies.json")
print("تم تحويل الكوكيز بنجاح!")


