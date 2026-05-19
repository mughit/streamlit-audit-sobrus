# app.py
import streamlit as st
import polars as pl
import pandas as pd
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="Audit SOBRUS", page_icon="💊", layout="wide")

st.title("🧾 Audit d'Inventaire Pharmacie - SOBRUS")
st.markdown("**نظام تدقيق شهري** — ارفع 4 ملفات كل شهر")

def format_mad(value):
    return f"{value:,.2f} DH"

def clean_columns(df: pl.DataFrame) -> pl.DataFrame:
    col_map = {}
    for col in df.columns:
        clean = str(col).strip().lower()
        if any(x in clean for x in ["pid", "code", "réf"]):
            col_map[col] = "PID"
        elif any(x in clean for x in ["produit", "désignation", "nom"]):
            col_map[col] = "Produit"
        elif any(x in clean for x in ["ppv", "prix vente"]):
            col_map[col] = "PPV"
        elif any(x in clean for x in ["pph", "prix achat"]):
            col_map[col] = "PPH"
        elif any(x in clean for x in ["stock réel", "stock reel", "stock physique"]):
            col_map[col] = "Stock_Reel"
        elif any(x in clean for x in ["quantité", "qte", "qty"]):
            col_map[col] = "Quantité"
    return df.rename(col_map)

def load_file(uploaded_file, label):
    if uploaded_file is None:
        return None
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pl.read_csv(uploaded_file, separator=";", infer_schema_length=100000)
        else:
            df = pl.read_excel(uploaded_file)
        df = clean_columns(df)
        st.success(f"✅ {label} تم تحميله ({len(df)} سطر)")
        return df
    except Exception as e:
        st.error(f"خطأ في {label}: {e}")
        return None

# ===================== رفع الملفات =====================
st.subheader("📤 رفع الملفات الشهرية")

c1, c2 = st.columns(2)
with c1:
    stock_initial = st.file_uploader("📦 Stock Initial (بداية الشهر)", type=["csv", "xlsx"])
    stock_reel    = st.file_uploader("📦 Stock Réel (نهاية الشهر)", type=["csv", "xlsx"])

with c2:
    achats = st.file_uploader("🛒 Achats (المشتريات)", type=["csv", "xlsx"])
    ventes = st.file_uploader("🏥 Ventes (المبيعات)", type=["csv", "xlsx"])

# ===================== زر الحساب =====================
st.divider()
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    calculate_btn = st.button("🧮 حساب التدقيق", use_container_width=True, type="primary")

if calculate_btn:
    # تحميل الملفات
    df_initial = load_file(stock_initial, "Stock Initial")
    df_reel = load_file(stock_reel, "Stock Réel")
    df_achats = load_file(achats, "Achats")
    df_ventes = load_file(ventes, "Ventes")
    
    # التحقق من تحميل جميع الملفات
    if all([df_initial is not None, df_reel is not None, df_achats is not None, df_ventes is not None]):
        st.success("✅ تم تحميل جميع الملفات بنجاح!")
        
        # ===================== نتائج التدقيق =====================
        st.subheader("📊 نتائج التدقيق الشهري")
        
        # الملخص العام
        tab1, tab2, tab3, tab4 = st.tabs(["📈 الملخص", "🔍 التفاصيل", "⚠️ الفروقات", "💾 تنزيل النتائج"])
        
        with tab1:
            col_sum1, col_sum2, col_sum3, col_sum4 = st.columns(4)
            
            with col_sum1:
                st.metric("عدد المنتجات (البداية)", len(df_initial))
            
            with col_sum2:
                st.metric("عدد المشتريات", len(df_achats))
            
            with col_sum3:
                st.metric("عدد المبيعات", len(df_ventes))
            
            with col_sum4:
                st.metric("عدد المنتجات (النهاية)", len(df_reel))
        
        with tab2:
            st.write("📋 **Stock Initial:**")
            st.dataframe(df_initial, use_container_width=True)
            
            st.write("📋 **Stock Réel:**")
            st.dataframe(df_reel, use_container_width=True)
            
            st.write("🛒 **Achats:**")
            st.dataframe(df_achats, use_container_width=True)
            
            st.write("🏥 **Ventes:**")
            st.dataframe(df_ventes, use_container_width=True)
        
        with tab3:
            st.info("🔍 تحليل الفروقات بين الكميات المحسوبة والفعلية")
            st.write("قيد التطوير...")
        
        with tab4:
            st.write("💾 **تنزيل النتائج:**")
            
            # تحويل النتائج إلى Excel
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df_initial.to_pandas().to_excel(writer, sheet_name='Stock Initial', index=False)
                df_reel.to_pandas().to_excel(writer, sheet_name='Stock Réel', index=False)
                df_achats.to_pandas().to_excel(writer, sheet_name='Achats', index=False)
                df_ventes.to_pandas().to_excel(writer, sheet_name='Ventes', index=False)
            
            output.seek(0)
            st.download_button(
                label="📥 تنزيل التقرير (Excel)",
                data=output,
                file_name=f"audit_sobrus_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    else:
        st.error("❌ يرجى رفع جميع الملفات الأربعة (Stock Initial، Stock Réel، Achats، Ventes)")
