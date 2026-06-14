import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from babel.numbers import format_currency
sns.set(style='dark')

filesemua = "all_data.csv"  
data = pd.read_csv(filesemua)

data['dteday'] = pd.to_datetime(data['dteday'])
data['year'] = data['dteday'].dt.year
data['month'] = data['dteday'].dt.month


data['days_since_last'] = (data['dteday'].max() - data['dteday']).dt.days

custom_freq = data.groupby('instant')['cnt'].count().reset_index()
custom_freq.columns = ['customer_id', 'frequency']

cus_mon = data.groupby('instant')['cnt'].sum().reset_index()
cus_mon.columns = ['customer_id', 'monetary']

cus_rec = data.groupby('instant')['days_since_last'].min().reset_index()
cus_rec.columns = ['customer_id', 'recency']

rfm_data = pd.merge(pd.merge(cus_rec, custom_freq, on='customer_id'), cus_mon, on='customer_id')

print("RFM Data:")
print(rfm_data.head()) 
print("Columns in rfm_data:", rfm_data.columns) 
st.title("Bike Rental Analysis Dashboard")
selected_year = st.selectbox('Select Year', data['year'].unique())

st.subheader(f'Total Rentals per Month in {selected_year}')
monthly_data = data[data['year'] == selected_year].groupby('month')['cnt'].sum().reset_index()
fig, ax = plt.subplots()
sns.lineplot(x='month', y='cnt', data=monthly_data, marker='o', ax=ax)
ax.set_xlabel('Month')
ax.set_ylabel('Total Rentals')
st.pyplot(fig)

st.subheader(f'Daily Orders in {selected_year}')
daily_data = data[data['year'] == selected_year].groupby('dteday')['cnt'].sum().reset_index()
fig, ax = plt.subplots(figsize=(12, 5))
sns.lineplot(x='dteday', y='cnt', data=daily_data, marker='o', ax=ax)
ax.set_xlabel('Date')
ax.set_ylabel('Total Rentals')
plt.xticks(rotation=45)
st.pyplot(fig)

st.subheader('RFM Analysis')

fig, ax = plt.subplots()
sns.histplot(rfm_data['recency'], bins=20, kde=True, ax=ax, color='skyblue')
ax.set_title('Distribution of Recency (Days)')
st.pyplot(fig)

fig, ax = plt.subplots()
sns.histplot(rfm_data['frequency'], bins=20, kde=True, ax=ax, color='orange')
ax.set_title('Distribution of Frequency')
st.pyplot(fig)

fig, ax = plt.subplots()
sns.histplot(rfm_data['monetary'], bins=20, kde=True, ax=ax, color='green')
ax.set_title('Distribution of Monetary Value')
st.pyplot(fig)

st.subheader('Summary Statistics for RFM Analysis')

summary_stats = rfm_data[['recency', 'frequency', 'monetary']].describe().transpose()

st.write("Summary Statistics:")
st.write(summary_stats)

if 'monetary' in rfm_data.columns:  
    mean_monetary = summary_stats.loc['monetary', 'mean']  
    formatted_monetary = format_currency(mean_monetary, 'AUD', locale='en_AU')
    summary_stats['Formatted Monetary'] = formatted_monetary  
else:
    summary_stats['Formatted Monetary'] = 'N/A' 
    st.warning("Column 'monetary' is missing from the RFM data.")

st.table(summary_stats)
