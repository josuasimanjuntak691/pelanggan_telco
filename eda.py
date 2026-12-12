import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MERAH = '#e76f51'
BIRU = '#2a6f97'


def persen(x):
    return f'{x:.1f}%'.replace('.', ',')


def banner():
    st.html("""
    <div style="background: linear-gradient(135deg, #1b1b3a 0%, #693668 55%, #e76f51 100%);
                padding: 40px 36px; border-radius: 18px; color: white;">
        <div style="font-size: 38px; font-weight: 700;">📞 Siapa yang Akan Berhenti Berlangganan?</div>
        <div style="font-size: 18px; margin-top: 8px; opacity: 0.95;">
            Kenali pelanggan berisiko churn sebelum mereka benar-benar pergi
        </div>
        <div style="font-size: 13px; margin-top: 18px; opacity: 0.8;">
            XGBoost &nbsp;•&nbsp; Telco Customer Churn &nbsp;•&nbsp; 7.043 pelanggan
        </div>
    </div>
    """)


def kartu(kolom, ikon, judul, angka, pembanding, warna):
    kolom.html(f"""
    <div style="border-top: 6px solid {warna}; background: rgba(128,128,128,0.10);
                border-radius: 12px; padding: 16px; min-height: 200px;">
        <div style="font-size: 28px;">{ikon}</div>
        <div style="font-size: 16px; font-weight: 700;">{judul}</div>
        <div style="font-size: 30px; font-weight: 700; color: {warna};">{persen(angka)}</div>
        <div style="font-size: 12px; opacity: 0.7;">pelanggan churn</div>
        <div style="font-size: 13px; margin-top: 8px;">{pembanding}</div>
    </div>
    """)


def muat_data():
    df = pd.read_csv(os.path.join(BASE_DIR, 'data.csv'))
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
    df['Churn'] = df['Churn'].map({'Yes': 'Churn', 'No': 'Tidak churn'})
    return df


def run():
    df = muat_data()
    churn = df['Churn'] == 'Churn'

    def rate(kondisi):
        return churn[kondisi].mean() * 100

    banner()

    # ringkasan
    kolom1, kolom2, kolom3 = st.columns(3)
    kolom1.metric('👥 Jumlah pelanggan', f'{len(df):,}', border=True)
    kolom2.metric('🚪 Churn rate', persen(churn.mean() * 100), border=True)
    kolom3.metric('🆕 Churn tahun pertama', persen(rate(df['tenure'] <= 12)), border=True)

    # empat faktor risiko
    st.subheader('Empat faktor yang paling mencolok')
    kartu_1, kartu_2, kartu_3, kartu_4 = st.columns(4)
    kartu(kartu_1, '📄', 'Kontrak bulanan', rate(df['Contract'] == 'Month-to-month'),
          f"vs {persen(rate(df['Contract'] == 'Two year'))} pada kontrak 2 tahun", '#e76f51')
    kartu(kartu_2, '💳', 'Electronic check', rate(df['PaymentMethod'] == 'Electronic check'),
          f"vs {persen(rate(df['PaymentMethod'].str.contains('automatic')))} pada pembayaran otomatis", '#f4a261')
    kartu(kartu_3, '📶', 'Fiber optic', rate(df['InternetService'] == 'Fiber optic'),
          f"vs {persen(rate(df['InternetService'] == 'DSL'))} pada DSL", '#e9c46a')
    kartu(kartu_4, '🛠️', 'Tanpa Tech Support', rate(df['TechSupport'] == 'No'),
          f"vs {persen(rate(df['TechSupport'] == 'Yes'))} yang berlangganan", '#8ab17d')

    bulanan_baru = (df['Contract'] == 'Month-to-month') & (df['tenure'] <= 12)
    st.info(f'💡 Pelanggan **kontrak bulanan di tahun pertama** paling rentan: '
            f'**{persen(rate(bulanan_baru))}** di antaranya berhenti berlangganan.')

    # detail
    tab1, tab2, tab3 = st.tabs(['📊 Churn per faktor', '📈 Sebaran angka', '📋 Data pelanggan'])

    with tab1:
        faktor = {
            'Jenis kontrak': 'Contract',
            'Metode pembayaran': 'PaymentMethod',
            'Layanan internet': 'InternetService',
            'Tech support': 'TechSupport',
            'Online security': 'OnlineSecurity',
            'Senior citizen': 'SeniorCitizen',
            'Paperless billing': 'PaperlessBilling',
            'Punya partner': 'Partner',
            'Punya tanggungan': 'Dependents',
        }
        pilihan = st.selectbox('Pilih faktor', list(faktor))
        kolom = faktor[pilihan]

        data = df[[kolom]].copy()
        if kolom == 'SeniorCitizen':
            data[kolom] = data[kolom].map({0: 'Bukan senior', 1: 'Senior'})
        data['churn'] = churn * 100
        hasil = data.groupby(kolom)['churn'].mean().sort_values(ascending=False)

        fig, ax = plt.subplots(figsize=(10, 3.6))
        sns.barplot(x=hasil.values, y=hasil.index, color=BIRU, ax=ax)
        ax.bar_label(ax.containers[0], fmt='%.1f%%', padding=3)
        ax.axvline(churn.mean() * 100, color=MERAH, linestyle='--')
        ax.text(churn.mean() * 100 + 0.5, -0.45, f'rata-rata {persen(churn.mean() * 100)}',
                color=MERAH, fontsize=9)
        ax.set_xlabel('Churn rate (%)')
        ax.set_ylabel('')
        ax.set_xlim(0, max(hasil.max() * 1.15, 10))
        ax.spines[['top', 'right']].set_visible(False)
        st.pyplot(fig)

    with tab2:
        angka = {'Lama berlangganan (bulan)': 'tenure',
                 'Tagihan bulanan': 'MonthlyCharges',
                 'Total tagihan': 'TotalCharges'}
        pilihan = st.selectbox('Pilih kolom', list(angka))

        fig, ax = plt.subplots(figsize=(10, 4))
        sns.histplot(data=df, x=angka[pilihan], hue='Churn', bins=30, kde=True,
                     stat='density', common_norm=False,
                     palette={'Churn': MERAH, 'Tidak churn': BIRU}, ax=ax)
        ax.set_xlabel(pilihan)
        ax.spines[['top', 'right']].set_visible(False)
        st.pyplot(fig)

        keterangan = {
            'tenure': 'Pelanggan churn menumpuk di bulan-bulan awal berlangganan.',
            'MonthlyCharges': f"Churn rate {persen(rate(df['MonthlyCharges'] > 70))} pada tagihan di atas 70, "
                              f"vs {persen(rate(df['MonthlyCharges'] <= 70))} pada tagihan 70 ke bawah.",
            'TotalCharges': f"Churn rate {persen(rate(df['TotalCharges'] < 1000))} pada total tagihan di bawah 1.000, "
                            f"vs {persen(rate(df['TotalCharges'] >= 1000))} pada 1.000 ke atas.",
        }
        st.caption(keterangan[angka[pilihan]])

    with tab3:
        st.dataframe(df.drop(columns='customerID'), width='stretch', hide_index=True)
        st.caption(f'{len(df):,} pelanggan, {df.shape[1] - 1} kolom.')


if __name__ == '__main__':
    run()