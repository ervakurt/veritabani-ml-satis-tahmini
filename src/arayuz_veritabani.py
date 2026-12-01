import streamlit as st
import pandas as pd
import requests
from src.api_client import api_get


def veritabani_analizi():

    st.title("Veritabanı Analizi")
    st.caption("PostgreSQL tablo yapısı ve sorgu performansı")

    try:
        with st.spinner("Veriler Flask API'den alınıyor..."):
            veri = api_get("/api/veritabani")

        tablo_sayisi = veri["toplam_tablo_sayisi"]

        df = pd.DataFrame(veri["tablolar"])

        df = df.rename(columns={
            "tablo": "Tablo",
            "kayit_sayisi": "Kayıt Sayısı"
        })

        df = df[["Tablo", "Kayıt Sayısı"]]

        indeks = veri["indeks_performansi"]

        st.sidebar.success("Flask API bağlantısı başarılı")

    except requests.RequestException:
        st.error("Flask API bağlantısı kurulamadı.")
        return

    st.metric("Toplam tablo sayısı", tablo_sayisi)

    st.subheader("Temel Veritabanı Tabloları")

    st.dataframe(df, hide_index=True)

    st.caption(
        "Kayıt sayıları Flask API üzerinden "
        "PostgreSQL'den alınmıştır."
    )

    st.divider()

    st.subheader("İndeks Performansı")

    performans = pd.DataFrame({
        "Sorgu": [
            "İndeksli",
            "İndeks kullanımı kapalı"
        ],
        "Süre (ms)": [
            indeks["indeksli_ms"],
            indeks["indekssiz_ms"]
        ],
        "Bellek Bloğu Erişimi": [64, 3310]
    })

    st.dataframe(performans, hide_index=True)

    st.bar_chart(
        performans,
        x="Sorgu",
        y="Süre (ms)",
        color="#60A5FA"
    )

    st.write(
        "Birleşik B-tree indeksi sayesinde test edilen "
        "sorgunun çalışma süresi yaklaşık %99,92 azalmıştır."
    )

    st.caption(
        "Performans değerleri daha önce yapılan üç ölçümün "
        "sonuçlarına dayanmaktadır."
    )

    st.caption("Veri kaynağı: Flask REST API — PostgreSQL")