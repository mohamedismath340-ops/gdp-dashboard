import streamlit as st
import requests

st.title("Cricket Live Score App")

API_KEY = "95b1bdc1-581d-4c00-88f7-86af5b4e3e1d"
url = f"https://api.cricapi.com/v1/currentMatches?apikey={API_KEY}&offset=0"

try:
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        
        if data.get("status") == "success":
            matches = data.get("data", [])
            
            if matches:
                for match in matches:
                    st.subheader(match.get("name", "Match"))
                    st.write(f"**Status:** {match.get('status', 'N/A')}")
                    
                    scores = match.get("score", [])
                    for s in scores:
                        st.write(f"- {s.get('inning')}: **{s.get('r')}/{s.get('w')}** ({s.get('o')} overs)")
                    st.divider()
            else:
                st.info("இப்போதைக்கு லைவ் மேட்ச் எதுவும் இல்லை.")
        else:
            st.error(f"API Error: {data.get('reason', 'ஏதோ தவறு நடந்துள்ளது')}")
    else:
        st.error(f"Error fetching data: {response.status_code}")
except Exception as e:
    st.error(f"Error: {e}")
    
