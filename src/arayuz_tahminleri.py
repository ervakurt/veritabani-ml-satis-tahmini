import streamlit as st
import pandas as pd
import requests
from src.api_client import api_get


MODELLER = {
    "İlk Random Forest": "rf",
    "İyileştirilmiş Random Forest": "rf_iyilestirilmis",
    "HistGradientBoosting": "hist_gradient"
}


def sayi_formatla(sayi, basamak=0):
    return (
        f"{sayi:,.{basamak}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


@st.cache_data(ttl=60, show_spinner=False)
def tahminleri_getir(model):
    veri = api_get(
        "/api/tahminler",
        params={"model": model}
    )
    return pd.DataFrame(veri["tahminler"])


def satis_tahminleri():

    st.title("Satış Tahminleri")
    st.caption("Model ve mağaza bazlı satış tahmin analizi")

    model = st.selectbox(
        "Makine öğrenmesi modeli",
        list(MODELLER.keys()),
        index=1
    )

    try:
        with st.spinner("Tahminler Flask API'den alınıyor..."):
            df = tahminleri_getir(MODELLER[model])

        st.sidebar.success("Flask API bağlantısı başarılı")

    except requests.RequestException:
        st.error("Flask API bağlantısı kurulamadı.")
        return

    if df.empty:
        st.warning("Tahmin kaydı bulunamadı.")
        return

    df["tahmin_tarihi"] = pd.to_datetime(
        df["tahmin_tarihi"]
    )

    magazalar = sorted(df["magaza_id"].unique().tolist())

    ilk_tarih = df["tahmin_tarihi"].min().date()
    son_tarih = df["tahmin_tarihi"].max().date()

    magaza = st.selectbox(
        "Mağaza seçiniz",
        ["Tüm mağazalar"] + magazalar
    )

    sol, sag = st.columns(2)

    baslangic = sol.date_input(
        "Başlangıç tarihi",
        value=ilk_tarih,
        min_value=ilk_tarih,
        max_value=son_tarih
    )

    bitis = sag.date_input(
        "Bitiş tarihi",
        value=son_tarih,
        min_value=ilk_tarih,
        max_value=son_tarih
    )

    if baslangic > bitis:
        st.warning("Tarih aralığı geçersiz.")
        return

    df = df[
        (df["tahmin_tarihi"] >= pd.Timestamp(baslangic))
        & (df["tahmin_tarihi"] <= pd.Timestamp(bitis))
    ].copy()

    if magaza != "Tüm mağazalar":
        df = df[df["magaza_id"] == magaza]

    if df.empty:
        st.warning("Seçilen filtrelere uygun kayıt bulunamadı.")
        return

    df = df[
        [
            "magaza_id",
            "tahmin_tarihi",
            "tahmin_gunu",
            "tahmini_satis"
        ]
    ].sort_values(
        ["tahmin_tarihi", "magaza_id"]
    ).reset_index(drop=True)

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Toplam tahmini satış",
        sayi_formatla(df["tahmini_satis"].sum(), 2),
        border=True
    )

    col2.metric(
        "Mağaza sayısı",
        sayi_formatla(df["magaza_id"].nunique()),
        border=True
    )

    col3.metric(
        "Tahmin kaydı",
        sayi_formatla(len(df)),
        border=True
    )

    st.subheader("Günlük Satış Tahminleri")

    gunluk = (
        df.groupby("tahmin_tarihi", as_index=False)
        ["tahmini_satis"].sum()
    )

    st.line_chart(
        gunluk,
        x="tahmin_tarihi",
        y="tahmini_satis",
        color="#60A5FA"
    )

    st.subheader("Tahmin Sonuçları")

    st.dataframe(
        df,
        hide_index=True
    )

    st.download_button(
        label="Tahminleri CSV olarak indir",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="satis_tahminleri.csv",
        mime="text/csv"
    )

    st.caption("Veri kaynağı: Flask REST API — PostgreSQL")