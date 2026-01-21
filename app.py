import streamlit as st
import pandas as pd
import os

# --- 1. الإعدادات ---
DB_FILE = "space_city_final.csv"
PW_EDIT = "121233"      # كلمة سر المحرر
PW_LOGS = "998877"      # كلمة سر السجل الجديدة

RANK_COLORS = {
    "𝗢𝘄𝗻𝗲𝗿": "#FF0000", "𝗖𝗼 𝗢𝘄𝗻𝗲𝗿": "#A020F0", "𝗙𝗼𝘂𝗻𝗱𝗲𝗿": "#800000", 
    "𝗖𝗼 𝗙𝗼𝘂𝗻𝗱𝗲𝗿": "#FF4500", "𝗛𝗶𝗴𝗵 𝗠𝗮𝗻𝗮𝗴𝗲𝗺𝗲𝗻𝘁": "#4B0082", "𝗛𝗲𝗮𝗱 𝗔𝗱𝗺𝗶𝗻": "#1E90FF", 
    "𝗦𝘂𝗽𝗲𝗿 𝗔𝗱𝗺𝗶𝗻": "#0000FF", "𝗔𝗱𝗺𝗶𝗻": "#00008B", "𝗦𝗲𝗻𝗶𝗼𝗿 𝗠𝗼𝗱": "#20B2AA", 
    "𝗠𝗼𝗱": "#3CB371", "𝗧𝒓𝒊𝒂𝒍 𝗠𝗼𝗱": "#2E8B57", "𝗦𝘂𝗽𝗽𝗼𝗿𝘁": "#008000", "𝗔𝗰𝘁𝗶𝘃𝗲": "#808080"
}

def load_data():
    if os.path.exists(DB_FILE):
        try:
            df = pd.read_csv(DB_FILE, dtype={'ID': str})
            df = df.fillna("")
            return df
        except: pass
    return pd.DataFrame()

def save_all(df):
    df.to_csv(DB_FILE, index=False)

st.set_page_config(page_title="Space City Management", layout="wide")
if 'db' not in st.session_state: st.session_state.db = load_data()
if 'page' not in st.session_state: st.session_state.page = "main"

# --- 2. الشريط الجانبي ---
with st.sidebar:
    st.title("🛡️ لوحة التحكم")
    pw = st.text_input("أدخل كلمة السر للإجراء:", type="password")
    
    if st.button("🏠 الجدول الرئيسي"):
        st.session_state.page = "main"
        st.rerun()
        
    if st.button("🛠️ فتح المحرر"):
        if pw == PW_EDIT:
            st.session_state.page = "edit"
            st.rerun()
        else: st.error("كلمة سر المحرر خاطئة")

    st.markdown("---")
    st.markdown("### 📜 قسم الرقابة")
    if st.button("🔓 التحقق من كلمة سر السجل"):
        if pw == PW_LOGS:
            st.session_state.show_log_link = True
        else:
            st.session_state.show_log_link = False
            st.error("كلمة سر السجل خاطئة")

    # يظهر زر الرابط فقط إذا كانت كلمة السر صحيحة
    if st.session_state.get('show_log_link'):
        st.success("كلمة السر صحيحة! اضغط بالأسفل:")
        st.markdown("""
            <a href="http://localhost:8502" target="_blank">
                <button style="width:100%; padding:10px; background-color:#2E8B57; color:white; border:none; border-radius:5px; cursor:pointer; font-weight:bold;">
                    🚀 دخول سجل الرقابة
                </button>
            </a>
        """, unsafe_allow_html=True)

# --- 3. صفحة الجدول الرئيسي ---
if st.session_state.page == "main":
    st.title("📊 جدول أعضاء Space City")
    for rank, color in RANK_COLORS.items():
        df_rank = st.session_state.db[st.session_state.db['الرتبة'] == rank].copy()
        st.markdown(f"<h3 style='color:{color}; border-right: 8px solid {color}; padding-right: 15px;'>⭐ {rank}</h3>", unsafe_allow_html=True)
        if not df_rank.empty:
            def check_status(row):
                try:
                    p = int(float(row['النقاط'])) if str(row['النقاط']).strip() != "" else 0
                    t = int(float(row['نقاط الترقية'])) if str(row['نقاط الترقية']).strip() != "" else 400
                    if str(row['الأسم']).strip() == "": return ""
                    return "✅" if p >= t else ""
                except: return ""
            df_rank['الحالة'] = df_rank.apply(check_status, axis=1)
            display_cols = ["الأسم", "النقاط", "نقاط الترقية", "ID", "الحالة"]
            st.table(df_rank[display_cols].astype(str))
        st.markdown("<hr style='border: 0.1px solid #333;'>", unsafe_allow_html=True)

# --- 4. صفحة المحرر ---
elif st.session_state.page == "edit":
    st.title("🛠️ محرر السطور")
    rank_sel = st.selectbox("اختر الرتبة:", list(RANK_COLORS.keys()))
    members = st.session_state.db[st.session_state.db['الرتبة'] == rank_sel]
    if not members.empty:
        member_options = [f"سطر {i} | الاسم: {n if n else '--- فارغ ---'}" for i, n in zip(members.index, members['الأسم'])]
        selected = st.selectbox("اختر السطر:", member_options)
        idx = int(selected.split(" ")[1])
        with st.form("edit_form"):
            u_name = st.text_input("الأسم", value=str(st.session_state.db.at[idx, 'الأسم']))
            u_id = st.text_input("ID", value=str(st.session_state.db.at[idx, 'ID']))
            c1, c2 = st.columns(2)
            u_pts = c1.number_input("النقاط", value=int(float(st.session_state.db.at[idx, 'النقاط'])) if str(st.session_state.db.at[idx, 'النقاط']).strip() != "" else 0)
            u_trg = c2.number_input("نقاط الترقية", value=int(float(st.session_state.db.at[idx, 'نقاط الترقية'])) if str(st.session_state.db.at[idx, 'نقاط الترقية']).strip() != "" else 400)
            apply_all = st.checkbox(f"تطبيق نقاط الترقية على جميع أسطر {rank_sel}")
            if st.form_submit_button("✅ حفظ البيانات"):
                st.session_state.db.at[idx, 'الأسم'] = u_name
                st.session_state.db.at[idx, 'ID'] = u_id
                st.session_state.db.at[idx, 'النقاط'] = u_pts
                st.session_state.db.at[idx, 'نقاط الترقية'] = u_trg
                if apply_all: st.session_state.db.loc[st.session_state.db['الرتبة'] == rank_sel, 'نقاط الترقية'] = u_trg
                save_all(st.session_state.db)
                st.success("تم الحفظ!")
                st.rerun()