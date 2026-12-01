from flask import Flask, jsonify, request
import psycopg2
import os
import tomllib
from pathlib import Path
from contextlib import closing
from psycopg2 import sql
from datetime import date

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent


def veritabani_baglantisi():
    sifre = os.getenv("PGPASSWORD")

    if not sifre:
        dosya = BASE_DIR / ".streamlit" / "secrets.toml"

        with dosya.open("rb") as f:
            ayarlar = tomllib.load(f)

        sifre = ayarlar["postgresql"]["password"]

    conn = psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        database=os.getenv("PGDATABASE", "retail_ml_db"),
        user=os.getenv("PGUSER", "postgres"),
        password=sifre,
        connect_timeout=5
    )

    conn.set_session(readonly=True)
    return conn


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "proje": "Magaza Satis Tahmin Sistemi",
        "backend": "Flask",
        "durum": "API calisiyor"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/ozet", methods=["GET"])
def genel_ozet():
    try:
        with closing(veritabani_baglantisi()) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM sales")
                satis = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM stores")
                magaza = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM products")
                urun = cur.fetchone()[0]

        return jsonify({
            "satis_kaydi": satis,
            "magaza_sayisi": magaza,
            "urun_sayisi": urun,
            "model_sayisi": 3
        })

    except Exception:
        app.logger.exception("Veritabani sorgusu basarisiz")
        return jsonify({
            "hata": "Veritabani sorgusu basarisiz"
        }), 503

@app.route("/api/tahminler", methods=["GET"])
def tahminler():
    modeller = {
        "rf": "satis_tahminleri",
        "rf_iyilestirilmis": "satis_tahminleri_rf_iyilestirilmis",
        "hist_gradient": "satis_tahminleri_hist_gradient"
    }

    model = request.args.get("model", "rf_iyilestirilmis")
    magaza = request.args.get("magaza")

    if model not in modeller:
        return jsonify({"hata": "Gecersiz model"}), 400

    try:
        baslangic = date.fromisoformat(
            request.args.get("baslangic", "2019-11-01")
        )
        bitis = date.fromisoformat(
            request.args.get("bitis", "2019-12-29")
        )
    except ValueError:
        return jsonify({"hata": "Gecersiz tarih"}), 400

    if baslangic > bitis:
        return jsonify({"hata": "Gecersiz tarih araligi"}), 400

    sorgu = sql.SQL("""
        SELECT magaza_id, tahmin_tarihi,
               tahmin_gunu, tahmini_satis
        FROM {}
        WHERE tahmin_tarihi BETWEEN %s AND %s
    """).format(sql.Identifier(modeller[model]))

    parametreler = [baslangic, bitis]

    if magaza:
        sorgu += sql.SQL(" AND magaza_id = %s")
        parametreler.append(magaza)

    sorgu += sql.SQL(" ORDER BY magaza_id, tahmin_tarihi")

    try:
        with closing(veritabani_baglantisi()) as conn:
            with conn.cursor() as cur:
                cur.execute(sorgu, parametreler)
                satirlar = cur.fetchall()

        sonuc = [
            {
                "magaza_id": satir[0],
                "tahmin_tarihi": satir[1].isoformat(),
                "tahmin_gunu": satir[2],
                "tahmini_satis": float(satir[3])
            }
            for satir in satirlar
        ]

        return jsonify({
            "model": model,
            "kayit_sayisi": len(sonuc),
            "tahminler": sonuc
        })

    except Exception:
        app.logger.exception("Tahmin sorgusu basarisiz")
        return jsonify({"hata": "Tahminler alinamadi"}), 503
@app.route("/api/magaza/<magaza_id>", methods=["GET"])
def magaza_analizi(magaza_id):
    modeller = {
        "rf": "satis_tahminleri",
        "rf_iyilestirilmis": "satis_tahminleri_rf_iyilestirilmis",
        "hist_gradient": "satis_tahminleri_hist_gradient"
    }

    sonuclar = []

    try:
        with closing(veritabani_baglantisi()) as conn:
            with conn.cursor() as cur:
                for model, tablo in modeller.items():
                    sorgu = sql.SQL("""
                        SELECT COUNT(*), SUM(tahmini_satis),
                               AVG(tahmini_satis)
                        FROM {}
                        WHERE magaza_id = %s
                    """).format(sql.Identifier(tablo))

                    cur.execute(sorgu, (magaza_id,))
                    kayit, toplam, ortalama = cur.fetchone()

                    sonuclar.append({
                        "model": model,
                        "kayit_sayisi": kayit,
                        "toplam_tahmin": round(float(toplam or 0), 2),
                        "gunluk_ortalama": round(float(ortalama or 0), 2)
                    })

        if not any(s["kayit_sayisi"] for s in sonuclar):
            return jsonify({"hata": "Magaza bulunamadi"}), 404

        return jsonify({
            "magaza_id": magaza_id,
            "modeller": sonuclar
        })

    except Exception:
        app.logger.exception("Magaza analizi basarisiz")
        return jsonify({"hata": "Magaza analizi alinamadi"}), 503
@app.route("/api/modeller", methods=["GET"])
def model_karsilastirma():
    return jsonify({
        "modeller": [
            {
                "model": "rf",
                "model_adi": "Random Forest",
                "mae": 15.12,
                "rmse": 32.54,
                "r2": 0.695
            },
            {
                "model": "rf_iyilestirilmis",
                "model_adi": "Iyilestirilmis Random Forest",
                "mae": 14.77,
                "rmse": 31.18,
                "r2": 0.720
            },
            {
                "model": "hist_gradient",
                "model_adi": "HistGradientBoosting",
                "mae": 14.81,
                "rmse": 30.75,
                "r2": 0.728
            }
        ]
    })
@app.route("/api/veritabani", methods=["GET"])
def veritabani_analizi():
    tablolar = [
        "sales",
        "products",
        "stores",
        "magaza_gunluk",
        "yeni_ml_egitim_temiz",
        "yeni_ml_test",
        "gelecek_tahmin_verisi",
        "satis_tahminleri",
        "satis_tahminleri_rf_iyilestirilmis",
        "satis_tahminleri_hist_gradient"
    ]

    sonuclar = []

    try:
        with closing(veritabani_baglantisi()) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*)
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                    AND table_type = 'BASE TABLE'
                """)

                tablo_sayisi = cur.fetchone()[0]

                for tablo in tablolar:
                    sorgu = sql.SQL(
                        "SELECT COUNT(*) FROM {}"
                    ).format(sql.Identifier(tablo))

                    cur.execute(sorgu)

                    sonuclar.append({
                        "tablo": tablo,
                        "kayit_sayisi": cur.fetchone()[0]
                    })

        return jsonify({
            "veritabani": "PostgreSQL",
            "toplam_tablo_sayisi": tablo_sayisi,
            "tablolar": sonuclar,
            "indeks_performansi": {
                "indekssiz_ms": 260.549,
                "indeksli_ms": 0.197
            }
        })

    except Exception:
        app.logger.exception("Veritabani analizi basarisiz")
        return jsonify({
            "hata": "Veritabani analizi alinamadi"
        }), 503
from flask import send_from_directory
from flask_swagger_ui import get_swaggerui_blueprint


@app.route("/api/openapi.json")
def openapi():
    return send_from_directory(
        BASE_DIR / "docs",
        "openapi.json"
    )


swagger_ui = get_swaggerui_blueprint(
    "/api/docs",
    "/api/openapi.json",
    config={
        "app_name": "Magaza Satis Tahmin Sistemi API",
        "validatorUrl": None
    }
)

app.register_blueprint(swagger_ui)
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)