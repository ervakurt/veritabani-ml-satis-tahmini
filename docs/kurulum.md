# Kurulum ve Çalıştırma Rehberi

## 1. Sistem Gereksinimleri

- Python 3.13
- PostgreSQL 18
- Git
- pgAdmin 4 (isteğe bağlı)
- Docker Desktop ve Docker Compose (container ile çalıştırma için)
- Postman (API testleri için isteğe bağlı)

## 2. Projeyi İndirme

```bash
git clone https://github.com/ervakurt/veritabani-ml-satis-tahmini.git
cd veritabani-ml-satis-tahmini
```

## 3. Python Ortamını Hazırlama

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r requirements-docker.txt
```

## 4. PostgreSQL Kurulumu

PostgreSQL sunucusu başlatılır. Yeni kurulumda pgAdmin üzerinden boş bir veritabanı oluşturulur.

```sql
CREATE DATABASE retail_ml_db;
```

PowerShell üzerinden tablo yapıları oluşturulur:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d retail_ml_db -v ON_ERROR_STOP=1 -f sql/schema.sql
```

PostgreSQL farklı bir konuma kurulmuşsa psql.exe yolu değiştirilmelidir.

| Parametre | Değer |
|---|---|
| Host | localhost |
| Port | 5432 |
| Database | retail_ml_db |
| User | postgres |

Veritabanı şifresi gerekli olduğunda terminal üzerinden girilir.

## 5. Veri Dosyalarının Hazırlanması

Proje ana dizininde data klasörü oluşturulur.

Gerekli veri dosyaları:

- sales.csv
- product_hierarchy.csv
- store_cities.csv

Ham veriler PostgreSQL'e aktarılır:

```bash
python src/load_products.py
python src/load_stores.py
python src/load_sales.py
```

## 6. SQL ile Veri Hazırlama

Ham verilerin aktarılması tamamlandıktan sonra SQL dosyaları sırasıyla çalıştırılır.

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d retail_ml_db -v ON_ERROR_STOP=1 -f sql/veri_hazirlama.sql

& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d retail_ml_db -v ON_ERROR_STOP=1 -f sql/egitim_test_hazirlama.sql

& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d retail_ml_db -v ON_ERROR_STOP=1 -f sql/gelecek_tahmin_hazirlama.sql
```

### SQL Dosyaları

| Dosya | Açıklama |
|---|---|
| schema.sql | Tablo ve indeks yapıları |
| veri_hazirlama.sql | Günlük mağaza satış verileri |
| egitim_test_hazirlama.sql | Eğitim ve test veri setleri |
| gelecek_tahmin_hazirlama.sql | 59 günlük tahmin veri seti |
| analiz_sorgulari.sql | Model ve mağaza karşılaştırmaları |
| performans_analizi.sql | İndeks performans ölçümleri |

### Veri Doğrulama Sonuçları

| Tablo | Kayıt Sayısı | Eşleşme |
|---|---:|---:|
| magaza_gunluk | 136150 | %100 |
| tahmin_donemleri | 123 | %100 |
| donem_gecmis_ozet | 16448 | %100 |
| donem_gecmis_temiz | 16076 | %100 |
| yeni_ml_egitim | 945746 | %100 |
| yeni_ml_egitim_temiz | 622454 | %100 |
| yeni_ml_test | 286304 | %100 |
| magaza_gecmis_ozet | 144 | %100 |
| gelecek_tahmin_verisi | 8201 | %100 |

Yeniden oluşturulan veri hazırlama sorguları mevcut tablolarla karşılaştırılmıştır. Dokuz tablonun tamamında farklı ve eksik kayıt sayısı sıfırdır.

## 7. Model Eğitimi

```bash
python src/gelecek_tahmin_modeli.py
python src/model_iyilestirme.py
python src/hist_gradient_modeli.py
```

Eğitilmiş modeller models klasörüne kaydedilir.

## 8. Satış Tahminlerinin Oluşturulması

```bash
python src/59_gunluk_tahmin.py
python src/iyilestirilmis_rf_59_gunluk_tahmin.py
python src/hist_gradient_59_gunluk_tahmin.py
```

139 mağaza için 59 günlük satış tahmini oluşturulur. Her model için toplam 8201 tahmin kaydı elde edilir.

Tahmin sonuçları reports/csv klasörüne kaydedilir.

## 9. Model Performanslarının Karşılaştırılması

```bash
python src/model_secimi.py
```

Modeller MAE, RMSE ve R² metrikleriyle karşılaştırılır.

## 10. Tahminlerin PostgreSQL'e Kaydedilmesi

```bash
python src/ilk_rf_veritabanina_kaydet.py
python src/rf_tahminlerini_veritabanina_kaydet.py
python src/hist_gradient_veritabanina_kaydet.py
```

Bu komutlar üç modelin tahminlerini PostgreSQL veritabanına kaydeder.

Üç modelin PostgreSQL kayıt işlemleri başarıyla test edilmiştir.

## 11. Grafiklerin Oluşturulması

```bash
python src/uc_model_tahmin_karsilastirma.py
python src/uc_model_tahmin_grafigi.py
python src/magaza_tahmin_grafigi.py
python src/coklu_magaza_analizi.py
```

Grafikler reports/grafikler klasöründe saklanır.

## 12. SQL Analizleri

Model ve mağaza karşılaştırmaları için:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d retail_ml_db -v ON_ERROR_STOP=1 -f sql/analiz_sorgulari.sql
```

