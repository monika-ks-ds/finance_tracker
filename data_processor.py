import pandas as pd
from database import insert_transaction

CATEGORY_RULES = {
    1: ["swiggy", "zomato", "restaurant", "food", "cafe", "hotel", "biryani",
        "pizza", "burger", "dining", "lunch", "dinner", "breakfast", "mess", "canteen"],
    2: ["uber", "ola", "rapido", "bus", "metro", "fuel", "petrol", "auto",
        "transport", "cab", "train", "flight", "airways", "toll", "parking"],
    3: ["amazon", "flipkart", "myntra", "ajio", "shopping", "mall", "store",
        "market", "nykaa", "meesho", "zepto", "blinkit", "bigbasket", "grofer"],
    4: ["netflix", "spotify", "prime", "hotstar", "movie", "cinema", "pvr",
        "inox", "entertainment", "game", "youtube", "disney", "jiocinema"],
    5: ["college", "fees", "tuition", "book", "course", "udemy", "education",
        "school", "exam", "library", "coursera", "byju", "unacademy", "stationary"],
}

def categorize(description):
    desc = description.lower()
    for category_id, keywords in CATEGORY_RULES.items():
        for keyword in keywords:
            if keyword in desc:
                return category_id
    return 6

def process_csv(filepath, user_id):
    try:
        df = pd.read_csv(filepath)

        col_map = {}
        for col in df.columns:
            lower = col.lower().strip()
            if "date" in lower:
                col_map["date"] = col
            elif any(k in lower for k in ["amount", "debit", "credit", "withdrawal"]):
                col_map["amount"] = col
            elif any(k in lower for k in ["description", "narration", "particulars", "remarks", "details"]):
                col_map["description"] = col

        if not all(k in col_map for k in ["date", "amount", "description"]):
            return False, "Could not detect required columns (date, amount, description). Please check your CSV format."

        count = 0
        for _, row in df.iterrows():
            try:
                date = str(row[col_map["date"]]).strip()
                amount = abs(float(str(row[col_map["amount"]]).replace(",", "").strip()))
                description = str(row[col_map["description"]]).strip()

                if amount <= 0 or description in ["nan", ""]:
                    continue

                category_id = categorize(description)
                insert_transaction(user_id, date, amount, description, category_id)
                count += 1
            except Exception:
                continue

        return True, f"{count} transactions imported successfully!"

    except FileNotFoundError:
        return False, "File not found. Please check the file path."
    except Exception as e:
        return False, f"Error reading file: {e}"
