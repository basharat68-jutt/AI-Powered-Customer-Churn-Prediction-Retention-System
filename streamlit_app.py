import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title='Customer Churn Dashboard',
    page_icon= '📊',
    layout='wide'
)

# Prediction History Storage
if "prediction_history" not in st.session_state:
    st.session_state.prediction_history = []

# Load Dataset
df = pd.read_csv('WA_Fn-UseC_-Telco-Customer-Churn.csv')

# Load TotalCharges
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].astype(str).str.strip(),errors='coerce')

df = df.dropna(subset=['TotalCharges'])

# Side Navigation

st.sidebar.title("Customer Churn System")

page = st.sidebar.radio(
    'Navigation',
    ['Home','Data','Predict','History','Dashboard']
)

# Home Page
if page == 'Home':
    st.title('Custoer Churn Prediction System')
    st.write('Welcoe to Customer Churn Analytics!')

# Data Page
elif page =='Data':
    st.title('Customer Dataset')
    st.dataframe(df,width='stretch')

# Dashboard Page
elif page == 'Dashboard':

    st.title('Churn Indicator Dashboard')

    #KPI Metrics
    total_coustomers = len(df)
    total_monthly = df['MonthlyCharges'].sum()
    total_charges = df['TotalCharges'].sum()
    retained = (df['Churn'] == 'No').sum()
    churn_rate = (df['Churn'] == 'Yes').mean()*100

    col1, col2, col3,col4 = st.columns(4)

    col1.metric('Total Customers', total_coustomers)
    col2.metric('Monthly Charges', f'${total_monthly:,.0f}')
    col3.metric('Total Charges', f'${total_charges:,.0f}')
    col4.metric('Customers Retained', retained)

    st.divider()

    # Churn Rate Gauge
    fig_guage = px.pie(
        values=[churn_rate,100-churn_rate],
        names=['Churn','Retained'],
        hole=0.7,
        title=f'Churn Rate: {churn_rate:.2f}%'
    )

    # Churn by Internet Service
    internet_churn = (
        df.groupby('InternetService')['Churn'].apply(lambda x: (x=='Yes').mean() * 100).reset_index(name='Churn Rate')
    )

    fig_internet = px.pie(
        internet_churn,
        names='InternetService',
        values='Churn Rate',
        title='Churn by Internet Service'
    )

    # Churn by Contract
    contract_churn = (
        df.groupby('Contract')['Churn'].apply(lambda x: (x=='Yes').mean()*100).reset_index(name='Churn Rate')
    )

    fig_contract = px.bar(
        contract_churn,
        x='Contract',
        y='Churn Rate',
        title='Churn Rate by Contract'
    )

    col1, col2 = st.columns(2)

    col1.plotly_chart(fig_guage, width='stretch')
    col2.plotly_chart(fig_internet, width='stretch')

    st.plotly_chart(fig_contract, width='stretch')

