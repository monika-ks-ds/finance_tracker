import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from database import (
    get_category_totals, get_monthly_totals,
    get_monthly_category_breakdown, get_all_transactions,
    get_day_of_week_totals, get_weekly_totals
)

COLORS = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]

def pie_chart(user_id, theme):
    data = get_category_totals(user_id)
    if not data:
        return None
    labels = [d[0] for d in data]
    values = [d[1] for d in data]
    fig = px.pie(
        names=labels, values=values,
        title="💰 Spending by Category",
        color_discrete_sequence=COLORS,
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18,
        showlegend=True
    )
    return fig

def line_chart(user_id, theme):
    data = get_monthly_totals(user_id)
    if not data:
        return None
    months = [d[0] for d in data]
    totals = [d[1] for d in data]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=months, y=totals,
        mode='lines+markers',
        line=dict(color='#FF6B6B', width=3),
        marker=dict(size=10, color='#FF6B6B', line=dict(width=2, color='white')),
        fill='tozeroy',
        fillcolor='rgba(255,107,107,0.15)',
        name='Monthly Spending'
    ))
    fig.update_layout(
        title="📈 Monthly Spending Trend",
        xaxis_title="Month",
        yaxis_title="Amount (₹)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
    )
    return fig

def stacked_bar_chart(user_id, theme):
    data = get_monthly_category_breakdown(user_id)
    if not data:
        return None
    df = pd.DataFrame(data, columns=['Month', 'Category', 'Amount'])
    fig = px.bar(
        df, x='Month', y='Amount', color='Category',
        title="📊 Monthly Spending by Category",
        color_discrete_sequence=COLORS,
        barmode='stack'
    )
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
    )
    return fig

def bar_chart(user_id, theme):
    data = get_category_totals(user_id)
    if not data:
        return None
    categories = [d[0] for d in data]
    amounts = [d[1] for d in data]
    fig = go.Figure(go.Bar(
        x=amounts, y=categories,
        orientation='h',
        marker=dict(
            color=amounts,
            colorscale='RdYlGn_r',
            showscale=True
        )
    ))
    fig.update_layout(
        title="📊 Category-wise Spending (Horizontal)",
        xaxis_title="Amount (₹)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18,
        yaxis=dict(showgrid=False),
        xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
    )
    return fig

def scatter_chart(user_id, theme):
    data = get_all_transactions(user_id)
    if not data:
        return None
    df = pd.DataFrame(data, columns=['Date', 'Description', 'Amount', 'Category'])
    fig = px.scatter(
        df, x='Date', y='Amount',
        color='Category', size='Amount',
        hover_data=['Description'],
        title="🔵 Transaction Scatter Plot",
        color_discrete_sequence=COLORS
    )
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
    )
    return fig

def heatmap_chart(user_id, theme):
    data = get_day_of_week_totals(user_id)
    if not data:
        return None

    days_map = {
        '0': 'Sunday', '1': 'Monday', '2': 'Tuesday',
        '3': 'Wednesday', '4': 'Thursday', '5': 'Friday', '6': 'Saturday'
    }
    day_labels = []
    amounts = []
    for dow, amt in data:
        day_labels.append(days_map.get(str(dow), 'Unknown'))
        amounts.append(amt)

    fig = go.Figure(go.Bar(
        x=day_labels,
        y=amounts,
        marker=dict(
            color=amounts,
            colorscale='Reds',
            showscale=True
        )
    ))
    fig.update_layout(
        title="🔥 Spending Heatmap by Day of Week",
        xaxis_title="Day",
        yaxis_title="Total Spent (₹)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18
    )
    return fig

def compare_users_chart(user1_id, user2_id, user1_name, user2_name, theme):
    data1 = dict(get_category_totals(user1_id))
    data2 = dict(get_category_totals(user2_id))
    categories = list(set(list(data1.keys()) + list(data2.keys())))

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name=user1_name,
        x=categories,
        y=[data1.get(cat, 0) for cat in categories],
        marker_color='#FF6B6B'
    ))
    fig.add_trace(go.Bar(
        name=user2_name,
        x=categories,
        y=[data2.get(cat, 0) for cat in categories],
        marker_color='#4ECDC4'
    ))
    fig.update_layout(
        barmode='group',
        title=f"👥 {user1_name} vs {user2_name} — Category Comparison",
        xaxis_title="Category",
        yaxis_title="Amount (₹)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18
    )
    return fig

def weekly_trend_chart(user_id, theme):
    data = get_weekly_totals(user_id)
    if not data:
        return None
    labels = [f"{d[1]}-W{d[0]}" for d in data]
    amounts = [d[2] for d in data]
    fig = go.Figure(go.Scatter(
        x=labels, y=amounts,
        mode='lines+markers',
        line=dict(color='#4ECDC4', width=2, dash='dot'),
        marker=dict(size=8, color='#4ECDC4'),
        fill='tozeroy',
        fillcolor='rgba(78,205,196,0.15)'
    ))
    fig.update_layout(
        title="📅 Weekly Spending Trend",
        xaxis_title="Week",
        yaxis_title="Amount (₹)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white' if theme == 'dark' else '#1a1a2e',
        title_font_size=18
    )
    return fig
