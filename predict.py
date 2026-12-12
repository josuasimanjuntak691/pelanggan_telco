import os

import joblib
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(BASE_DIR, 'model_churn_xgb.pkl'))

TAMBAHAN = ['online_security', 'online_backup', 'device_protection',
            'tech_support', 'streaming_tv', 'streaming_movies']

# nilai awal semua kolom isian
awal = dict(senior='No', partner='No', dependents='No', tenure=12, monthly=70.0,
            contract='Month-to-month', paperless='Yes', payment='Electronic check',
            multiple_lines='No', internet='DSL',
            online_security='No', online_backup='No', device_protection='No',
            tech_support='No', streaming_tv='No', streaming_movies='No')

# contoh pelanggan: hanya kolom yang berbeda dari nilai awal
contoh = {
    '🚨 Pelanggan baru, kontrak bulanan': dict(
        tenure=2, monthly=95.0, internet='Fiber optic',
        streaming_tv='Yes', streaming_movies='Yes'),
    '🤔 Perlu diwaspadai': dict(
        tenure=36, monthly=70.0),
    '😊 Pelanggan setia': dict(
        tenure=60, monthly=60.0, partner='Yes', dependents='Yes',
        contract='Two year', paperless='No', payment='Credit card (automatic)',
        online_security='Yes', online_backup='Yes', tech_support='Yes'),
}

# (ikon, judul, warna) berdasarkan hasil model dan skor risiko
level = {
    'tinggi': ('🔴', 'Berisiko tinggi churn', '#e76f51'),
    'waspada': ('🟡', 'Perlu diwaspadai', '#e9c46a'),
    'rendah': ('🟢', 'Risiko churn rendah', '#2a9d8f'),
}


def banner():
    st.html("""
    <div style="background: linear-gradient(135deg, #1b1b3a 0%, #693668 55%, #e76f51 100%);
                padding: 32px 36px; border-radius: 18px; color: white;">
        <div style="font-size: 32px; font-weight: 700;">🔮 Cek Risiko Churn Pelanggan</div>
        <div style="font-size: 16px; margin-top: 6px; opacity: 0.95;">
            Isi profil dan layanan pelanggan, lalu lihat skor risikonya dan langkah retensi yang disarankan
        </div>
    </div>
    """)


def isi_contoh(nilai):
    for kolom, isi in {**awal, **nilai}.items():
        st.session_state[kolom] = isi


def saran(s):
    """Langkah retensi dari temuan EDA, hanya untuk faktor yang berlaku pada pelanggan ini."""
    daftar = []
    if s['contract'] == 'Month-to-month':
        daftar.append('📄 **Kontrak bulanan:** tawarkan insentif beralih ke kontrak 1 atau 2 tahun '
                      '(churn kontrak bulanan 42,7% vs 2,8% pada kontrak 2 tahun).')
    if s['payment'] == 'Electronic check':
        daftar.append('💳 **Electronic check:** dorong pindah ke pembayaran otomatis '
                      '(churn 45,3% vs 15–17%).')
    if s['internet'] == 'Fiber optic':
        daftar.append('📶 **Fiber optic:** pantau kualitas layanan dan tanyakan kepuasan pelanggan '
                      '(churn 41,9% vs 19,0% pada DSL).')
    if s['internet'] != 'No' and (s['tech_support'] == 'No' or s['online_security'] == 'No'):
        daftar.append('🛠️ **Tanpa Tech Support atau Online Security:** tawarkan sebagai paket '
                      '(churn sekitar 42% vs sekitar 15% yang berlangganan).')
    if s['tenure'] <= 12:
        daftar.append('🆕 **Tahun pertama:** beri perhatian khusus lewat program onboarding '
                      '(churn 47,4% pada 12 bulan pertama).')
    return daftar


