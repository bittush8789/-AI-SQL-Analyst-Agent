import os
import json
import pandas as pd
import plotly.express as px
import plotly.utils
from flask import Flask, render_template, request, jsonify, send_from_directory
from dotenv import load_dotenv

from agents.nl_to_sql import NLToSQLAgent
from agents.sql_executor import SQLExecutor
from agents.insights import InsightsAgent
from agents.suggestions import SuggestionsAgent
from utils.logger import setup_logger

load_dotenv()

app = Flask(__name__)
logger = setup_logger('app')

# Initialize Agents
nl_to_sql_agent = NLToSQLAgent()
sql_executor = SQLExecutor()
insights_agent = InsightsAgent()
suggestions_agent = SuggestionsAgent()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    user_question = data.get('question')
    selected_model = 'llama-3.3-70b-versatile'
    
    if not user_question:
        return jsonify({'error': 'No question provided'}), 400
    
    logger.info(f"User Question: {user_question} | Model: {selected_model}")
    
    try:
        # Re-initialize agents with selected model if needed, 
        # or just pass it to the methods. 
        # For simplicity, we'll re-init or use a factory.
        nl_agent = NLToSQLAgent(model=selected_model)
        exec_agent = SQLExecutor()
        ins_agent = InsightsAgent(model=selected_model) # Use same model for insights
        sug_agent = SuggestionsAgent(model=selected_model) # Use same model for suggestions
        
        # 1. NL to SQL
        sql_query = nl_agent.generate_sql(user_question)
        logger.info(f"Generated SQL: {sql_query}")
        
        # 2. Execute SQL
        df, fixed_sql = sql_executor.run_query(sql_query)
        logger.info(f"Executed SQL: {fixed_sql}")
        
        # 3. Generate Visualization
        chart_json = create_visualization(df, user_question)
        
        # 4. Generate Insights
        data_summary = df.head(10).to_string()
        insights = ins_agent.generate_insights(user_question, fixed_sql, data_summary)
        
        # 5. Get Suggestions
        suggestions = sug_agent.get_follow_up_questions(user_question, fixed_sql)
        
        # 6. Save to history (optional enhancement)
        save_query_history(user_question, fixed_sql)
        
        return jsonify({
            'sql': fixed_sql,
            'table_data': df.to_dict(orient='records'),
            'chart': chart_json,
            'insights': insights,
            'suggestions': suggestions
        })
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({'error': str(e)}), 500

def create_visualization(df, question):
    """Automatically selects and creates a Plotly chart based on data and question."""
    if df.empty:
        return None
        
    # Determine chart type
    cols = df.columns.tolist()
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    date_cols = [c for c in cols if 'date' in c.lower() or 'month' in c.lower() or 'year' in c.lower()]
    
    fig = None
    
    # Logic for auto-choosing chart
    if len(df) == 1 and len(numeric_cols) >= 1:
        # Single KPI card style (represented as a bar or indicator if possible)
        fig = px.bar(df, y=numeric_cols[0], title="KPI Value")
    elif date_cols and numeric_cols:
        # Time series / Trend
        fig = px.line(df, x=date_cols[0], y=numeric_cols[0], title="Trend Analysis", markers=True)
    elif len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
        # Comparison
        if 'city' in categorical_cols or 'region' in categorical_cols or 'category' in categorical_cols:
            fig = px.bar(df, x=categorical_cols[0], y=numeric_cols[0], color=categorical_cols[0], 
                         title=f"Comparison by {categorical_cols[0]}", text_auto='.2s')
        else:
            fig = px.bar(df, x=categorical_cols[0], y=numeric_cols[0], title="Comparison")
    elif len(numeric_cols) >= 2:
        # Scatter or Correlation
        fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], title="Relationship Analysis")
    
    if fig:
        # Apply professional theme
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Inter, sans-serif", size=12),
            margin=dict(l=20, r=20, t=40, b=20)
        )
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    return None

def save_query_history(question, sql):
    history_file = 'exports/history.json'
    if not os.path.exists('exports'):
        os.makedirs('exports')
    
    history = []
    if os.path.exists(history_file):
        with open(history_file, 'r') as f:
            try:
                history = json.load(f)
            except:
                history = []
                
    history.append({'question': question, 'sql': sql, 'timestamp': pd.Timestamp.now().isoformat()})
    
    with open(history_file, 'w') as f:
        json.dump(history[-50:], f, indent=4) # Keep last 50

@app.route('/download/csv', methods=['POST'])
def download_csv():
    data = request.json.get('data')
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    df = pd.DataFrame(data)
    if not os.path.exists('exports'):
        os.makedirs('exports')
        
    filepath = 'exports/query_result.csv'
    df.to_csv(filepath, index=False)
    return send_from_directory('exports', 'query_result.csv', as_attachment=True)

if __name__ == '__main__':
    # Ensure database exists and is seeded
    if not os.path.exists('database/company.db'):
        logger.info("Database not found. Seeding initial data...")
        from database.seed_data import seed_database
        seed_database()
        
    app.run(debug=True, port=5000)
