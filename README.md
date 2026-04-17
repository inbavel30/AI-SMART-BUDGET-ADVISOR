# Smart Budget Advisor with Bank Statement Analyzer

A fully functional, advanced web application that helps users manage their finances intelligently. It tracks spending, categorizes expenses automatically via statement uploads, predicts future savings using Machine Learning, and gives smart financial advice.

## Features
- **User Authentication**: Secure Login & Registration.
- **Smart Insights**: AI-generated advice based on spending ratio.
- **Machine Learning**: Predicts future savings using Random Forest modeling based on income and past categories.
- **Bank Statement Analyzer**: Upload PDFs or Bank Statement images to automatically extract and categorize transactions using OCR (Tesseract) and PDF parsing.
- **Data Visualization**: Beautiful dark-themed dashboard with dynamic charts displaying distributions and balances.

## Tech Stack
- **Backend Framework**: Flask (Python)
- **Database**: SQLite with Flask-SQLAlchemy
- **ML / AI**: scikit-learn (Random Forest), joblib
- **OCR / Parsing**: pdfplumber, pytesseract, Pillow
- **Frontend**: HTML5, CSS3 (Custom Dark Theme), JavaScript, Chart.js

## Requirements Checklist
- Python 3.8+
- Tesseract OCR engine (Required for image parsing)

## How to Run Local Environment

**1. Create a Virtual Environment (Optional but Recommended)**
```bash
python -m venv venv
venv\Scripts\activate
```

**2. Install Dependencies**
```bash
pip install -r requirements.txt
```

**3. Install Tesseract OCR (Windows)**
If you plan to use Image parsing for Bank statements:
- Download and install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
- Make sure it's installed at `C:\Program Files\Tesseract-OCR\tesseract.exe` (this path is configured in `utils.py`).

**4. Start the Application**
```bash
python app.py
```
*The database and ML model will automatically initialize on the first run.*

**5. Access the Web App**
Open your browser and navigate to: http://__127.0.0.1:5000__

## Deployment Setup (Render or Heroku)
The project is built to easily deploy.
- `Procfile` is preconfigured for gunicorn.
- `requirements.txt` includes deployment packages.
- Just push this repository to GitHub and connect it to Render.
