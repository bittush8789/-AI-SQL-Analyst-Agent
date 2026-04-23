# AI SQL Analyst Agent 🤖📊

An AI-powered analytics assistant that converts plain English questions into SQL queries, executes them on a local SQLite database, visualizes the results, and provides business insights.

## Features 🚀

- **NL to SQL**: Powered by Groq LLMs (Llama 3, Mixtral, Gemma 2).
- **Auto Schema Reader**: Automatically understands your database structure.
- **Safe SQL Validator**: Blocks destructive commands and fixes common mapping errors.
- **Dynamic Visualizations**: Auto-chooses the best Plotly charts (Line, Bar, Pie, etc.).
- **Business Insights**: AI-generated explanations of data results.
- **Follow-up Suggestions**: Smart suggestions for deeper analysis.
- **Export**: Download results as CSV.
- **Modular Architecture**: Clean, production-ready Python structure.

## Tech Stack 🛠️

- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (Vanilla)
- **Backend**: Python Flask
- **Database**: SQLite
- **AI/LLM**: Groq API
- **Libraries**: Pandas, Plotly, Faker, Python-dotenv

## Setup Instructions 📋

### 1. Prerequisites
- Python 3.8+
- Groq API Key (Get it from [console.groq.com](https://console.groq.com/))

### 2. Clone and Install
```bash
git clone <repository-url>
cd ai_sql_analyst
pip install -r requirements.txt
```

### 3. Configure Environment
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_api_key_here
DB_PATH=database/company.db
```

### 4. Seed the Database
Generate 500+ records of realistic Indian business data:
```bash
python database/seed_data.py
```

### 5. Run the App
```bash
python app.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.

## Example Prompts to Try 💡

- "Which city generated the highest revenue?"
- "Top 10 customers by total sales amount."
- "Show monthly sales trend for the last year."
- "Compare revenue between Delhi and Mumbai."
- "Which sales rep performed best in the North region?"
- "Show products with price greater than 5000."
- "Average order value by category."

## Project Structure 📂

- `agents/`: AI logic for SQL generation, validation, and insights.
- `database/`: SQLite database and seeding scripts.
- `static/`: Frontend assets (CSS, JS).
- `templates/`: HTML templates.
- `utils/`: Database and logging utilities.
- `exports/`: CSV exports and query history.

## Troubleshooting 🔧

- **Groq API Error**: Ensure your API key is correct and you have remaining quota.
- **Database Locked**: Close any other tools accessing `company.db`.
- **Missing Dependencies**: Run `pip install -r requirements.txt` again.

Built with ❤️ by Bittu Sharma
