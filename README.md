# Healthcare Fraud Detection Project

A machine learning-based system to detect fraudulent healthcare providers.

## Quick Start with Docker

```bash
docker-compose up --build
```

Access at: http://localhost:3000

## Local Development

Backend:
```bash
pip install -r requirements.txt
python app.py
```

Frontend:
```bash
cd frontend
npm install
npm start
```

## Features
- Upload CSV training data
- Train fraud detection model
- Predict fraud risk for providers
- Interactive web interface

## Technologies
- Backend: Flask, Scikit-learn, Pandas
- Frontend: React
- Deployment: Docker