def run():
    banner()

    for kolom, isi in awal.items():
        st.session_state.setdefault(kolom, isi)

    st.write('**Coba cepat dengan contoh:**')
    for kolom, (nama, nilai) in zip(st.columns(3), contoh.items()):
        kolom.button(nama, on_click=isi_contoh, args=(nilai,), width='stretch')

    kiri, kanan = st.columns(2)

    with kiri:
        with st.container(border=True):
            st.markdown('**👤 Profil**')
            profil1, profil2 = st.columns(2)
            profil1.selectbox('Senior citizen', ('No', 'Yes'), key='senior')
            profil2.selectbox('Partner', ('No', 'Yes'), key='partner')
            profil1.selectbox('Dependents', ('No', 'Yes'), key='dependents')
            profil2.slider('Tenure (bulan)', min_value=0, max_value=72, key='tenure',
                           help='Sudah berapa bulan menjadi pelanggan')

        with st.container(border=True):
            st.markdown('**💳 Kontrak & tagihan**')
            st.selectbox('Contract', ('Month-to-month', 'One year', 'Two year'), key='contract')
            tagihan1, tagihan2 = st.columns(2)
            tagihan1.selectbox('Payment method', ('Electronic check', 'Mailed check',
                                                  'Bank transfer (automatic)', 'Credit card (automatic)'),
                               key='payment')
            tagihan2.selectbox('Paperless billing', ('Yes', 'No'), key='paperless')
            st.number_input('Monthly charges', min_value=18.0, max_value=120.0, step=5.0, key='monthly',
                            help='Tagihan per bulan')

    with kanan:
        with st.container(border=True):
            st.markdown('**📶 Layanan**')
            layanan1, layanan2 = st.columns(2)
            internet = layanan1.selectbox('Internet service', ('DSL', 'Fiber optic', 'No'), key='internet')
            layanan2.selectbox('Multiple lines', ('No', 'Yes', 'No phone service'), key='multiple_lines')
            tanpa_internet = internet == 'No'
            for i, kolom in enumerate(TAMBAHAN):
                (layanan1 if i % 2 == 0 else layanan2).selectbox(
                    kolom.replace('_', ' ').capitalize(), ('No', 'Yes'),
                    key=kolom, disabled=tanpa_internet)
            if tanpa_internet:
                st.caption('Tanpa internet, layanan tambahan otomatis dianggap "No internet service".')

    if st.button('Prediksi risiko churn', type='primary', width='stretch', key='prediksi'):
        s = {k: st.session_state[k] for k in awal}

        # tanpa internet, layanan tambahan otomatis "No internet service"
        if s['internet'] == 'No':
            for kolom in TAMBAHAN:
                s[kolom] = 'No internet service'

        data = pd.DataFrame([{
            'SeniorCitizen': 1 if s['senior'] == 'Yes' else 0,
            'Partner': s['partner'],
            'Dependents': s['dependents'],
            'tenure': s['tenure'],
            'MultipleLines': s['multiple_lines'],
            'InternetService': s['internet'],
            'OnlineSecurity': s['online_security'],
            'OnlineBackup': s['online_backup'],
            'DeviceProtection': s['device_protection'],
            'TechSupport': s['tech_support'],
            'StreamingTV': s['streaming_tv'],
            'StreamingMovies': s['streaming_movies'],
            'Contract': s['contract'],
            'PaperlessBilling': s['paperless'],
            'PaymentMethod': s['payment'],
            'MonthlyCharges': s['monthly'],
            'TotalCharges': s['tenure'] * s['monthly'],
        }])
        data['SeniorCitizen'] = data['SeniorCitizen'].astype('object')

        churn = model.predict(data)[0] == 1
        skor = float(model.predict_proba(data)[0, 1])

        if churn:
            kunci = 'tinggi'
        elif skor >= 0.3:
            kunci = 'waspada'
        else:
            kunci = 'rendah'
        ikon, judul, warna = level[kunci]

        st.html(f"""
        <div style="border-left: 8px solid {warna}; background: {warna}26;
                    border-radius: 14px; padding: 22px 26px;">
            <div style="font-size: 13px; opacity: 0.7;">Hasil prediksi</div>
            <div style="font-size: 32px; font-weight: 700;">{ikon} {judul}</div>
            <div style="font-size: 15px; margin-top: 4px;">
                Skor risiko churn: <b>{skor:.0%}</b>
            </div>
            <div style="background: rgba(128,128,128,0.25); border-radius: 8px; height: 12px; margin-top: 14px;">
                <div style="width: {skor:.0%}; background: {warna}; height: 12px; border-radius: 8px;"></div>
            </div>
        </div>
        """)

        if kunci == 'rendah':
            st.write('Tidak ada tindakan khusus. Pertahankan kualitas layanan.')
        else:
            for baris in saran(s):
                st.markdown(f'- {baris}')

        st.caption('Skor berasal dari model XGBoost yang dilatih dengan scale_pos_weight, jadi lebih tepat '
                   'dibaca sebagai peringkat risiko daripada peluang pasti. Pada data test, model menangkap '
                   '77% pelanggan yang benar-benar churn (recall), dengan precision 51%.')


if __name__ == '__main__':
    run()