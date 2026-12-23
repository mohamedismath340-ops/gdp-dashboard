import streamlit as st
import requests

st.title("🏏 Cricket Live Score App")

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
                    with st.container(border=True):
                        st.subheader(match.get("name", "Match"))

                        status = match.get("status", "N/A")
                        if "won" in status.lower():
                            st.success(f"**Status:** {status}")
                        else:
                            st.info(f"**Status:** {status}")

                        scores = match.get("score", [])
                        if scores:
                            col1, col2 = st.columns(2)
                            for i, s in enumerate(scores):
                                with col1 if i % 2 == 0 else col2:
                                    st.metric(
                                        label=s.get("inning"),
                                        value=f"{s.get('r')}/{s.get('w')}",
                                        delta=f"{s.get('o')} overs",
                                    )
            else:
                st.info("இப்போதைக்கு லைவ் மேட்ச் எதுவும் இல்லை.")
        else:
            st.error(f"API Error: {data.get('reason', 'ஏதோ தவறு நடந்துள்ளது')}")
    else:
        st.error(f"Error fetching data: {response.status_code}")
except Exception as e:
    st.error(f"Error: {e}")
    
