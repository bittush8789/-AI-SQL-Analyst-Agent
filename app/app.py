import os
import json
import time
import pandas as pd
import plotly.express as px
import plotly.utils
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from dotenv import load_dotenv

from agents.nl_to_sql import NLToSQLAgent
from agents.sql_executor import SQLExecutor
from agents.insights import InsightsAgent
from agents.suggestions import SuggestionsAgent
from utils.logger import setup_logger

load_dotenv()

# App Initialization
app = Flask(__name__)
logger = setup_logger('app')

# 1. Caching Configuration (Redis for Production)
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
cache_config = {
    "CACHE_TYPE": "RedisCache" if os.getenv('ENV') == 'production' else "SimpleCache",
    "CACHE_REDIS_URL": REDIS_URL,
    "CACHE_DEFAULT_TIMEOUT": 300
}
cache = Cache(app, config=cache_config)

# 2. Rate Limiting (Redis for Production)
limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri=REDIS_URL if os.getenv('ENV') == 'production' else "memory://",
    default_limits=["200 per day", "50 per hour"]
)

# 3. Prometheus Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP Requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('http_request_latency_seconds', 'HTTP Request Latency', ['endpoint'])
LLM_TOKEN_USAGE = Counter('llm_token_usage_total', 'Total LLM Tokens Used', ['model', 'agent'])

# 4. Agent Initialization (Factory logic)
def get_agents(model='llama-3.3-70b-versatile'):
    return {
        "nl_agent": NLToSQLAgent(model=model),
        "exec_agent": SQLExecutor(),
        "ins_agent": InsightsAgent(model=model),
        "sug_agent": SuggestionsAgent(model=model)
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
@limiter.limit("10 per minute")
def analyze():
    start_time = time.time()
    data = request.json
    user_question = data.get('question')
    selected_model = os.getenv('LLM_MODEL', 'llama-3.3-70b-versatile')
    
    if not user_question:
        REQUEST_COUNT.labels(method='POST', endpoint='/analyze', status=400).inc()
        return jsonify({'error': 'No question provided'}), 400
    
    # Try fetching from cache
    cache_key = f"query_{user_question}_{selected_model}"
    cached_result = cache.get(cache_key)
    if cached_result:
        logger.info(f"Cache Hit: {user_question}")
        return jsonify(cached_result)

    logger.info(f"Analyzing: {user_question} | Model: {selected_model}")
    
    try:
        agents = get_agents(model=selected_model)
        
        # 1. NL to SQL
        sql_query = agents['nl_agent'].generate_sql(user_question)
        
        # 2. Execute SQL
        df, fixed_sql = agents['exec_agent'].run_query(sql_query)
        
        # 3. Generate Visualization
        chart_json = create_visualization(df, user_question)
        
        # 4. Generate Insights
        data_summary = df.head(10).to_string()
        insights = agents['ins_agent'].generate_insights(user_question, fixed_sql, data_summary)
        
        # 5. Get Suggestions
        suggestions = agents['sug_agent'].get_follow_up_questions(user_question, fixed_sql)
        
        result = {
            'sql': fixed_sql,
            'table_data': df.to_dict(orient='records'),
            'chart': chart_json,
            'insights': insights,
            'suggestions': suggestions
        }
        
        # Cache for 1 hour
        cache.set(cache_key, result, timeout=3600)
        
        latency = time.time() - start_time
        REQUEST_LATENCY.labels(endpoint='/analyze').observe(latency)
        REQUEST_COUNT.labels(method='POST', endpoint='/analyze', status=200).inc()
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        REQUEST_COUNT.labels(method='POST', endpoint='/analyze', status=500).inc()
        return jsonify({'error': str(e)}), 500

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'timestamp': time.time()}), 200

def create_visualization(df, question):
    if df.empty: return None
    cols = df.columns.tolist()
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    date_cols = [c for c in cols if 'date' in c.lower() or 'month' in c.lower()]
    
    fig = None
    if date_cols and numeric_cols:
        fig = px.line(df, x=date_cols[0], y=numeric_cols[0], title="Trend Analysis", markers=True)
    elif len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
        fig = px.bar(df, x=categorical_cols[0], y=numeric_cols[0], color=categorical_cols[0], text_auto='.2s')
    elif len(numeric_cols) >= 1:
        fig = px.pie(df, values=numeric_cols[0], names=categorical_cols[0] if categorical_cols else None)
    
    if fig:
        fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    return None

@app.route('/download/csv', methods=['POST'])
def download_csv():
    data = request.json.get('data')
    if not data: return jsonify({'error': 'No data'}), 400
    df = pd.DataFrame(data)
    if not os.path.exists('exports'): os.makedirs('exports')
    filepath = 'exports/query_result.csv'
    df.to_csv(filepath, index=False)
    return send_from_directory('exports', 'query_result.csv', as_attachment=True)

if __name__ == '__main__':
    app.run(debug=(os.getenv('ENV') != 'production'), host='0.0.0.0', port=5000)
