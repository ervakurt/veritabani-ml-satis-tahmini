import streamlit as st
import pandas as pd
import requests
from src.api_client import api_get
from src.arayuz_tahminleri import MODELLER, tahminleri_getir


def magaza_analizi():

    st.title("Mağaza Analizi")
    st.caption("Üç modelin mağaza bazlı satış tahminleri")

    try:
        with st.spinner("Veriler Flask API'den alınıyor..."):

            model_verileri = {
                model: tahminleri_getir(kod)
                for model, kod in MODELLER.items()
            }

            if any(df.empty for df in model_verileri.values()):
                st.warning("Tahmin kaydı bulunamadı.")
                return

            ortak_magazalar = set.intersection(
                *[
                    set(df["magaza_id"])
                    for df in model_verileri.values()
                ]
            )

            magazalar = sorted(ortak_magazalar)

        if not magazalar:
            st.warning("Ortak mağaza kaydı bulunamadı.")
            return

        magaza = st.selectbox("Mağaza seçiniz", magazalar)

        analiz = api_get(f"/api/magaza/{magaza}")

        model_adlari = {
            kod: ad for ad, kod in MODELLER.items()
        }

        ozet = pd.DataFrame([
            {
                "Model": model_adlari[satir["model"]],
                "Tahmini Satış": satir["toplam_tahmin"]
            }
            for satir in analiz["modeller"]
        ])

        veriler = []

        for model, df in model_verileri.items():

            secilen = df[df["magaza_id"] == magaza]

            for satir in secilen.itertuples(index=False):
                veriler.append([
                    satir.tahmin_tarihi,
                    model,
                    satir.tahmini_satis
                ])

        st.sidebar.success("Flask API bağlantısı başarılı")

    except requests.RequestException:
        st.error("Flask API bağlantısı kurulamadı.")
        return

    df = pd.DataFrame(
        veriler,
        columns=["Tarih", "Model", "Tahmini Satış"]
    )

    df["Tarih"] = pd.to_datetime(df["Tarih"])

    st.subheader("Toplam Satış Tahminleri")

    st.dataframe(ozet.round(2), hide_index=True)

    st.subheader("Günlük Tahmin Karşılaştırması")

    st.line_chart(
        df,
        x="Tarih",
        y="Tahmini Satış",
        color="Model"
    )

    st.caption("Veri kaynağı: Flask REST API — PostgreSQL")