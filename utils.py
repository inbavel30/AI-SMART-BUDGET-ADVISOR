import os
import io
import re
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import pytesseract
    from PIL import Image
except ImportError:
    pytesseract = None
    Image = None

CATEGORIES = {
    'Food': ['restaurant', 'cafe', 'swiggy', 'zomato', 'mcdonalds', 'kfc', 'starbucks', 'food', 'dining'],
    'Grocery': ['supermarket', 'walmart', 'target', 'grocery', 'store', 'market', 'dmart', 'bigbasket', 'blinkit', 'zepto'],
    'Rent': ['rent', 'tenant', 'landlord', 'housing', 'apartment', 'lease'],
    'Travel': ['uber', 'lyft', 'train', 'flight', 'railway', 'gas', 'petrol', 'fuel', 'transit', 'ticket', 'ola', 'rapido'],
    'Medicine': ['pharmacy', 'hospital', 'clinic', 'medical', 'doctor', 'apollo', 'pharma', 'netmeds', 'medplus'],
    'Entertainment': ['netflix', 'spotify', 'movie', 'cinema', 'games', 'theatre', 'prime', 'steam', 'hotstar'],
}

def categorize_transaction(description):
    desc_lower = description.lower()
    for cat, keywords in CATEGORIES.items():
        if any(kw in desc_lower for kw in keywords):
            return cat
    return 'Other'

def extract_text_from_file(filepath):
    text = ""
    ext = filepath.split('.')[-1].lower()
    if ext == 'pdf' and pdfplumber:
        try:
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception:
            pass
    elif ext in ['png', 'jpg', 'jpeg'] and pytesseract and Image:
        try:
            img = Image.open(filepath)
            text = pytesseract.image_to_string(img)
        except Exception:
            pass
    return text

def parse_bank_statement_text(text):
    transactions = []
    lines = text.split('\n')
    amount_pattern = re.compile(r'(?:Rs\.?|\$|INR|₹)?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)')
    for line in lines:
        if len(line.strip()) < 3:
            continue
        amounts = amount_pattern.findall(line)
        if amounts:
            numeric_amounts = [float(a.replace(',', '')) for a in amounts]
            main_amount = max(numeric_amounts)
            if main_amount == 0.0:
                continue
            line_lower = line.lower()
            if 'salary' in line_lower or 'credit' in line_lower or 'received' in line_lower or 'deposit' in line_lower:
                t_type = 'income'
                category = 'Salary/Income'
            else:
                t_type = 'expense'
                desc = line
                for a in amounts:
                    desc = desc.replace(a, '')
                desc = re.sub(r'(?:Rs\.?|\$|INR|₹)', '', desc).strip()
                category = categorize_transaction(desc)
                if not desc:
                    desc = f"{category} Expense"
            desc = (desc[:197] + '...') if len(desc) > 200 else desc
            if desc.strip() == '':
                desc = "Unknown Entity"
            transactions.append({
                'amount': main_amount,
                'type': t_type,
                'category': category,
                'description': desc.strip()
            })
    return transactions

class SavingsPredictor:
    def __init__(self, model_path='model.pkl'):
        self.model_path = model_path
        self.model = self._load_or_train_model()

    def _train_dummy_model(self):
        np.random.seed(42)
        n_samples = 500
        income = np.random.uniform(20000, 150000, n_samples)
        food = np.random.uniform(2000, 15000, n_samples)
        grocery = np.random.uniform(2000, 10000, n_samples)
        rent = np.random.uniform(5000, 40000, n_samples)
        travel = np.random.uniform(1000, 8000, n_samples)
        medicine = np.random.uniform(500, 5000, n_samples)
        entertainment = np.random.uniform(1000, 10000, n_samples)
        
        total_expenses = food + grocery + rent + travel + medicine + entertainment
        savings = income - total_expenses + np.random.normal(0, 500, n_samples)
        savings = np.maximum(savings, -5000) 
        
        df = pd.DataFrame({
            'income': income, 'food': food, 'grocery': grocery, 'rent': rent, 
            'travel': travel, 'medicine': medicine, 'entertainment': entertainment,
            'savings': savings
        })
        
        X = df[['income', 'food', 'grocery', 'rent', 'travel', 'medicine', 'entertainment']]
        y = df['savings']
        model = RandomForestRegressor(n_estimators=50, random_state=42)
        model.fit(X, y)
        return model

    def _load_or_train_model(self):
        if os.path.exists(self.model_path):
            try:
                return joblib.load(self.model_path)
            except:
                pass
        model = self._train_dummy_model()
        try:
            joblib.dump(model, self.model_path)
        except:
            pass
        return model
        
    def predict(self, income, food, grocery, rent, travel, medicine, entertainment):
        X_new = pd.DataFrame({
            'income': [income], 'food': [food], 'grocery': [grocery], 
            'rent': [rent], 'travel': [travel], 'medicine': [medicine], 
            'entertainment': [entertainment]
        })
        return self.model.predict(X_new)[0]

def generate_advice(income, food, grocery, rent, travel, medicine, entertainment):
    advice = []
    if income <= 0:
        return ["Please add your monthly income to unlock personalized financial advice."]
        
    # Rule-based insights
    if food > income * 0.25:
        advice.append(f"🍔 Reduce food expenses by ₹{int(food * 0.15)} to improve savings.")

    if rent > income * 0.4:
        advice.append(f"🏠 Rent is too high (exceeds 40% of income). Consider optimizing housing costs by at least ₹{int(rent - income * 0.3)}.")

    if entertainment > income * 0.1:
        advice.append(f"🎮 Cut down entertainment spending. You can easily save ₹{int(entertainment * 0.3)} here.")

    total_expense = food + grocery + rent + travel + medicine + entertainment
    savings = income - total_expense

    if savings < income * 0.2:
        advice.append("⚠️ You are saving very less, try to save at least 20% of your income.")
    else:
        advice.append("✅ Great job! Keep tracking your expenses and sticking to your budget.")

    return advice

def calculate_investment_future(savings, return_rate=0.12):
    """
    Calculates future wealth mapping base predictions.
    Suggesting 60% of absolute predicted savings as investment.
    A = P(1 + r/n)^(nt). For yearly compound, A = P(1 + r)^t
    But since it's monthly SIP, future value of an annuity formula is used:
    FV = P * [ ( (1 + r/n)^(nt) - 1 ) / (r/n) ] * (1 + r/n)
    """
    investable_amount = 0
    if savings > 0:
        investable_amount = savings * 0.65  # Suggest 65% of savings

    monthly_rate = return_rate / 12
    months_5y = 5 * 12
    months_10y = 10 * 12

    def calculate_sip_fv(P, r_monthly, months):
        if P <= 0: return 0
        return P * (((1 + r_monthly)**months - 1) / r_monthly) * (1 + r_monthly)

    fv_5_years = calculate_sip_fv(investable_amount, monthly_rate, months_5y)
    fv_10_years = calculate_sip_fv(investable_amount, monthly_rate, months_10y)

    return {
        'recommended_investment': investable_amount,
        'fv_5_years': fv_5_years,
        'fv_10_years': fv_10_years
    }