Üç modelin eksiksiz karşılaştırılması için üç tahmin tablosunun da doldurulmuş olması gerekir.

Veritabanı performans analizi için:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d retail_ml_db -v ON_ERROR_STOP=1 -f sql/performans_analizi.sql
```

## 13. Veritabanı Performans Sonuçları

magaza_gunluk tablosunda magaza_id ve tarih sütunları üzerinde birleşik B-tree indeksi bulunmaktadır.

Performans ölçümleri EXPLAIN ANALYZE ve BUFFERS kullanılarak gerçekleştirilmiştir.

| Ölçüm | İndeksli | İndeks Kullanımı Kapalı |
|---|---:|---:|
| Birinci ölçüm | 0.194 ms | 285.761 ms |
| İkinci ölçüm | 0.196 ms | 259.638 ms |
| Üçüncü ölçüm | 0.201 ms | 236.247 ms |
| Ortalama | 0.197 ms | 260.549 ms |
| Bellek bloğu erişimi | 64 | 3310 |

Seçilen sorguda indeks kullanımıyla çalışma süresi yaklaşık %99.92 azalmıştır.

Ölçüm sırasında mevcut indeks silinmemiştir. İndeks kullanımı geçici olarak kapatılmış ve işlem sonunda ayarlar geri alınmıştır.

Sonuçlar kullanılan sorguya ve çalışma ortamına özeldir.

## 14. Önemli Notlar

- Ham veri ve eğitilmiş model dosyaları GitHub deposuna dahil edilmemiştir.
- Hazır tahmin sonuçları ve grafikler reports klasöründe bulunmaktadır.
- Veri hazırlama SQL sorguları yeniden oluşturulmuş ve kayıt bazında doğrulanmıştır.
- Veri hazırlama dosyaları boş hedef tablolar için tasarlanmıştır.
- Eski deneysel tabloların tamamı bu kurulum akışına dahil değildir.
- Veri hazırlama ve model eğitimi yerel ortamda gerçekleştirilir; Docker çalışma imajı eğitim yapmaz. Docker ile çalıştırma için aşağıdaki yedekleme ve aktarım adımları uygulanır.
- Ayrı bir test veritabanında 19 tablo oluşturulmuş, 699 ürün, 144 mağaza ve 19.454.838 satış kaydı yüklenmiştir. Dokuz veri hazırlama tablosunun kayıt sayıları ve MD5 içerik özetleri asıl veritabanıyla eşleşmiştir. Model eğitimi sıfırdan tekrarlanmamıştır.

## 15. Yerel Flask ve Streamlit Uygulamasının Çalıştırılması

PostgreSQL sunucusu açık olmalı ve önceki veri hazırlama/tahmin kaydetme işlemleri tamamlanmış olmalıdır. Flask, `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` ve `PGPASSWORD` ortam değişkenlerini destekler. Varsayılan bağlantı bilgileri 4. bölümdeki gibidir.

Yerel bağlantı için `PGPASSWORD` tanımlı değilse Flask, proje ana dizinindeki `.streamlit/secrets.toml` dosyasını kullanır:

```powershell
New-Item -ItemType Directory -Force .streamlit
notepad .\.streamlit\secrets.toml
```

```toml
[postgresql]
password = "POSTGRESQL_SIFRENIZ"
```

Örnek yerine kendi yerel veritabanı şifrenizi yazın. Bu dosya Git dışında tutulmalıdır. Streamlit artık bu şifreyi okumaz.

### Backend

Proje dizininde etkin Python sanal ortamıyla:

```powershell
python -m flask --app backend.api run --host 127.0.0.1 --port 5001
```

### Frontend

Ayrı PowerShell terminalinde proje dizinine geçip sanal ortamı etkinleştirin. API adresini bu terminalde tanımlayın:

```powershell
$env:API_BASE_URL = "http://127.0.0.1:5001"
python -m streamlit run app.py --server.address 127.0.0.1
```

| Bileşen | Adres |
|---|---|
| API | http://127.0.0.1:5001/api/health |
| Swagger | http://127.0.0.1:5001/api/docs/ |
| Streamlit | http://127.0.0.1:8501 |

Flask ve Streamlit terminalleri açık kalmalıdır. Uygulamaları durdurmak için ilgili terminalde Ctrl+C kullanılır. Flask geliştirme sunucusu yerel test içindir.

Arayüzün beş bölümü Genel Bakış, Satış Tahminleri, Model Karşılaştırması, Mağaza Analizi ve Veritabanı Analizidir. Frontend yalnızca Flask API üzerinden veri alır. Flask salt okunur oturumlarla PostgreSQL'e bağlanır. Tahminler ve ölçüm sonuçları yeniden model eğitimi yapılmadan gösterilir.

## 16. Docker ile Kurulum ve Çalıştırma

Docker Desktop'ı Linux container modunda başlatın. Bu kurulumda Windows'taki PostgreSQL veritabanı değiştirilmez; Docker içinde ayrı bir kopyası oluşturulur. İmaj yalnızca çalışma zamanı kodlarını ve paketlerini içerir. Ham veri, eğitim kodları, eğitilmiş model dosyaları ve veritabanı yedeği imaja dahil değildir.

### 16.1. Docker ve imaj kontrolü

```powershell
docker --version
docker compose version
docker info --format "{{.ServerVersion}}"
docker build -t retail-ml-app:1.0 .
```

### 16.2. PostgreSQL yedeğinin alınması

Bu adım, yerel veritabanı 4–10. bölümlere göre hazırlanmışsa uygulanır. Elinizde uygun bir CUSTOM format PostgreSQL yedeği varsa yeni yedek almak yerine `$yedek` değişkenine onun yolunu atayabilirsiniz. GitHub deposunda yedek dosyası bulunmaz.

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\retail_ml_docker_backup"
$yedek = "$env:USERPROFILE\retail_ml_docker_backup\retail_ml_db_$(Get-Date -Format yyyyMMdd_HHmmss).dump"
& "C:\Program Files\PostgreSQL\18\bin\pg_dump.exe" -h localhost -p 5432 -U postgres -W -Fc -d retail_ml_db -f "$yedek"
if ($LASTEXITCODE -ne 0) { throw "Yedekleme basarisiz" }
& "C:\Program Files\PostgreSQL\18\bin\pg_restore.exe" --list "$yedek"
if ($LASTEXITCODE -ne 0) { throw "Yedek okunamadi" }
```

