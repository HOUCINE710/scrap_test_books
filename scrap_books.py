# استيراد المكتبات
import requests              # لجلب صفحات الويب
from bs4 import BeautifulSoup # لتحليل (parse) الـ HTML
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

# الرابط الأساسي للموقع
base_url = "http://books.toscrape.com/catalogue/"

# نبدأ من الصفحة الأولى
url = "http://books.toscrape.com/catalogue/page-1.html"

# متغير لحفظ المجموع الكلي
grand_total = 0  

# حلقة تشتغل طول ما فيه صفحات
while url:
    try:
        # 1. جلب محتوى الصفحة
        res = requests.get(url, timeout=10)   # timeout لتجنب التعليق الطويل
        res.raise_for_status()  # إذا رجع خطأ HTTP (مثلا 404) يرفع Exception
        soup = BeautifulSoup(res.text, "html.parser")
    except Exception as e:
        print(f"❌ Error loading page {url}: {e}")
        break   # نوقف إذا الصفحة ما تحملتش
    
    try:
        # 2. جلب روابط الكتب من الصفحة
        books = soup.select("h3 a")
    except Exception as e:
        print(f"❌ Error extracting books from {url}: {e}")
        break
    
    # 3. المرور على كل كتاب
    for book in books:
        try:
            # رابط الكتاب (نسبي) نكمله بالرابط الأساسي
            link = book['href']
            book_url = base_url + link
        except Exception as e:
            print(f"❌ Error building book URL: {e}")
            continue
        
        try:
            # 4. ندخل على صفحة الكتاب
            res_book = requests.get(book_url, timeout=10)
            res_book.raise_for_status()
            soup_book = BeautifulSoup(res_book.text, "html.parser")
        except Exception as e:
            print(f"❌ Error loading book page {book_url}: {e}")
            continue
        
        try:
            # 5. استخراج السعر
            price_text = soup_book.select_one("p.price_color").text.strip()
            price = float(re.findall(r"[\d\.]+", price_text)[0])
        except Exception as e:
            print(f"❌ Error extracting price for {book_url}: {e}")
            continue
        
        try:
            # 6. استخراج عدد النسخ المتاحة
            stock_text = soup_book.select_one("p.instock.availability").text.strip()
            stock_number = int(''.join(filter(str.isdigit, stock_text)))
        except Exception as e:
            print(f"❌ Error extracting stock for {book_url}: {e}")
            stock_number = 0  # نخلي الكمية صفر إذا فشل
        
        try:
            # 7. حساب المجموع للكتاب الواحد
            total = price * stock_number
            grand_total += total
        except Exception as e:
            print(f"❌ Error calculating total for {book_url}: {e}")
            continue
        
        # 8. طباعة النتيجة
        print(f"📚 {book.text} - Price: {price}£ - Quantity: {stock_number} - Total: {total}")
    
    try:
        # 9. البحث عن رابط الصفحة التالية
        next_button = soup.select_one("li.next a")
        if next_button:
            next_page = next_button["href"]
            url = "http://books.toscrape.com/catalogue/" + next_page
        else:
            url = None
    except Exception as e:
        print(f"❌ Error finding next page: {e}")
        break

# 10. بعد ما تنتهي كل الصفحات
print("✅ Grand total for all books:", grand_total)
