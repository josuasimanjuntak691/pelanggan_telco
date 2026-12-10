# Prediksi Churn Pelanggan Telekomunikasi dengan Machine Learning

Model klasifikasi untuk memprediksi pelanggan yang berisiko berhenti berlangganan (churn),
agar program retensi bisa diarahkan ke pelanggan yang tepat.

🔗 **Coba aplikasinya:** [pelanggantelco.streamlit.app](https://pelanggantelco-3vzi3fzs7jdgcz9xqmdmhm.streamlit.app/)

## Latar Belakang
Sebuah perusahaan telekomunikasi kehilangan **26,5% pelanggannya**. Mempertahankan pelanggan
lama jauh lebih murah daripada mendapatkan pelanggan baru, sehingga perusahaan perlu
mengetahui siapa yang berisiko churn sebelum mereka benar-benar berhenti.

## Dataset
- **Sumber:** [Telco Customer Churn](LINK-KAGGLE) (Kaggle)
- **Jumlah data:** 7.043 pelanggan, terdiri dari 1.869 churn (26,5%) dan 5.174 tidak churn
- **Fitur:** data demografi, jenis kontrak, layanan yang digunakan, metode pembayaran, dan tagihan

## Temuan Utama dari EDA

| Faktor | Churn rate |
|---|---|
| Kontrak bulanan | **42,7%** (vs 11,3% kontrak 1 tahun, 2,8% kontrak 2 tahun) |
| Pembayaran electronic check | **45,3%** (vs 15–17% pembayaran otomatis) |
| Internet fiber optic | **41,9%** |
| Tanpa TechSupport / OnlineSecurity | **~42%** (vs ~15% yang berlangganan) |

Pelanggan churn juga menumpuk di **tahun pertama** berlangganan. Pelanggan yang melewati
2 tahun cenderung bertahan.

## Pendekatan
1. **Data cleaning:** missing value pada `TotalCharges` ternyata milik pelanggan baru (tenure 0)
2. **Feature selection:** uji chi-square (fitur kategorikal), Mann-Whitney U (fitur numerik), dan VIF
3. **Preprocessing:** pipeline dengan `ColumnTransformer` (imputer, encoder, scaler)
4. **Model:** membandingkan 5 algoritma dengan cross-validation, metrik **ROC-AUC** karena data tidak seimbang
5. **Tuning:** GridSearchCV pada model terbaik (XGBoost), termasuk `scale_pos_weight` untuk menangani imbalance

## Hasil

Perbandingan model (ROC-AUC, rata-rata cross-validation):

| Model | Train | Validasi |
|---|---|---|
| KNN | 0,895 | 0,778 |
| SVM | 0,865 | 0,803 |
| Decision Tree | 1,000 | 0,660 |
| Random Forest | 1,000 | 0,818 |
| XGBoost | 0,989 | 0,819 |
| **XGBoost (tuned)** | **0,870** | **0,842 (test)** |

Model akhir pada data test (1.756 pelanggan):
- **ROC-AUC 0,842**, dengan selisih train–test yang jauh lebih kecil dibanding sebelum tuning
- **Recall churn 0,77:** model menangkap 77% pelanggan yang benar-benar churn
- **Precision churn 0,51:** sekitar separuh prediksi churn adalah false alarm. Trade-off ini
  dapat diterima karena biaya kehilangan pelanggan lebih besar daripada biaya program retensi

## Rekomendasi Bisnis
1. Prioritaskan retensi pada pelanggan **fiber optic dengan kontrak bulanan**, misalnya
   dengan insentif untuk beralih ke kontrak tahunan
2. Perkuat program retensi di **tahun pertama** berlangganan
3. Dorong pelanggan beralih ke **pembayaran otomatis**
4. Tawarkan **TechSupport dan OnlineSecurity** sebagai paket untuk pelanggan berisiko

## Struktur Repository
```
├── notebooks/
│   ├── telco_churn_training.ipynb    # EDA, feature engineering, training, tuning
│   └── telco_churn_inference.ipynb   # contoh prediksi pada data baru
├── streamlit_app.py                  # entry point aplikasi
├── eda.py                            # halaman EDA aplikasi
├── predict.py                        # halaman prediksi aplikasi
├── model_churn_xgb.pkl               # pipeline model XGBoost
├── data.csv                          # dataset untuk halaman EDA
├── gambar.jpg
└── requirements.txt
```

## Menjalankan Aplikasi Secara Lokal
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Tools
Python, Pandas, Scikit-learn, XGBoost, SciPy, Statsmodels, Matplotlib, Seaborn, Streamlit

---
**Josua Simanjuntak** · [LinkedIn](www.linkedin.com/in/josua-simanjuntak1)