Yedek proje dizini dışında saklanır. Şifre istenirse terminale girilir, kaynak koda yazılmaz.

### 16.3. Docker şifresi ve yapılandırma

Proje dizininde aşağıdaki komut, `.env.docker` yoksa rastgele bir şifre oluşturur. Mevcut dosyanın üzerine yazmaz. Daha önce başlatılmış bir PostgreSQL volume için ilk kurulumda kullanılan şifre dosyası korunmalıdır.

```powershell
python -c "import secrets; from pathlib import Path; p=Path('.env.docker'); p.exists() or p.write_text('POSTGRES_PASSWORD='+secrets.token_hex(24)+'\n', encoding='utf-8')"
git check-ignore .env.docker
docker compose --env-file .env.docker config --quiet
```

`git check-ignore` çıktısı `.env.docker` olmalıdır; aksi halde dosyayı Git'e eklemeden önce ignore kuralını düzeltin. Şifre dosyası paylaşılmamalıdır. Docker Compose için aynı adlı bir sistem ortam değişkeni tanımlıysa dosyadaki değeri geçersiz kılabileceğine dikkat edin.

### 16.4. PostgreSQL servisi ve veritabanı aktarımı

```powershell
docker compose --env-file .env.docker up -d db
docker compose --env-file .env.docker ps
```