# Predict
elif page == 'Predict':
    API_URL = 'https://ai-customer-churn-project-basharat.vercel.app/predict'

    st.title('Customer Churn Prediction')
    st.markdown('Enter Your Details Below')

    #Input Fields
    Gender =st.selectbox('Gender',['Male','Female'])
    Partner = st.selectbox('Partner',['Yes','No'])
    Dependents = st.selectbox('Dependents',['Yes','No'])
    PhoneService = st.selectbox('PhoneService',['Yes','No'])
    MultipleLines = st.selectbox('MultipleLines',['No phone service', 'No', 'Yes'])
    InternetService = st.selectbox('InternetService',['DSL', 'Fiber optic', 'No'])
    OnlineSecurity = st.selectbox('OnlineSecurity',['No', 'Yes', 'No internet service'])
    OnlineBackup = st.selectbox('OnlineBackup',['Yes', 'No', 'No internet service'])
    DeviceProtection = st.selectbox('DeviceProtection',['No', 'Yes', 'No internet service'])
    TechSupport = st.selectbox('TechSupport',['No', 'Yes', 'No internet service'])
    StreamingTV = st.selectbox('StreamingTV',['No', 'Yes', 'No internet service'])
    StreamingMovies = st.selectbox('StreamingMovies',['No', 'Yes', 'No internet service'])
    Contract = st.selectbox('Contract',['Month-to-month', 'One year', 'Two year'])
    PaperlessBilling = st.selectbox('PaperlessBilling',['Yes', 'No'])
    PaymentMethod = st.selectbox('PaymentMethod',['Electronic check','Mailed check','Bank transfer (automatic)','Credit card (automatic)'])
    SeniorCitizen = st.number_input('SeniorCitizen',max_value=1,min_value=0,value=0)
    Tenure = st.number_input('Tenure')
    MonthlyCharges = st.number_input('MonthlyCharges')
    TotalCharges = st.number_input('TotalCharges')


    if st.button('Predicts'):
        input_data = {
                        'gender' : Gender,
                        'Partner' : Partner,
                        'Dependents' : Dependents,
                        'PhoneService' : PhoneService,
                        'MultipleLines' : MultipleLines,
                        'InternetService' : InternetService,
                        'OnlineSecurity' : OnlineSecurity,
                        'OnlineBackup' : OnlineBackup,
                        'DeviceProtection' : DeviceProtection,
                        'TechSupport' : TechSupport,
                        'StreamingTV' : StreamingTV,
                        'StreamingMovies' : StreamingMovies,
                        'Contract' : Contract,
                        'PaperlessBilling' : PaperlessBilling,
                        'PaymentMethod' : PaymentMethod,
                        'SeniorCitizen' : SeniorCitizen,
                        'tenure' : Tenure,
                        'MonthlyCharges' : MonthlyCharges,
                        'TotalCharges' : TotalCharges
        }

        response = requests.post(API_URL,json=input_data,timeout=10)    

        if response.status_code==200:
            result = response.json()

            if 'churn' in result:
                prediction = result['churn']
                if prediction == 1:
                    st.error('This Person Will Leave.')
                    prediction_label = 'Will Leave'
                elif prediction == 0:
                    st.success('This Person Will Not Leave.')
                    prediction_label = 'Will Not Leave'
                else:
                    st.warning(f'Unexpected Prediction Value{prediction}')
                    prediction_label = 'Unknown'

                # Save Prediction in History
                history_record = {
                    'Prediction ID' : len(st.session_state.prediction_history)+1,
                    'Date & Time' : datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'Prediction' : prediction_label,
                    'Churn Value' : prediction,
                    'Churn Probability' : result.get('churn_probability', 'Not provided'),
                    **input_data
                }
                st.session_state.prediction_history.append(history_record)
                st.success('Prediction saved in History!')

            else:
                st.warning('API response mein "churn" field he nahi hai.')
        else:
            st.error(f'API Error{response.status_code}')
            st.code(response.text)

elif page == 'History':
        st.title('Prediction History')
        st.write('View all previous customer preictions.')

        history = st.session_state.prediction_history
        if len(history) > 0:
            history_df = pd.DataFrame(history)

            total_predictions = len(history_df)
            churned = (history_df['Churn Value'] == 1).sum()
            retained =(history_df['Churn Value'] == 0).sum()

            col1, col2, col3 = st.columns(3)
            col1.metric('Total Predictions', total_predictions)
            col2.metric('Churn Customers', churned)
            col3.metric('Retained Customers', retained)
            st.divider()

            #Search Prediction

            search = st.text_input('Search Prediction ID')

            if search:
                history_df = history_df[
                    history_df['Prediction ID'].astype(str).str.contains(search)
                ]

            #Display History

            st.subheader('Customer Prediction Record')
            st.dataframe(
                history_df,
                width='stretch',
                hide_index=True
            )

            #Download History
            csv = history_df.to_csv(index=False).encode('utf-8')

            st.download_button(
                label='📥 Download History',
                data=csv,
                file_name='customer_prediction_history.csv',
                mime='text/csv'
            )

            st.divider()

            # Clear History
            if st.button('🗑️ Clear History'):

                st.session_state.prediction_history = []

                st.success('History Cleared Successfully!')

                st.rerun()

        else:

            st.info('No Prediction History Available Yet.')
