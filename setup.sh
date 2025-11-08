
#!/bin/bash

# Healthcare Fraud Detection Project Setup Script
# This script sets up all necessary files for the project

echo "=========================================="
echo "Healthcare Fraud Detection - Setup Script"
echo "=========================================="
echo ""

# Check if we're in the right directory
if [ ! -f "fraud_detection.py" ]; then
    echo "❌ Error: fraud_detection.py not found!"
    echo "Please run this script from your project root directory."
    exit 1
fi

echo "✓ Found existing project files"
echo ""

# Create backend files
echo "📦 Creating backend files..."

# requirements.txt
cat > requirements.txt << 'EOF'
flask==3.0.0
flask-cors==4.0.0
pandas==2.1.4
numpy==1.26.2
scikit-learn==1.3.2
python-dotenv==1.0.0
gunicorn==21.2.0
EOF
echo "  ✓ requirements.txt"

# Backend Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
EOF
echo "  ✓ Dockerfile"

# .gitignore
cat > .gitignore << 'EOF'
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
.venv
instance/
.webassets-cache
node_modules/
build/
.env.local
.env.development.local
.env.test.local
.env.production.local
.vscode/
.idea/
*.swp
*.swo
.DS_Store
Thumbs.db
*.log
EOF
echo "  ✓ .gitignore"

# docker-compose.yml
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
    volumes:
      - .:/app
    command: python app.py

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
    environment:
      - REACT_APP_API_URL=http://localhost:5000
    volumes:
      - ./frontend:/app
      - /app/node_modules
EOF
echo "  ✓ docker-compose.yml"

# README.md
cat > README.md << 'EOF'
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
EOF
echo "  ✓ README.md"

echo ""
echo "📦 Creating frontend structure..."

# Create frontend directories
mkdir -p frontend/src
mkdir -p frontend/public

# Frontend Dockerfile
cat > frontend/Dockerfile << 'EOF'
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "start"]
EOF
echo "  ✓ frontend/Dockerfile"

# package.json
cat > frontend/package.json << 'EOF'
{
  "name": "healthcare-fraud-frontend",
  "version": "0.1.0",
  "private": true,
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1",
    "axios": "^1.6.0"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test"
  },
  "eslintConfig": {
    "extends": ["react-app"]
  },
  "browserslist": {
    "production": [">0.2%", "not dead", "not op_mini all"],
    "development": ["last 1 chrome version"]
  },
  "proxy": "http://localhost:5000"
}
EOF
echo "  ✓ frontend/package.json"

# public/index.html
cat > frontend/public/index.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Healthcare Fraud Detection</title>
  </head>
  <body>
    <div id="root"></div>
  </body>
</html>
EOF
echo "  ✓ frontend/public/index.html"

# src/index.js
cat > frontend/src/index.js << 'EOF'
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
EOF
echo "  ✓ frontend/src/index.js"

echo ""
echo "⚠️  IMPORTANT: You need to manually copy the full App.js and App.css"
echo "    These files are too large for this script."
echo "    They are available in the artifacts above."
echo ""

# Create placeholder files
cat > frontend/src/App.js << 'EOF'
import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [message, setMessage] = useState('');

  return (
    <div className="App">
      <h1>Healthcare Fraud Detection</h1>
      <p>⚠️ Replace this file with the full App.js from artifacts</p>
    </div>
  );
}

export default App;
EOF

cat > frontend/src/App.css << 'EOF'
body {
  font-family: Arial, sans-serif;
  padding: 20px;
}

/* ⚠️ Replace this file with the full App.css from artifacts */
EOF

echo "  ✓ Created placeholder frontend/src/App.js"
echo "  ✓ Created placeholder frontend/src/App.css"

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "Project structure created:"
echo "├── app.py (⚠️ YOU NEED TO CREATE THIS - see artifacts)"
echo "├── fraud_detection.py (already exists)"
echo "├── Healthcare Providers.csv (already exists)"
echo "├── requirements.txt"
echo "├── Dockerfile"
echo "├── docker-compose.yml"
echo "├── .gitignore"
echo "├── README.md"
echo "└── frontend/"
echo "    ├── Dockerfile"
echo "    ├── package.json"
echo "    ├── public/index.html"
echo "    └── src/"
echo "        ├── index.js"
echo "        ├── App.js (⚠️ replace with full version)"
echo "        └── App.css (⚠️ replace with full version)"
echo ""
echo "Next steps:"
echo "1. Copy app.py content from artifacts"
echo "2. Replace App.js with full version from artifacts"
echo "3. Replace App.css with full version from artifacts"
echo "4. Run: docker-compose up --build"
echo ""
echo "Or for local development:"
echo "  Backend: pip install -r requirements.txt && python app.py"
echo "  Frontend: cd frontend && npm install && npm start"
echo ""