`db` servisi healthy durumuna geldiğinde aşağıdaki kontrolü yapın:

```powershell
docker compose --env-file .env.docker exec -T db psql -U postgres -d retail_ml_db -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';"
```

İlk aktarımda boş veritabanında sonuç 0 olmalıdır. Dolu bir veritabanında geri yüklemeyi tekrar çalıştırmayın. Veri zaten aktarılmışsa bu adımı atlayın ve mevcut kayıtları kontrol edin.

Boş veritabanı için:

```powershell
docker cp "$yedek" retail-ml-docker-db-1:/tmp/retail_ml_db.dump
if ($LASTEXITCODE -ne 0) { throw "Yedek kopyalanamadi" }
docker compose --env-file .env.docker exec -T db pg_restore -U postgres -d retail_ml_db --no-owner --no-privileges --exit-on-error --single-transaction /tmp/retail_ml_db.dump
if ($LASTEXITCODE -ne 0) { throw "Geri yukleme basarisiz" }
```

Aktarımın ardından:

```powershell
docker compose --env-file .env.docker exec -T db psql -U postgres -d retail_ml_db -c "SELECT COUNT(*) FROM public.sales;"
docker compose --env-file .env.docker exec -T db psql -U postgres -d retail_ml_db -c "SELECT (SELECT COUNT(*) FROM products) AS urun, (SELECT COUNT(*) FROM stores) AS magaza, (SELECT COUNT(*) FROM satis_tahminleri) AS rf, (SELECT COUNT(*) FROM satis_tahminleri_rf_iyilestirilmis) AS rf_iyilestirilmis, (SELECT COUNT(*) FROM satis_tahminleri_hist_gradient) AS hist_gradient;"
```

| Veri | Beklenen kayıt sayısı |
|---|---:|
| Satış | 19.454.838 |
| Ürün | 699 |
| Mağaza | 144 |
| Her modelin tahmin tablosu | 8.201 |

### 16.5. Bütün servisleri başlatma

```powershell
docker compose --env-file .env.docker up -d --build
docker compose --env-file .env.docker ps
```

| Servis | Container portu | Host adresi |
|---|---:|---|
| db (PostgreSQL 18) | 5432 | Host'a yayımlanmaz |
| api (Flask ve Swagger) | 5000 | http://127.0.0.1:5002 |
| frontend (Streamlit) | 8501 | http://127.0.0.1:8502 |

