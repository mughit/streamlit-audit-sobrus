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