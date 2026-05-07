import streamlit as st
import pandas as pd
import tempfile
import os
from database import (
    create_tables, get_or_create_user, get_all_users,
    get_total_spending, get_category_totals, get_monthly_totals,
    get_top_transactions, get_all_transactions, get_user_income,
    set_user_income, get_or_create_user
)
from data_processor import process_csv
from charts import (
    pie_chart, line_chart, stacked_bar_chart, bar_chart,
    scatter_chart, heatmap_chart, compare_users_chart, weekly_trend_chart
)
from ai_chatbot import ask_finance_bot

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Finance Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Initialize DB ──────────────────────────────────────────────────────────
create_tables()

# ─── Session State ──────────────────────────────────────────────────────────
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

# ─── Theme Styles ───────────────────────────────────────────────────────────
def apply_theme(theme):
    if theme == "dark":
        bg = "#0f0f1a"
        card_bg = "#1a1a2e"
        sidebar_bg = "#16213e"
        text = "#ffffff"
        subtext = "#a0a0b0"
        accent = "#FF6B6B"
        border = "#2a2a4a"
        input_bg = "#1a1a2e"
    else:
        bg = "#f0f4ff"
        card_bg = "#ffffff"
        sidebar_bg = "#e8eeff"
        text = "#1a1a2e"
        subtext = "#555577"
        accent = "#e63946"
        border = "#d0d8ff"
        input_bg = "#ffffff"

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Space Grotesk', sans-serif;
        background-color: {bg};
        color: {text};
    }}
    .stApp {{
        background-color: {bg};
    }}
    section[data-testid="stSidebar"] {{
        background-color: {sidebar_bg};
        border-right: 1px solid {border};
    }}
    .metric-card {{
        background: {card_bg};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        transition: transform 0.2s ease;
    }}
    .metric-card:hover {{
        transform: translateY(-2px);
    }}
    .metric-label {{
        font-size: 12px;
        color: {subtext};
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
        margin-bottom: 6px;
    }}
    .metric-value {{
        font-size: 28px;
        font-weight: 700;
        color: {accent};
        font-family: 'JetBrains Mono', monospace;
    }}
    .metric-sub {{
        font-size: 12px;
        color: {subtext};
        margin-top: 4px;
    }}
    .section-header {{
        font-size: 22px;
        font-weight: 700;
        color: {text};
        margin: 28px 0 16px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid {accent};
    }}
    .chat-user {{
        background: {accent};
        color: white;
        padding: 12px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        margin-left: 20%;
        font-size: 14px;
        line-height: 1.5;
    }}
    .chat-bot {{
        background: {card_bg};
        border: 1px solid {border};
        color: {text};
        padding: 12px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        margin-right: 20%;
        font-size: 14px;
        line-height: 1.6;
    }}
    .stTextInput > div > div > input {{
        background-color: {input_bg};
        color: {text};
        border: 1px solid {border};
        border-radius: 12px;
        padding: 10px 16px;
    }}
    .stButton > button {{
        background: linear-gradient(135deg, {accent}, #ff8e53);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 10px 24px;
        font-weight: 600;
        font-family: 'Space Grotesk', sans-serif;
        transition: all 0.2s ease;
        width: 100%;
    }}
    .stButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(255,107,107,0.4);
    }}
    .stSelectbox > div > div {{
        background-color: {input_bg};
        border: 1px solid {border};
        border-radius: 12px;
        color: {text};
    }}
    .upload-box {{
        background: {card_bg};
        border: 2px dashed {accent};
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        margin: 12px 0;
    }}
    .warning-box {{
        background: rgba(255,107,107,0.1);
        border: 1px solid {accent};
        border-radius: 12px;
        padding: 16px;
        margin: 8px 0;
    }}
    .success-box {{
        background: rgba(78,205,196,0.1);
        border: 1px solid #4ECDC4;
        border-radius: 12px;
        padding: 16px;
        margin: 8px 0;
    }}
    div[data-testid="stTab"] {{
        background: transparent;
    }}
    .stTabs [data-baseweb="tab"] {{
        background: {card_bg};
        border-radius: 10px 10px 0 0;
        color: {subtext};
        font-weight: 500;
        padding: 10px 20px;
    }}
    .stTabs [aria-selected="true"] {{
        background: {accent};
        color: white;
    }}
    footer {{ visibility: hidden; }}
    #MainMenu {{ visibility: hidden; }}
    </style>
    """, unsafe_allow_html=True)

# ─── Apply Theme ────────────────────────────────────────────────────────────
apply_theme(st.session_state.theme)

# ─── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:

    # Logo
    st.markdown("""
    <div style='text-align:center; padding:12px 0 4px 0;'>
        <span style='font-size:28px;'>💰</span>
        <span style='font-size:17px; font-weight:800; margin-left:8px;'>Finance Tracker</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Theme slider toggle
    theme_val = st.toggle("☀️ Light Mode", value=(st.session_state.theme == "light"))
    if theme_val and st.session_state.theme != "light":
        st.session_state.theme = "light"
        st.rerun()
    elif not theme_val and st.session_state.theme != "dark":
        st.session_state.theme = "dark"
        st.rerun()

    st.markdown("---")

    # User Login
    st.markdown("**👤 Account**")
    username_input = st.text_input("", placeholder="Enter username...", label_visibility="collapsed")
    if st.button("Login / Register", use_container_width=True):
        if username_input.strip():
            user_id, is_new = get_or_create_user(username_input.strip())
            st.session_state.user_id = user_id
            st.session_state.username = username_input.strip()
            st.session_state.chat_history = []
            if is_new:
                st.success(f"✅ Welcome, {username_input}!")
            else:
                st.success(f"👋 Welcome back, {username_input}!")
        else:
            st.error("Please enter a username.")

    if st.session_state.username:
        st.markdown(f"👤 **{st.session_state.username}**")

        st.markdown("---")

        # Income
        st.markdown("**💵 Monthly Income (₹)**")
        current_income = get_user_income(st.session_state.user_id)
        income = st.number_input("", min_value=0.0, value=float(current_income), step=500.0, label_visibility="collapsed")
        if st.button("💾 Save", use_container_width=True):
            set_user_income(st.session_state.user_id, income)
            st.success("✅ Saved!")

        st.markdown("---")

        # Quick Nav
        st.markdown("**🧭 Navigate**")
        st.markdown("📈 Charts → Charts tab")
        st.markdown("🤖 AI Chat → AI Chat tab")

        st.markdown("---")

        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user_id = None
            st.session_state.username = None
            st.session_state.chat_history = []
            st.rerun()

