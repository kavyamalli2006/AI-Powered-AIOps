# 🚀 AI-Powered AIOps – Intelligent Server Monitoring Platform

## 📌 Project Overview

AI-Powered AIOps is an intelligent server monitoring platform that monitors system performance and detects unusual system behaviour using Machine Learning.

The platform collects system metrics such as CPU usage, memory usage, disk usage and network activity. It uses the Isolation Forest algorithm to identify anomalies and provides a real-time dashboard for monitoring system health.

## 🎯 Objectives

- Monitor system resources in real time.
- Detect unusual system behaviour using Machine Learning.
- Generate alerts when anomalies are detected.
- Store historical system metrics in a database.
- Visualize system performance through an interactive dashboard.

## ✨ Key Features

- **Live System Monitoring:** Tracks CPU, memory, disk and network usage.
- **AI Anomaly Detection:** Uses the Isolation Forest algorithm.
- **Automatic Monitoring:** Runs AI anomaly checks every 30 seconds.
- **Manual Detection:** Allows users to trigger anomaly detection.
- **Alert Management:** View, acknowledge and resolve alerts.
- **Historical Analysis:** Stores and visualizes historical metrics.
- **Advanced Analytics:** Displays resource utilization and alert statistics.
- **Prediction History:** Maintains recent AI prediction results.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend API |
| Streamlit | Interactive dashboard |
| SQLite | Local database |
| Scikit-learn | Machine Learning |
| Isolation Forest | Anomaly detection |
| Pandas | Data processing |
| Plotly | Data visualization |
| psutil | System monitoring |
| Git & GitHub | Version control |

## 🏗️ Project Architecture

1. **Data Collection:** psutil collects system performance metrics.
2. **Backend Processing:** FastAPI receives requests and manages data.
3. **Database:** SQLite stores metrics and alerts.
4. **Machine Learning:** Isolation Forest detects anomalies.
5. **Dashboard:** Streamlit displays metrics, predictions and analytics.

## 📂 Project Structure

```text
AI-Powered-AIOps/
│
├── backend/
│   ├── main.py
│   ├── routes/
│   ├── services/
│   └── database/
│
├── dashboard/
│   └── app.py
│
├── data/
├── ml/
│   ├── anomaly_detection.py
│   ├── train.py
│   └── models/
│
├── monitoring/
├── tests/
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Powered-AIOps.git
cd AI-Powered-AIOps
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the environment

Ubuntu/Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the FastAPI backend

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Backend API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start the Streamlit dashboard

Open another terminal and run:

```bash
streamlit run dashboard/app.py
```

Dashboard URL:

```text
http://localhost:8501
```

## 📊 Machine Learning Algorithm

**Isolation Forest**

Isolation Forest is an unsupervised machine learning algorithm used to identify unusual data points.

The model analyzes system metrics and classifies system behaviour as:

- Normal
- Anomaly Detected

## 🔮 Future Enhancements

- Advanced anomaly detection models.
- Cloud-based server monitoring.
- PostgreSQL database integration.
- Improved alert notifications.
- Secure remote monitoring agents.
- Extended performance analytics.

## 👩‍💻 Project Information

**Project Name:** AI-Powered AIOps – Intelligent Server Monitoring Platform

**Domain:** Artificial Intelligence, Machine Learning and Cloud Computing

**Development Environment:** Windows and Ubuntu

**Version Control:** Git and GitHub

## 📜 License

This project is developed for academic and educational purposes.
