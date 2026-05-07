import requests
import json
from database import get_full_summary

# ─── GROQ API KEY ─────────────────────────────────────────────────────────
GROQ_API_KEY = "your-goar-API-here"
# ──────────────────────────────────────────────────────────────────────────

def ask_finance_bot(user_id, username, user_question, chat_history):

    summary = get_full_summary(user_id)

    system_prompt = f"""You are a smart, friendly personal finance assistant for {username}.

Here is {username}'s REAL financial data:

Total Spending: Rs.{summary['total_spending']:,}
Monthly Income: Rs.{summary['income']:,}
Savings: {f"Rs.{summary['savings']:,}" if isinstance(summary['savings'], float) else "Income not set yet"}

Spending by Category:
{json.dumps(summary['category_breakdown'], indent=2)}

Monthly Spending Totals:
{json.dumps(summary['monthly_totals'], indent=2)}

Top 5 Highest Transactions:
{json.dumps(summary['top_5_transactions'], indent=2)}

Instructions:
- Answer using ONLY the real data above
- Give specific numbers from their actual spending
- Be conversational, friendly and encouraging
- Use Rs. for all amounts
- Keep responses concise but helpful
"""

    messages = [{"role": "system", "content": system_prompt}]
    for msg in chat_history[-6:]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_question})

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GROQ_API_KEY}"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0.7
            }
        )

        data = response.json()

        if "choices" in data and len(data["choices"]) > 0:
            return data["choices"][0]["message"]["content"]
        elif "error" in data:
            return f"API Error: {data['error'].get('message', 'Unknown error')}"
        else:
            return "Something went wrong. Please try again."

    except Exception as e:
        return f"Connection error: {str(e)}"