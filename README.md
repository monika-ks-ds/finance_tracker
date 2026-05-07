# 💰 Personal Finance Tracker v2.0

A dynamic, AI-powered personal finance web app built with Python and Streamlit. Upload your bank statements, get smart visualizations, and chat with an AI assistant about your spending habits.

---

## 🚀 Features

- 🌙 **Dark / Light Mode** toggle
- 👤 **Multi-user support** — username-based, no login required
- 📁 **CSV bank statement upload** — drag and drop
- 🏷️ **Auto-categorization** using keyword matching
- 📊 **7 Advanced Charts** — Pie, Line, Stacked Bar, Horizontal Bar, Scatter, Heatmap, Weekly Trend
- 💵 **Budget & Savings tracker** with alerts
- 👥 **User comparison** — compare spending side by side
- 🤖 **AI Chatbot** powered by Claude — answers questions using your REAL data

---

## 🛠️ Tech Stack

- Python 3.x
- Streamlit — web interface
- SQLite3 — database
- Pandas — data processing
- Plotly — interactive charts
- Anthropic Claude API — AI chatbot

---

## ⚙️ Installation

1. Clone the repo:
```bash
git clone https://github.com/yourusername/personal-finance-tracker.git
cd personal-finance-tracker
```

2. Install dependencies:
```bash
pip install streamlit plotly pandas requests
```

3. Run the app:
```bash
streamlit run app.py
```

---

## 📁 Project Structure

```
personal_finance_tracker/
├── app.py               # Main Streamlit web app
├── database.py          # SQLite database operations
├── data_processor.py    # CSV reading & auto-categorization
├── charts.py            # All Plotly chart functions
├── ai_chatbot.py        # Claude AI chatbot integration
├── sample_data.csv      # Sample bank statement (5 months)
└── README.md
```

---

## 🤖 AI Chatbot — Example Questions

- "Where am I spending the most?"
- "How can I reduce my travel expenses?"
- "Am I saving enough as a student?"
- "What's my biggest unnecessary expense?"
- "Give me a monthly budget plan"

---

## 💡 What I Learned

- Full-stack Python web app development with Streamlit
- SQLite database design with relational tables
- CSV processing and keyword-based categorization
- Interactive data visualization with Plotly
- Integrating external AI APIs (Anthropic Claude)
- Multi-user data management and isolation
- Dark/Light theme implementation

---

## 🔮 Future Improvements

- Password-based authentication
- ML-based transaction categorization using NLP
- Email alerts when budget is exceeded
- Export reports as PDF
- Mobile-friendly PWA

---

## 👤 Author

**Moni** — Built as part of a Data Science learning journey  
Information Science & Engineering, Dayananda Sagar College of Engineering
