\# StockPulse Lite

Retail sales intelligence app for small businesses.



Dataset: Online Retail II (Kaggle). Put online\_retail\_II.csv in the data folder.



\## Features

Data cleaning, EDA charts, React dashboard, revenue forecast, RAG assistant.



\## Setup

1\. cd backend, create a venv, pip install -r requirements.txt

2\. Copy .env.example to backend/.env and add your key

3\. python clean.py, python eda.py, python train.py

4\. uvicorn main:app --reload

5\. cd frontend, npm install, npm run dev



\## API

See http://localhost:8000/docs



\## Results (test: Sep to Nov 2011)

Naive baseline: MAE 192.36, RMSE 625.6, R2 0.593

Linear Regression: MAE 202.72, RMSE 659.11, R2 0.549

The model did not beat the baseline.



\## Limitations

No cost or stock data. Partial returns are not fully matched. December 2011 is incomplete.

