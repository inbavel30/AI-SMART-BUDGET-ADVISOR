from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Transaction
from utils import extract_text_from_file, parse_bank_statement_text, SavingsPredictor, generate_advice, calculate_investment_future
import os
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'smartbudget-super-secret-key-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///budget.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize ML Predictor
try:
    predictor = SavingsPredictor()
except:
    predictor = None

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
        elif User.query.filter_by(username=username).first():
            flash('Username already taken', 'error')
        else:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/', methods=['GET', 'POST'])
@login_required
def dashboard():
    def get_float(field):
        val = request.form.get(field)
        return float(val) if val else 0.0

    # Load user inputted data or default to 0
    income = get_float('income') if request.method == 'POST' else 0
    food = get_float('food') if request.method == 'POST' else 0
    grocery = get_float('grocery') if request.method == 'POST' else 0
    rent = get_float('rent') if request.method == 'POST' else 0
    travel = get_float('travel') if request.method == 'POST' else 0
    medicine = get_float('medicine') if request.method == 'POST' else 0
    entertainment = get_float('entertainment') if request.method == 'POST' else 0
    goal = get_float('goal') if request.method == 'POST' else 0

    total_expense = food + grocery + rent + travel + medicine + entertainment
    savings_actual = income - total_expense

    predicted_savings = 0
    risk = "Low"
    profile = "Saver"
    advice = ["Please enter your income and expenses to generate insights."]
    investment = None
    goal_days = 0

    if request.method == 'POST' and income > 0:
        if predictor:
            predicted_savings = predictor.predict(income, food, grocery, rent, travel, medicine, entertainment)
            predicted_savings = max(0, predicted_savings)
            
        advice = generate_advice(income, food, grocery, rent, travel, medicine, entertainment)
        investment = calculate_investment_future(predicted_savings)
        
        expense_ratio = total_expense / income * 100
        if expense_ratio < 50:
            risk = "Low"
            profile = "Saver"
        elif expense_ratio <= 80:
            risk = "Medium"
            profile = "Balanced"
        else:
            risk = "High"
            profile = "Spender"
            
        if goal > 0 and predicted_savings > 0:
            goal_days = int(goal / (predicted_savings / 30))

    category_totals = {
        'Food': food, 'Grocery': grocery, 'Rent': rent, 
        'Travel': travel, 'Medicine': medicine, 'Entertainment': entertainment
    }

    return render_template('dashboard.html', 
                          income=income, 
                          expense=total_expense, 
                          savings=savings_actual,
                          predicted_savings=predicted_savings,
                          risk=risk,
                          profile=profile,
                          category_totals=category_totals,
                          advice=advice,
                          investment=investment,
                          goal=goal,
                          goal_days=goal_days,
                          did_predict=(request.method == 'POST'))

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_statement():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'error')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'error')
            return redirect(request.url)
        
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Extract and parse
            text = extract_text_from_file(filepath)
            transactions = parse_bank_statement_text(text)
            
            # Calculate totals
            income = 0
            totals = {'Food': 0, 'Grocery': 0, 'Rent': 0, 'Travel': 0, 'Medicine': 0, 'Entertainment': 0, 'Other': 0}
            
            for t in transactions:
                if t['type'] == 'income':
                    income += t['amount']
                else:
                    cat = t['category']
                    if cat in totals:
                        totals[cat] += t['amount']
                    else:
                        totals['Other'] += t['amount']
            
            food = totals['Food']
            grocery = totals['Grocery']
            rent = totals['Rent']
            travel = totals['Travel']
            medicine = totals['Medicine']
            entertainment = totals['Entertainment']
            
            total_expense = food + grocery + rent + travel + medicine + entertainment + totals['Other']
            savings_actual = income - total_expense
            
            predicted_savings = 0
            if predictor and income > 0:
                predicted_savings = predictor.predict(income, food, grocery, rent, travel, medicine, entertainment)
                predicted_savings = max(0, predicted_savings)
                
            advice = generate_advice(income, food, grocery, rent, travel, medicine, entertainment)
            investment = calculate_investment_future(predicted_savings)
            
            expense_ratio = (total_expense / income * 100) if income > 0 else 100
            if expense_ratio < 50:
                risk, profile = "Low", "Saver"
            elif expense_ratio <= 80:
                risk, profile = "Medium", "Balanced"
            else:
                risk, profile = "High", "Spender"
                
            return render_template('dashboard.html',
                income=income, expense=total_expense, savings=savings_actual,
                predicted_savings=predicted_savings, risk=risk, profile=profile,
                category_totals=totals, advice=advice, investment=investment, 
                goal=0, goal_days=0, did_predict=True)
                
    return render_template('upload.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
