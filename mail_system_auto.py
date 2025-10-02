import streamlit as st
import sqlite3
import pandas as pd
import os
from datetime import date
import webbrowser
import threading

# فتح المتصفح تلقائياً
def open_browser():
    webbrowser.open("http://localhost:8501")

threading.Timer(1, open_browser).start()

# إنشاء مجلد لحفظ الملفات
if not os.path.exists("uploads"):
    os.makedirs("uploads")

# إنشاء قاعدة البيانات
conn = sqlite3.connect("mails.db", check_same_thread=False)
c = conn.cursor()

# إنشاء الجدول إذا ما موجود
c.execute('''CREATE TABLE IF NOT EXISTS mails
                (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 book_no TEXT,
                 book_date TEXT,
                 sender TEXT,
                 subject TEXT,
                 file_path TEXT,
                 notes TEXT)''')
conn.commit()

# واجهة المستخدم
st.title("📨 نظام متابعة البريد الرسمي")

menu = ["إضافة كتاب", "عرض/بحث الكتب"]
choice = st.sidebar.selectbox("القائمة", menu)

if choice == "إضافة كتاب":
    st.subheader("إضافة كتاب جديد")
    book_no = st.text_input("رقم الكتاب")
    book_date = st.date_input("تاريخ الكتاب", value=date.today())
    sender = st.text_input("الجهة المرسلة/المستلمة")
    subject = st.text_area("موضوع الكتاب")
    notes = st.text_area("ملاحظات إضافية")

    uploaded_file = st.file_uploader("📂 رفع ملف (PDF / Word / صورة)", type=["pdf", "docx", "doc", "jpg", "png"])
    file_path = ""

    if uploaded_file is not None:
        # نحفظ الملف بمجلد uploads
        file_path = os.path.join("uploads", uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"✅ تم رفع الملف: {uploaded_file.name}")

    if st.button("حفظ الكتاب"):
        c.execute("INSERT INTO mails (book_no, book_date, sender, subject, file_path, notes) VALUES (?,?,?,?,?,?)",
                  (book_no, str(book_date), sender, subject, file_path, notes))
        conn.commit()
        st.success("✅ تم حفظ الكتاب بنجاح!")

elif choice == "عرض/بحث الكتب":
    st.subheader("بحث في الكتب")
    keyword = st.text_input("ادخل كلمة مفتاحية للبحث (مثلاً رقم الكتاب أو الموضوع)")
    if st.button("بحث"):
        query = f"""
        SELECT * FROM mails 
        WHERE book_no LIKE '%{keyword}%' 
        OR subject LIKE '%{keyword}%' 
        OR sender LIKE '%{keyword}%'
        """
        df = pd.read_sql_query(query, conn)

        if not df.empty:
            # عرض النتائج
            for index, row in df.iterrows():
                st.write(f"📌 **رقم الكتاب:** {row['book_no']}")
                st.write(f"📅 **تاريخ الكتاب:** {row['book_date']}")
                st.write(f"🏛️ **الجهة:** {row['sender']}")
                st.write(f"📝 **الموضوع:** {row['subject']}")
                st.write(f"💬 **ملاحظات:** {row['notes']}")

                if row['file_path'] and os.path.exists(row['file_path']):
                    with open(row['file_path'], "rb") as f:
                        st.download_button(
                            label="⬇️ تحميل الملف",
                            data=f,
                            file_name=os.path.basename(row['file_path'])
                        )
                st.markdown("---")
        else:
            st.warning("❌ لا توجد نتائج مطابقة")