Compose ağı içinde Streamlit, `http://api:5000` üzerinden Flask'a; Flask, `db:5432` üzerinden PostgreSQL'e bağlanır. Swagger adresi `http://127.0.0.1:5002/api/docs/` olur.

### 16.6. Çalışma ve kalıcı veri kontrolü

Tarayıcıda `http://127.0.0.1:5002/api/ozet` ve `http://127.0.0.1:8502` adreslerini açın. Genel özet değerleri 19.454.838 satış, 144 mağaza, 699 ürün ve 3 model olmalıdır. Beş arayüz sayfasını kontrol edin.

```powershell
docker compose --env-file .env.docker down
docker compose --env-file .env.docker up -d
docker compose --env-file .env.docker ps
docker compose --env-file .env.docker exec -T db psql -U postgres -d retail_ml_db -c "SELECT COUNT(*) FROM public.sales;"
```

Container'lar yeniden oluşturulduğunda satış kayıt sayısının 19.454.838 olarak kaldığı test edilmiştir. `postgres_data` isimli volume verileri saklar. **`down -v` kullanmayın; volume içindeki verileri silebilir.**

## 17. Postman ve Swagger Testleri

`docs/postman_collection.json` dosyasını Postman üzerinden içe aktarın. Koleksiyon değişkenleri bölümünde `base_url` değerini seçtiğiniz ortama göre güncelleyin:

- Yerel Flask: `http://127.0.0.1:5001`
- Docker Flask: `http://127.0.0.1:5002`

Collection Runner üzerinden dokuz isteği bir kez çalıştırın.

| İstek | Beklenen HTTP kodu |
|---|---:|
| `/api/health` | 200 |
| `/api/ozet` | 200 |
| `/api/tahminler` (S0085, Kasım 2019, iyileştirilmiş RF) | 200 |
| `/api/magaza/S0085` | 200 |
| `/api/modeller` | 200 |
| `/api/veritabani` | 200 |
| `/api/tahminler?model=abc` | 400 |
| `/api/tahminler?baslangic=2019-12-29&bitis=2019-11-01` | 400 |
| `/api/magaza/S9999` | 404 |

Postman'da dokuz otomatik HTTP durum kodu testi başarılı olmuştur. Docker üzerinde aynı dokuz istek Python `requests` ile test edilmiş ve tamamı beklenen HTTP kodunu döndürmüştür. Bu otomatik testler tüm yanıt alanlarının kapsamlı doğrulaması değildir.

Swagger UI üzerinden bir endpoint seçip **Try it out** ve **Execute** düğmelerini kullanabilirsiniz. Yerel Swagger testinde `/api/ozet` HTTP 200 ve beklenen dört değeri döndürmüştür. `docs/openapi.json` dosyası API parametreleri ve örnek yanıtlarını içerir.

## 18. Güvenlik ve Sınırlılıklar

- `.env.docker`, `.streamlit/secrets.toml`, ham veriler, model dosyaları ve veritabanı yedekleri GitHub'a gönderilmemelidir.
- Yerel kullanım için portlar loopback adresine bağlanmıştır; PostgreSQL container portu dışarıya açılmamıştır.
- Flask geliştirme sunucusu üretim için uygun değildir. Üretimde ayrı veritabanı rolleri, kimlik doğrulama ve ek güvenlik önlemleri gerekir.
- Docker imajı hazır tahminlerin sunulması içindir. Sıfırdan model eğitimi, bağımsız yeni bilgisayarda kurulum ve tahmin döneminin gerçek satışlarla karşılaştırılması tamamlanmış testler değildir.
- Model ve indeks performans değerleri daha önceki ölçümlere dayanmaktadır.

[Ana proje sayfasına dön](../README.md)
