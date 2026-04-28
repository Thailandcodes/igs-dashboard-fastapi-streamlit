import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import nh3

st.title("IGS Dashboard: California Census Tracts")
st.markdown("Visualize social and economic indicators for low and high income neighborhoods.")

@st.cache_data
def login_to_api(username, password):
    try:
        response = requests.post(
            "http://127.0.0.1:8000/token",
            data={"username": username, "password": password}
        )
        response.raise_for_status()
        return response.json()["access_token"]
    except requests.RequestException as e:
        st.error(f"Login failed: {e}")
        return None

@st.cache_data
def fetch_api_data(token):
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get("http://127.0.0.1:8000/tracts/", headers=headers)
        response.raise_for_status()

        data = response.json()
        for item in data:
            item["census_tract"] = nh3.clean(str(item["census_tract"]))

        return pd.DataFrame(data)
    except requests.RequestException as e:
        st.error(f"API error: {e}")
        return None

st.sidebar.header("Login")
username = st.sidebar.text_input("Username")
password = st.sidebar.text_input("Password", type="password")

if st.sidebar.button("Login"):
    token = login_to_api(username, password)

    if token:
        st.session_state.token = token
        st.success("Login successful!")
    else:
        st.stop()

if "token" not in st.session_state:
    st.warning("Please log in to access the dashboard.")
    st.stop()

df = fetch_api_data(st.session_state.token)

if df is None or df.empty:
    st.error("No data available.")
    st.stop()

tract_list = sorted(list(df["census_tract"]))

st.sidebar.header("Filters")
selected_tract = st.sidebar.selectbox("Select Census Tract", ["All"] + tract_list)
min_inclusion = st.sidebar.slider("Minimum Inclusion Score", 0, 100, 0)

filtered_df = df[df["inclusion_score"] >= min_inclusion]

if selected_tract != "All":
    filtered_df = filtered_df[filtered_df["census_tract"] == selected_tract]

low_income_tracts = [
    "06037102107",
    "06065045117",
    "06059099251",
    "06001400300",
    "06073008339"
]

df["income_group"] = [
    "Low Income" if tract in low_income_tracts else "High Income"
    for tract in df["census_tract"]
]

avg_scores = df.groupby("income_group")[[
    "inclusion_score",
    "growth_score",
    "economy_score",
    "community_score"
]].mean().reset_index()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Census Tract Data")
    st.dataframe(filtered_df)

with col2:
    st.subheader("Inclusion vs Growth")
    fig = px.scatter(
        filtered_df,
        x="inclusion_score",
        y="growth_score",
        color="census_tract",
        title="Inclusion Score vs Growth Score"
    )
    st.plotly_chart(fig)

st.subheader("Average Scores by Income Group")
bar_fig = px.bar(
    avg_scores,
    x="income_group",
    y=["inclusion_score", "growth_score", "economy_score", "community_score"],
    barmode="group",
    title="Average IGS Scores: Low Income vs High Income Tracts"
)
st.plotly_chart(bar_fig)

st.info("Ethics Notice: This dashboard uses aggregated data to protect privacy. Results should be interpreted carefully because socioeconomic datasets may contain bias.")