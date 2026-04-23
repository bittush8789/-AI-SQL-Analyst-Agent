import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from agents.groq_client import GroqClient
from agents.nl_to_sql import NLToSQL
from agents.sql_executor import SQLExecutor
from agents.insights import InsightsAgent
from agents.suggestions import SuggestionsAgent
from utils.db import get_schema_info
from utils.charts import generate_chart
from utils.helpers import save_to_csv, save_to_excel
from utils.logger import logger

# Page Config
st.set_page_config(
    page_title="AI SQL Analyst Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
    }
    .stTextArea>div>div>textarea {
        background-color: #262730;
        color: #ffffff;
    }
    .sql-code {
        background-color: #1e1e1e;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #0078d4;
        font-family: 'Courier New', Courier, monospace;
    }
    .insight-card {
        background-color: #161b22;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #30363d;
        margin-top: 20px;
    }
    .suggestion-btn {
        margin: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# Session State Initialization
if 'query_history' not in st.session_state:
    st.session_state.query_history = []
if 'last_results' not in st.session_state:
    st.session_state.last_results = None

# Sidebar
with st.sidebar:
    st.title("⚙️ Configuration")
    
    model_name = st.selectbox(
        "Choose Groq Model",
        ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768", "gemma2-9b-it"],
        index=0
    )
    
    st.divider()
    
    st.subheader("📚 Database Schema")
    with st.expander("View Tables & Columns"):
        schema_info = get_schema_info()
        st.text(schema_info)
        
    st.divider()
    
    st.subheader("💡 Example Questions")
    examples = [
        "Show top 10 customers by revenue",
        "Revenue by city this year",
        "Monthly sales trend last 12 months",
        "Refund reasons summary",
        "Top sales reps by region",
        "Which category dropped sales last quarter",
        "Compare Delhi vs Mumbai revenue",
        "Average order value by city",
        "Show unpaid orders",
        "Highest margin products"
    ]
    for ex in examples:
        if st.button(ex, key=ex):
            st.session_state.current_question = ex
            st.rerun()

    st.divider()
    
    if st.button("🗑️ Clear History"):
        st.session_state.query_history = []
        st.success("History cleared!")

# Main UI
st.title("📊 AI SQL Analyst Agent")
st.markdown("---")

# Initialize Agents
groq_client = GroqClient(model=model_name)
nl_to_sql_agent = NLToSQL(groq_client)
sql_executor = SQLExecutor(groq_client)
insights_agent = InsightsAgent(groq_client)
suggestions_agent = SuggestionsAgent(groq_client)

# Question Input
if 'current_question' not in st.session_state:
    st.session_state.current_question = ""

user_question = st.text_area(
    "Ask your business question in plain English:",
    value=st.session_state.current_question,
    placeholder="e.g., What was our total revenue in North region last month?",
    height=100
)

col1, col2 = st.columns([1, 4])
with col1:
    generate_btn = st.button("🚀 Run Analysis")

if generate_btn and user_question:
    with st.spinner("🤖 AI is thinking... generating SQL..."):
        # 1. Generate SQL
        generated_sql = nl_to_sql_agent.generate_sql(user_question)
        
        if generated_sql:
            # 2. Execute SQL
            with st.spinner("💾 Executing query and analyzing data..."):
                df, error, final_sql = sql_executor.execute(generated_sql, user_question)
                
                if error:
                    st.error(f"Execution Error: {error}")
                    st.code(final_sql, language="sql")
                else:
                    st.session_state.last_results = {
                        'question': user_question,
                        'sql': final_sql,
                        'df': df
                    }
                    st.session_state.query_history.append(user_question)
                    
                    # 3. Success! Display Results
                    st.success("Analysis Complete!")
        else:
            st.error("Could not generate a valid SQL query. Please try rephrasing.")

# Display Results if available
if st.session_state.last_results:
    res = st.session_state.last_results
    
    # Tabs for different views
    tab_insights, tab_data, tab_sql = st.tabs(["💡 Insights & Visualization", "📋 Data Table", "🔍 SQL Query"])
    
    with tab_sql:
        st.markdown("### Generated SQL Query")
        st.code(res['sql'], language="sql")
        
    with tab_data:
        st.markdown("### Results Table")
        st.dataframe(res['df'], use_container_width=True)
        
        # Export buttons
        ecol1, ecol2, ecol3 = st.columns(3)
        with ecol1:
            csv_path = save_to_csv(res['df'], res['question'])
            with open(csv_path, 'rb') as f:
                st.download_button("📥 Download CSV", f, file_name=os.path.basename(csv_path))
        with ecol2:
            xlsx_path = save_to_excel(res['df'], res['question'])
            with open(xlsx_path, 'rb') as f:
                st.download_button("📥 Download Excel", f, file_name=os.path.basename(xlsx_path))
    
    with tab_insights:
        # Chart
        st.markdown("### Visual Representation")
        fig = generate_chart(res['df'])
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No visualization available for this data type.")
            
        # Insights
        st.markdown("### AI Business Insights")
        with st.spinner("Generating insights..."):
            insights = insights_agent.generate_insights(res['question'], res['sql'], res['df'])
            st.markdown(f'<div class="insight-card">{insights}</div>', unsafe_allow_html=True)
            
        # Follow-up suggestions
        st.markdown("---")
        st.subheader("❓ Suggested Follow-up Questions")
        suggestions = suggestions_agent.generate_suggestions(res['question'], insights)
        
        scol1, scol2 = st.columns(2)
        for i, sugg in enumerate(suggestions):
            col = scol1 if i % 2 == 0 else scol2
            if col.button(sugg, key=f"sugg_{i}"):
                st.session_state.current_question = sugg
                st.rerun()

# Footer
st.markdown("---")
st.markdown("<center>Built with ❤️ by AI SQL Analyst Agent Team</center>", unsafe_allow_html=True)
