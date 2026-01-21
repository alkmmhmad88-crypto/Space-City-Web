import streamlit as st
import pandas as pd
import os
from datetime import datetime
import re

# --- 1. الإعدادات وقاعدة البيانات ---
DB_FILE = "space_city_final.csv"

def load_data():
    if os.path.exists(DB_FILE):
        df = pd.read_csv(DB_FILE, dtype={'ID': str})
        # التأكد من وجود الأعمدة المطلوبة للسجلات
        needed_cols = ['إنذارات', 'باندات', 'رصد', 'تحذيرات', 'نقاط_مضافة', 'نقاط_مخصومة', 'تفاصيل_السجل']
        for col in needed_cols:
            if col not in df.columns: df[col] = 0
        return df.fillna("")
    return pd.DataFrame()

def save_data(df):
    df.to_csv(DB_FILE, index=False)

# إعداد الصفحة
st.set_page_config(page_title="سجل الرقابة المتطور", layout="wide")

if 'db_logs' not in st.session_state:
    st.session_state.db_logs = load_data()

df = st.session_state.db_logs

# واجهة العنوان
st.markdown("<h1 style='text-align: center; color: #4CAF50;'>📜 سجل الرقابة والإدارة الشامل</h1>", unsafe_allow_html=True)

# --- 2. نظام البحث ---
search_q = st.text_input("🔍 ابحث عن اسم الشخص أو الـ ID:", placeholder="اكتب هنا للبحث...")

filtered_df = df.copy()
if search_q:
    filtered_df = df[df['الأسم'].str.contains(search_q, na=False) | df['ID'].astype(str).str.contains(search_q, na=False)]

# --- 3. قائمة الأسماء (ميزة الانتقال السريع) ---
st.markdown("### 👥 قائمة الأعضاء")
for idx, row in filtered_df.iterrows():
    if st.button(f"👤 {row['الأسم']} | ID: {row['ID']}", key=f"btn_{idx}", use_container_width=True):
        st.session_state.selected_idx = idx
        st.session_state.scroll_to_member = True

