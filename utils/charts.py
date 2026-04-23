import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def generate_chart(df, query_type="auto"):
    if df.empty:
        return None

    cols = df.columns
    
    # Filter out 'id' columns from numeric selection
    all_numeric = df.select_dtypes(include=['number']).columns.tolist()
    numeric_cols = [c for c in all_numeric if 'id' not in c.lower()]
    
    # If only 'id' columns exist, use the first one as a last resort
    if not numeric_cols and all_numeric:
        numeric_cols = [all_numeric[0]]
        
    categorical_cols = df.select_dtypes(exclude=['number']).columns.tolist()
    date_cols = [col for col in cols if 'date' in col.lower() or 'month' in col.lower() or 'year' in col.lower()]

    # If no numeric columns to plot, return None
    if not numeric_cols:
        return None

    # Priority Metric (Look for amount, quantity, price)
    priority_metrics = ['amount', 'revenue', 'quantity', 'price', 'salary', 'refund_amount']
    main_metric = numeric_cols[0]
    for m in priority_metrics:
        for nc in numeric_cols:
            if m in nc.lower():
                main_metric = nc
                break

    # Time series (Line Chart)
    if date_cols:
        # Sort by date for proper line rendering
        df_plot = df.sort_values(by=date_cols[0])
        fig = px.line(df_plot, x=date_cols[0], y=main_metric, title=f"{main_metric} Trend over Time")
        fig.update_layout(template="plotly_dark", hovermode="x unified")
        return fig

    # Categorical comparison (Bar Chart)
    if categorical_cols:
        # If too many categories, limit to top 15
        df_plot = df.sort_values(by=main_metric, ascending=False).head(15)
            
        fig = px.bar(df_plot, x=categorical_cols[0], y=main_metric, 
                     title=f"{main_metric} by {categorical_cols[0]}",
                     color=main_metric,
                     color_continuous_scale='Viridis')
        fig.update_layout(template="plotly_dark")
        return fig

    # Distribution / Proportion (Pie Chart)
    if len(df) <= 10:
        fig = px.pie(df, values=main_metric, names=cols[0], title=f"Distribution of {main_metric}")
        fig.update_layout(template="plotly_dark")
        return fig

    return None

    return None
