import streamlit as st
import requests

st.title("Cricket Live Score App")

url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/recent"

headers = {
    "X-RapidAPI-Key": "d3b5ddd7eamshc7bb753a16a9f65p1d8ea4jsn6f39204710c1",
    "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com",
}

try:
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        st.write(data)
    else:
        st.error(f"Error fetching data: {response.status_code}")
except Exception as e:
    st.error(f"Something went wrong: {e}")
    