# ─── Main Content ───────────────────────────────────────────────────────────
if not st.session_state.user_id:
    # Landing screen
    st.markdown("""
    <div style='text-align:center; padding: 80px 0 40px 0;'>
        <div style='font-size:72px;'>💰</div>
        <h1 style='font-size:42px; font-weight:800; margin:16px 0 8px 0;'>Personal Finance Tracker</h1>
        <p style='font-size:18px; opacity:0.6;'>Upload your bank statements. Get AI-powered insights.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    features = [
        ("📊", "Smart Analytics", "Advanced charts — pie, bar, scatter, heatmap and more"),
        ("🤖", "AI Chatbot", "Ask anything about your spending. Get real answers."),
        ("👥", "Multi User", "Compare spending between users side by side"),
    ]
    for col, (icon, title, desc) in zip([col1, col2, col3], features):
        with col:
            st.markdown(f"""
            <div class='metric-card' style='text-align:center;'>
                <div style='font-size:36px;'>{icon}</div>
                <div style='font-size:16px; font-weight:700; margin:8px 0;'>{title}</div>
                <div style='font-size:13px; opacity:0.6;'>{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.info("👈 Enter your username in the sidebar to get started!")

else:
    user_id = st.session_state.user_id
    username = st.session_state.username
    theme = st.session_state.theme

    st.markdown(f"## 👋 Hello, {username}!")

    # ─── Tabs ───────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Dashboard", "📁 Upload", "📈 Charts", "👥 Compare", "🤖 AI Chat"
    ])

    # ══════════════════════════════════════════════════════════════════════
    # TAB 1 — DASHBOARD
    # ══════════════════════════════════════════════════════════════════════
    with tab1:
        total = get_total_spending(user_id)
        income = get_user_income(user_id)
        savings = income - total if income > 0 else None
        category_data = get_category_totals(user_id)
        top_category = category_data[0] if category_data else None
        top_txns = get_top_transactions(user_id, 5)

        # Metric Cards
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-label'>Total Spending</div>
                <div class='metric-value'>₹{total:,.0f}</div>
                <div class='metric-sub'>All time</div>
            </div>""", unsafe_allow_html=True)

        with col2:
            inc_display = f"₹{income:,.0f}" if income > 0 else "Not set"
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-label'>Monthly Income</div>
                <div class='metric-value'>{inc_display}</div>
                <div class='metric-sub'>Set in sidebar</div>
            </div>""", unsafe_allow_html=True)

        with col3:
            sav_display = f"₹{savings:,.0f}" if savings is not None else "—"
            sav_color = "#4ECDC4" if savings and savings > 0 else "#FF6B6B"
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-label'>Savings</div>
                <div class='metric-value' style='color:{sav_color};'>{sav_display}</div>
                <div class='metric-sub'>Income - Expenses</div>
            </div>""", unsafe_allow_html=True)

        with col4:
            top_cat = top_category[0] if top_category else "—"
            top_amt = f"₹{top_category[1]:,.0f}" if top_category else "—"
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-label'>Top Category</div>
                <div class='metric-value' style='font-size:20px;'>{top_cat}</div>
                <div class='metric-sub'>{top_amt} spent</div>
            </div>""", unsafe_allow_html=True)

        # Budget warning
        if income > 0 and total > income:
            st.markdown(f"""
            <div class='warning-box'>
                ⚠️ <strong>Over Budget!</strong> You've spent ₹{total - income:,.0f} more than your income this month.
            </div>""", unsafe_allow_html=True)
        elif income > 0 and savings is not None and savings > 0:
            pct = (savings / income) * 100
            st.markdown(f"""
            <div class='success-box'>
                ✅ <strong>Great job!</strong> You've saved {pct:.1f}% of your income (₹{savings:,.0f}).
            </div>""", unsafe_allow_html=True)

        # Overview charts — Row 1
        st.markdown("<div class='section-header'>📊 Overview</div>", unsafe_allow_html=True)
        col_a, col_b = st.columns(2)
        with col_a:
            fig = pie_chart(user_id, theme)
            if fig:
                st.plotly_chart(fig, use_container_width=True, key="dash_pie")
            else:
                st.info("Upload a bank statement to see charts.")
        with col_b:
            fig = line_chart(user_id, theme)
            if fig:
                st.plotly_chart(fig, use_container_width=True, key="dash_line")
            else:
                st.info("Upload a bank statement to see charts.")

        # Row 2
        col_c, col_d = st.columns(2)
        with col_c:
            fig = bar_chart(user_id, theme)
            if fig:
                st.plotly_chart(fig, use_container_width=True, key="dash_bar")
        with col_d:
            fig = stacked_bar_chart(user_id, theme)
            if fig:
                st.plotly_chart(fig, use_container_width=True, key="dash_stacked")

        # Row 3
        col_e, col_f = st.columns(2)
        with col_e:
            fig = heatmap_chart(user_id, theme)
            if fig:
                st.plotly_chart(fig, use_container_width=True, key="dash_heatmap")
        with col_f:
            fig = weekly_trend_chart(user_id, theme)
            if fig:
                st.plotly_chart(fig, use_container_width=True, key="dash_weekly")

        # Row 4 — full width scatter
        fig = scatter_chart(user_id, theme)
        if fig:
            st.plotly_chart(fig, use_container_width=True, key="dash_scatter")

        # Top transactions
        if top_txns:
            st.markdown("<div class='section-header'>💸 Top 5 Highest Transactions</div>", unsafe_allow_html=True)
            df = pd.DataFrame(top_txns, columns=["Date", "Description", "Amount (₹)", "Category"])
            df["Amount (₹)"] = df["Amount (₹)"].apply(lambda x: f"₹{x:,.2f}")
            st.dataframe(df, hide_index=True)

        # All transactions table
        all_txns = get_all_transactions(user_id)
        if all_txns:
            st.markdown("<div class='section-header'>📋 All Transactions</div>", unsafe_allow_html=True)
            df_all = pd.DataFrame(all_txns, columns=["Date", "Description", "Amount (₹)", "Category"])
            df_all["Amount (₹)"] = df_all["Amount (₹)"].apply(lambda x: f"₹{x:,.2f}")
            st.dataframe(df_all, hide_index=True)

    # ══════════════════════════════════════════════════════════════════════
    # TAB 2 — UPLOAD
    # ══════════════════════════════════════════════════════════════════════
    with tab2:
        st.markdown("<div class='section-header'>📁 Upload Bank Statement</div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='upload-box'>
            <div style='font-size:36px;'>📂</div>
            <p>Upload your bank statement CSV file below</p>
            <p style='opacity:0.5; font-size:13px;'>Supported: CSV files from any bank or UPI app (GPay, PhonePe, etc.)</p>
        </div>
        """, unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Choose CSV file",
            type=["csv"],
            help="Your CSV should have columns for Date, Amount, and Description/Narration"
        )

        if uploaded_file:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name

            st.markdown("**Preview of your file:**")
            try:
                preview_df = pd.read_csv(tmp_path)
                st.dataframe(preview_df.head(10))

                if st.button("✅ Import Transactions"):
                    success, message = process_csv(tmp_path, user_id)
                    if success:
                        st.markdown(f"<div class='success-box'>✅ {message}</div>", unsafe_allow_html=True)
                        st.balloons()
                    else:
                        st.markdown(f"<div class='warning-box'>❌ {message}</div>", unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error reading file: {e}")
            finally:
                os.unlink(tmp_path)

        st.markdown("---")
        st.markdown("**📋 Expected CSV Format:**")
        sample = pd.DataFrame({
            "Date": ["2024-01-05", "2024-01-07"],
            "Description": ["Swiggy Food Order", "Uber Cab Ride"],
            "Amount": [450, 180]
        })
        st.dataframe(sample, hide_index=True)

    # ══════════════════════════════════════════════════════════════════════
    # TAB 3 — CHARTS
    # ══════════════════════════════════════════════════════════════════════
    with tab3:
        st.markdown("<div class='section-header'>📈 Advanced Visualizations</div>", unsafe_allow_html=True)

        chart_option = st.selectbox("Select Chart Type", [
            "🥧 Pie Chart — Category Breakdown",
            "📈 Line Chart — Monthly Trend",
            "📊 Stacked Bar — Monthly by Category",
            "📊 Horizontal Bar — Category Comparison",
            "🔵 Scatter Plot — All Transactions",
            "🔥 Heatmap — Spending by Day of Week",
            "📅 Weekly Spending Trend"
        ])

        chart_map = {
            "🥧 Pie Chart — Category Breakdown": pie_chart,
            "📈 Line Chart — Monthly Trend": line_chart,
            "📊 Stacked Bar — Monthly by Category": stacked_bar_chart,
            "📊 Horizontal Bar — Category Comparison": bar_chart,
            "🔵 Scatter Plot — All Transactions": scatter_chart,
            "🔥 Heatmap — Spending by Day of Week": heatmap_chart,
            "📅 Weekly Spending Trend": weekly_trend_chart
        }

        fig = chart_map[chart_option](user_id, theme)
        if fig:
            st.plotly_chart(fig, use_container_width=True, key="charts_tab_main")
        else:
            st.info("📂 Upload a bank statement first to see charts.")

    # ══════════════════════════════════════════════════════════════════════
    # TAB 4 — COMPARE USERS
    # ══════════════════════════════════════════════════════════════════════
    with tab4:
        st.markdown("<div class='section-header'>👥 Compare Users</div>", unsafe_allow_html=True)
        all_users = get_all_users()

        if len(all_users) < 2:
            st.info("You need at least 2 users with data to compare. Ask a friend to create an account!")
        else:
            col_u1, col_u2 = st.columns(2)
            with col_u1:
                user1_name = st.selectbox("Select User 1", all_users, key="u1")
            with col_u2:
                remaining = [u for u in all_users if u != user1_name]
                user2_name = st.selectbox("Select User 2", remaining, key="u2")

            if st.button("Compare Now"):
                u1_id, _ = get_or_create_user(user1_name)
                u2_id, _ = get_or_create_user(user2_name)

                fig = compare_users_chart(u1_id, u2_id, user1_name, user2_name, theme)
                if fig:
                    st.plotly_chart(fig, use_container_width=True, key="compare_tab_chart")

                # Side by side stats
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"#### {user1_name}'s Summary")
                    total1 = get_total_spending(u1_id)
                    cats1 = get_category_totals(u1_id)
                    st.metric("Total Spending", f"₹{total1:,.0f}")
                    if cats1:
                        df1 = pd.DataFrame(cats1, columns=["Category", "Amount (₹)"])
                        st.dataframe(df1, hide_index=True)

                with col2:
                    st.markdown(f"#### {user2_name}'s Summary")
                    total2 = get_total_spending(u2_id)
                    cats2 = get_category_totals(u2_id)
                    st.metric("Total Spending", f"₹{total2:,.0f}")
                    if cats2:
                        df2 = pd.DataFrame(cats2, columns=["Category", "Amount (₹)"])
                        st.dataframe(df2, hide_index=True)

    # ══════════════════════════════════════════════════════════════════════
    # TAB 5 — AI CHATBOT
    # ══════════════════════════════════════════════════════════════════════
    with tab5:
        st.markdown("<div class='section-header'>🤖 AI Finance Assistant</div>", unsafe_allow_html=True)
        st.markdown(f"*Powered by Claude AI — asks about YOUR real spending data*")

        # Suggested questions
        st.markdown("**💡 Try asking:**")
        suggestions = [
            "Where am I spending the most?",
            "How can I reduce my travel expenses?",
            "Am I saving enough as a student?",
            "What's my biggest unnecessary expense?",
            "Give me a monthly budget plan"
        ]
        cols = st.columns(len(suggestions))
        for col, suggestion in zip(cols, suggestions):
            with col:
                if st.button(suggestion, key=f"sug_{suggestion}"):
                    st.session_state.chat_history.append({"role": "user", "content": suggestion})
                    with st.spinner("Thinking..."):
                        response = ask_finance_bot(
                            user_id, username,
                            suggestion,
                            st.session_state.chat_history[:-1]
                        )
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                    st.rerun()

        st.markdown("---")

        # Chat history
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f"<div class='chat-user'>🧑 {msg['content']}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='chat-bot'>🤖 {msg['content']}</div>", unsafe_allow_html=True)

        # Input
        col_input, col_send = st.columns([5, 1])
        with col_input:
            user_input = st.text_input(
                "Ask anything about your finances...",
                key="chat_input",
                label_visibility="collapsed",
                placeholder="e.g. How can I reduce my food expenses?"
            )
        with col_send:
            send = st.button("Send 🚀")

        if send and user_input.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with st.spinner("AI is thinking..."):
                response = ask_finance_bot(
                    user_id, username,
                    user_input,
                    st.session_state.chat_history[:-1]
                )
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()

        if st.session_state.chat_history:
            if st.button("🗑️ Clear Chat"):
                st.session_state.chat_history = []
                st.rerun()