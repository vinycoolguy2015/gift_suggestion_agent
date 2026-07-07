import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from gift_idea_agent.crew import GiftIdeaCrew

st.set_page_config(page_title="Gift Idea Agent", page_icon="🎁", layout="wide")

st.title("🎁 Gift Recommendation Agent for Kids")
st.markdown("Find the perfect gift by searching across Amazon, Flipkart, FirstCry, Myntra, Hamleys, ToysRUs & Crossword")

st.divider()

col1, col2 = st.columns(2)

with col1:
    age = st.number_input("Child's Age (years)", min_value=1, max_value=16, value=5)
    gender = st.selectbox("Gender", ["Boy", "Girl"])

with col2:
    budget = st.number_input("Budget (₹ INR)", min_value=100, max_value=50000, value=1000, step=100)
    interests = st.text_input("Interests", placeholder="e.g. dinosaurs, art, STEM, sports, reading")

st.divider()

if st.button("🔍 Find Gift Ideas", type="primary", use_container_width=True):
    if not interests:
        st.error("Please enter the child's interests.")
    else:
        inputs = {
            "age": str(age),
            "gender": gender.lower(),
            "budget": str(budget),
            "interests": interests,
        }

        with st.status("🔍 Searching for gifts...", expanded=True) as status:
            st.write(f"Looking for gifts for a **{age} year old {gender.lower()}**")
            st.write(f"Interests: **{interests}**")
            st.write(f"Budget: **₹{budget}**")
            st.write("Searching Amazon, Flipkart, FirstCry, Myntra, Hamleys, ToysRUs, Crossword...")

            crew = GiftIdeaCrew()
            result = crew.crew().kickoff(inputs=inputs)

            status.update(label="✅ Recommendations ready!", state="complete", expanded=False)

        st.divider()
        st.markdown("## 🎁 Recommendations")
        st.markdown(str(result))
