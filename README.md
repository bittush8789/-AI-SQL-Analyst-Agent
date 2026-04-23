# AI SQL Analyst Agent 📊

An enterprise-grade AI-powered business intelligence assistant that converts natural language questions into SQL, executes them safely against a SQLite database, and provides interactive visualizations and business insights using the Groq API.

## 🚀 Features

- **Natural Language to SQL**: Powered by Groq LLMs (Llama 3, Mixtral, Gemma).
- **Safe Execution**: Built-in SQL validator blocks destructive commands (DROP, DELETE, etc.).
- **Auto-Correction**: Automatically attempts to fix SQL syntax errors using AI.
- **Realistic Data**: Includes a comprehensive seeding script generating 50,000+ records with seasonal trends (Diwali spikes, regional patterns).
- **Interactive Dashboards**: Dynamic charts powered by Plotly.
- **Business Insights**: AI-generated summaries explaining the "why" behind the data.
- **Follow-up Intelligence**: Suggests the next logical questions for your analysis.
- **Data Export**: Export any analysis to CSV or Excel.

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python 3.9+
- **Database**: SQLite
- **LLM API**: Groq (Fastest inference engine)
- **Visualization**: Plotly
- **Data Generation**: Faker

## 📂 Project Structure

```text
ai_sql_analyst/
│── app.py                 # Main Streamlit Application
│── requirements.txt       # Dependencies
│── .env                   # Configuration (API Keys)
│── README.md              # Documentation
│
├── database/
│   ├── company.db         # SQLite Database (Auto-generated)
│   ├── schema.sql         # SQL Schema Definitions
│   └── seed_data.py       # Realistic Data Generator
│
├── agents/
│   ├── groq_client.py     # Groq API Wrapper
│   ├── nl_to_sql.py       # Text-to-SQL logic
│   ├── sql_validator.py   # Security Layer
│   ├── sql_executor.py    # Query execution & fix logic
│   ├── insights.py        # Business logic analyst
│   └── suggestions.py     # Follow-up question generator
│
├── utils/
│   ├── db.py              # Database helpers
│   ├── charts.py          # Plotly logic
│   ├── logger.py          # App logging
│   └── helpers.py         # Formatting & Exports
│
└── prompts/               # Prompt templates for LLM
    ├── sql_prompt.txt
    ├── insights_prompt.txt
    └── suggest_prompt.txt
```

## ⚙️ Setup & Installation

### 1. Clone the repository
Navigate to the project directory:
```bash
cd ai_sql_analyst
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
Create a `.env` file in the root directory and add your Groq API Key:
```env
GROQ_API_KEY=gsk_your_actual_key_here
```
*Get your free key at [console.groq.com](https://console.groq.com/)*

### 4. Initialize & Seed Database
Run the seeding script to create the database and generate 50,000+ realistic records:
```bash
python database/seed_data.py
```

### 5. Run the Application
```bash
streamlit run app.py
```

## 💡 Example Questions to Try

- "Show top 10 customers by revenue this year"
- "Monthly sales trend for the last 24 months"
- "Which region has the highest refund rate?"
- "Top 5 products by profit margin in Electronics"
- "Compare Delhi vs Mumbai revenue for 2023"
- "Who are the top performing sales reps in the North?"

## 🔐 Security
The application includes a SQL Validation layer that strictly permits only `SELECT` and `WITH` statements. Any attempt to modify or delete data via the natural language interface will be blocked.

## 📝 Troubleshooting
- **API Errors**: Ensure your Groq API key is valid and has not reached rate limits.
- **Database Missing**: Ensure you ran `python database/seed_data.py` before starting the app.
- **Port Conflict**: If port 8501 is busy, use `streamlit run app.py --server.port 8502`.
