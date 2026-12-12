import streamlit as st

import eda
import predict


st.set_page_config(
    page_title='Prediksi Churn Telco',
    page_icon='📞',
    layout='wide',
    initial_sidebar_state='expanded',
)

st.sidebar.title('📞 Menu')
halaman = st.sidebar.radio('Pilih halaman', ('📊 EDA', '🔮 Prediksi'))
st.sidebar.caption('XGBoost • Telco Customer Churn')

if halaman == '📊 EDA':
    eda.run()
else:
    predict.run()