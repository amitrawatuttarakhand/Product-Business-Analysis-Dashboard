import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from groq import Client

load_dotenv()

st.set_page_config(
    page_title="Product Analysis AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

STYLE = """
<style>
body {
    background: linear-gradient(135deg, #f4f7ff 0%, #ffffff 100%);
}
.report-card {
    background: #ffffff;
    border-radius: 24px;
    padding: 2rem;
    box-shadow: 0 20px 60px rgba(15, 23, 42, 0.08);
    border: 1px solid rgba(203, 213, 225, 0.45);
}
.small-info {
    color: #475569;
    font-size: 0.95rem;
}
</style>
"""

st.markdown(STYLE, unsafe_allow_html=True)

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    st.sidebar.error("Please add GROQ_API_KEY to your .env file before using the app.")
    client = None
else:
    client = Client(api_key=API_KEY)

with st.sidebar:
    st.header("Product Analysis AI")
    st.write("Generate an actionable product analysis report for founders and business teams.")
    model = st.selectbox(
        "Model",
        options=[
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.6-27b",
            "compound-beta-mini",
        ],
        index=0,
        help="Select a GROQ-compatible model.",
    )
    tone = st.selectbox(
        "Report tone",
        options=["Professional", "Concise", "Strategic", "Investor-friendly"],
        index=0,
    )
    industry = st.text_input("Industry or category", "Consumer tech", help="Optional industry context for the report.")
    audience = st.text_input("Target customer profile", "Startup founders and early adopters")
    st.caption("Built with Streamlit, GROQ, and dotenv.")

st.title("📈 Product Analysis Report Generator")
st.write("Enter your product details and generate a clean, structured business analysis report.")

with st.container():
    st.markdown("""
    <div class='report-card'>
        <h3>How it works</h3>
        <p class='small-info'>Fill in the product name, choose a tone, and optionally add industry or audience details. Then click Generate to get a complete analysis with market demand, marketing strategy, technology feasibility, business model, and launch guidance.</p>
    </div>
    """, unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])
with col1:
    product_name = st.text_input("Product name", placeholder="Enter your product or idea name here")
    extra_notes = st.text_area(
        "Additional context",
        value="",
        height=120,
        help="Add any extra details that should be included in the report.",
    )

with col2:
    st.write("## Quick tips")
    st.write("- Use a clear product name")
    st.write("- Provide a concise target audience")
    st.write("- Add context for what problem your product solves")
    st.write("- The more details, the better the output")

if st.button("Generate report", type="primary"):
    if not product_name.strip():
        st.warning("Please enter a product name to generate the report.")
    elif not client:
        st.error("OpenAI client unavailable. Check your API key in the .env file.")
    else:
        with st.spinner("Creating your product analysis report..."):
            current_date = datetime.now().strftime("%B %d, %Y")
            system_prompt = (
                "You are a senior product and business analyst. "
                "Write a practical, structured product analysis report for founders and business teams."
            )
            user_prompt = f"""
Write a detailed product analysis report for: {product_name}
Current date: {current_date}
Industry: {industry}
Target audience: {audience}
Tone: {tone}

Cover the following in one flowing, well-organized report (use markdown headings and bullet points where helpful):
- Market demand and ideal customer profile.
- Marketing strategies to reach the widest possible audience (at least 5 points).
- Technology and manufacturing feasibility / key requirements (at least 5 points).
- Business model: scalability and revenue streams (at least 5 points).
- A concise business plan, goals, and launch timeline.

Keep it insightful and actionable.
"""
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.8,
                )
                report = response.choices[0].message.content
                st.markdown("---")
                st.success("Report generated successfully!")
                st.markdown(report)
            except Exception as exc:
                st.error(f"Failed to generate report: {exc}")

elif product_name.strip():
    st.info("Click Generate report to see the product analysis output.")

st.markdown("---")
st.write("Need help? Add more product detail or refine the target audience for a stronger, more focused report.")
