import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="ILO Survey Analytics Dashboard", layout="wide")
st.title("📊 ILO Survey Analytics Dashboard")

# Securely load dataset
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    BASE_DIR,
    "API_ILO_country_YU (1).csv"
)

df = pd.read_csv(file_path)
@st.cache_data
def load_data():
    df = pd.read_csv(file_path)
    data = df.copy()
    data.drop_duplicates(inplace=True)
    data.columns = data.columns.astype(str).str.strip()
    data['Country Name'] = data['Country Name'].astype('string').str.strip()
    data['Country Code'] = data['Country Code'].astype('string').str.strip()
    year_cols = [col for col in data.columns if col.isdigit()]
    for col in year_cols:
        data[col] = pd.to_numeric(data[col], errors='coerce')
    data.dropna(subset=['Country Name', 'Country Code'], inplace=True)
    
    long_format = data.melt(
        id_vars=['Country Name', 'Country Code'],
        value_vars=year_cols,
        var_name='Year',
        value_name='Value'
    )
    long_format['Year'] = long_format['Year'].astype(int)
    return data, long_format, year_cols

try:
    data, long_df, year_columns = load_data()
    
    # Sidebar Selector
    st.sidebar.header("Dashboard Filters")
    all_countries = sorted(long_df['Country Name'].unique())
    selected_countries = st.sidebar.multiselect(
        "Select Countries to Compare",
        options=all_countries,
        default=['Bangladesh', 'India', 'Pakistan', 'Nepal']
    )
    
    # Filtering dataset
    if selected_countries:
        filtered_df = long_df[long_df['Country Name'].isin(selected_countries)]
        
        # Plotly Trend Chart
        fig = px.line(
            filtered_df,
            x='Year',
            y='Value',
            color='Country Name',
            markers=True,
            title='Dynamic Country-wise Trend Analysis'
        )
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Please select at least one country in the sidebar to view trends.")
except Exception as e:
    st.error(f"Error loading dataset: {e}")