# --- 4. لوحة التحكم (المربع) ---
if 'selected_idx' in st.session_state:
    idx = st.session_state.selected_idx
    member = df.loc[idx]
    
    # نقطة مرجعية للانتقال التلقائي
    st.markdown("<div id='control_panel'></div>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown(f"### 🛠️ لوحة التحكم: <span style='color: #4CAF50;'>{member['الأسم']}</span>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📊 عرض سجل الشخص", "📝 إضافة إجراء جديد"])
    
    with tab1:
        # عرض البيانات الحالية بشكل منظم
        st.markdown(f"""
        <div style="border: 2px solid #4CAF50; padding: 20px; border-radius: 15px; background-color: #121212; color: white;">
            <p><b>📛 الأسم:</b> {member['الأسم']} | <b>🆔 ID:</b> {member['ID']}</p>
            <hr style='border-color: #333;'>
            <div style='display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; text-align: center;'>
                <p>⭐ النقاط: <b>{member['النقاط']}</b></p>
                <p>🚫 الباندات: <b>{member['باندات']}</b></p>
                <p>🔍 الرصد: <b>{member['رصد']}</b></p>
                <p>⚠️ الإنذارات: <b>{member['إنذارات']}</b></p>
                <p>📢 التحذيرات: <b>{member['تحذيرات']}</b></p>
            </div>
            <hr style='border-color: #333;'>
            <div style='display: flex; justify-content: space-around;'>
                <p style='color: #90EE90;'>➕ زيادة ثابتة: {member['نقاط_مضافة']}</p>
                <p style='color: #FFB6C1;'>➖ خصم ثابت: {member['نقاط_مخصومة']}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # --- عرض تفاصيل الأسباب والأدلة (مع الروابط الفعالة) ---
        st.markdown("#### 🔎 عرض تفاصيل الأسباب والأدلة")
        view_filter = st.selectbox("تصفية السجل حسب النوع:", ["الكل", "باند", "رصد", "إنذار", "تحذير", "نقاط"])
        
        logs_text = str(member['تفاصيل_السجل'])
        if logs_text and logs_text != "0" and logs_text.strip() != "":
            for line in logs_text.split('\n'):
                if line.strip():
                    if view_filter == "الكل" or view_filter.lower() in line.lower() or (view_filter == "نقاط" and ("نقطة" in line)):
                        # تحويل الروابط لنص قابل للضغط
                        processed_line = line
                        urls = re.findall(r'(https?://[^\s]+)', line)
                        for url in urls:
                            processed_line = processed_line.replace(url, f'<a href="{url}" target="_blank" style="color: #1E90FF; font-weight: bold; text-decoration: underline;">[إضغط لمشاهدة الدليل]</a>')
                        
                        st.markdown(f"""
                        <div style='background-color: #262730; padding: 12px; margin-bottom: 5px; border-right: 5px solid #4CAF50; border-radius: 5px; color: white;'>
                            {processed_line}
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.info("لا توجد تفاصيل مسجلة لهذا الشخص.")

    with tab2:
        # فورم الإضافة مع ميزة التصفير التلقائي
        action = st.selectbox("نوع الإجراء:", ["زيادة نقاط", "خصم نقاط", "باند", "رصد", "إنذار", "تحذير"], key="action_selector")
        
        with st.form("admin_action_form", clear_on_submit=True):
            val_input = 0
            dur_input = ""
            
            # عرض الحقول بناءً على نوع الإجراء
            if action in ["زيادة نقاط", "خصم نقاط"]:
                val_input = st.number_input("عدد النقاط:", min_value=1, step=1)
            
            if action == "باند":
                dur_input = st.text_input("مدة الباند (مثلاً: يوم، أسبوع، مؤبد):")
            
            reason_input = st.text_area("السبب:")
            proof_input = st.text_input("رابط الدليل (صورة):")
            
            if st.form_submit_button("✅ تنفيذ وحفظ"):
                now = datetime.now().strftime("%Y-%m-%d %H:%M")
                log_entry = f"📅 {now} | **{action}**"
                
                # تنفيذ الحسابات
                if action == "زيادة نقاط":
                    df.at[idx, 'النقاط'] = int(float(df.at[idx, 'النقاط'])) + val_input
                    df.at[idx, 'نقاط_مضافة'] = int(float(df.at[idx, 'نقاط_مضافة'])) + val_input
                    log_entry += f" (+{val_input} نقطة)"
                elif action == "خصم نقاط":
                    df.at[idx, 'النقاط'] = int(float(df.at[idx, 'النقاط'])) - val_input
                    df.at[idx, 'نقاط_مخصومة'] = int(float(df.at[idx, 'نقاط_مخصومة'])) + val_input
                    log_entry += f" (-{val_input} نقطة)"
                elif action == "باند":
                    df.at[idx, 'باندات'] = int(float(df.at[idx, 'باندات'])) + 1
                    log_entry += f" [المدة: {dur_input}]"
                elif action == "رصد":
                    df.at[idx, 'رصد'] = int(float(df.at[idx, 'رصد'])) + 1
                elif action == "إنذار":
                    df.at[idx, 'إنذارات'] = int(float(df.at[idx, 'إنذارات'])) + 1
                elif action == "تحذير":
                    df.at[idx, 'تحذيرات'] = int(float(df.at[idx, 'تحذيرات'])) + 1
                
                log_entry += f" | السبب: {reason_input} | الدليل: {proof_input}"
                
                # حفظ في السجل النصي
                current_logs = str(df.at[idx, 'تفاصيل_السجل']) if str(df.at[idx, 'تفاصيل_السجل']) != "0" else ""
                df.at[idx, 'تفاصيل_السجل'] = current_logs + "\n" + log_entry
                
                save_data(df)
                st.success(f"تم تسجيل {action} بنجاح!")
                st.rerun()

# كود الانتقال السريع للأسفل عند اختيار اسم
if st.session_state.get('scroll_to_member'):
    st.markdown("<script>window.location.hash = 'control_panel';</script>", unsafe_allow_html=True)
    st.session_state.scroll_to_member = False