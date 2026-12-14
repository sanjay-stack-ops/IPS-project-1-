# 📡 NetScope – Campus Wi-Fi Analyzer

**A Python-based web application for internet speed testing and network performance monitoring.**

NetScope is a web-based network monitoring application designed to help users check and understand their internet connection performance. It provides download speed testing, upload speed testing, ping measurement, network status monitoring, and historical performance analysis through a simple dashboard.

## 🌐 Project Overview

Students and other users frequently depend on Wi-Fi connectivity to access educational resources, websites, and online platforms. Slow internet speeds and inconsistent network performance can affect their daily activities.

NetScope aims to provide an accessible platform where users can measure their internet performance and view previous test results.

The application runs as a website and can be accessed through a web browser without installing a separate desktop application.

## ✨ Features

- **Internet Speed Test:** Measures download and upload speeds.
- **Ping Measurement:** Measures network response time in milliseconds.
- **Network Status:** Displays available information about the current connection.
- **Dashboard:** Provides an overview of internet performance.
- **Test History:** Stores previous speed-test results.
- **Graphical Analysis:** Displays historical performance through charts.
- **Responsive Interface:** Designed for desktop and mobile browsers.
- **Python Backend:** Uses Flask for server-side functionality.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML5 | Website structure |
| CSS3 | Website styling |
| JavaScript | Frontend functionality and speed testing |
| SQLite / PostgreSQL | Database management |
| Chart.js | Graphs and visualizations |
| Gunicorn | Production web server |
| VS Code | Development environment |

## 🏗️ System Architecture

NetScope follows a client-server architecture.

1. The user accesses the website through a web browser.
2. The frontend communicates with the Python Flask backend.
3. JavaScript performs browser-based network measurements.
4. Flask provides the required API endpoints.
5. The database stores previous speed-test results.
6. The dashboard displays the measured information and historical data.

## 📊 Speed-Test Parameters

NetScope measures three important network parameters:

| Parameter | Description | Unit |
|---|---|---|
| Download Speed | Rate at which data is received | Mbps |
| Upload Speed | Rate at which data is transmitted | Mbps |
| Ping | Network round-trip response time | ms |

**Speed calculation:**

Speed (Mbps) = (Transferred Bytes × 8) / (Elapsed Time × 1,000,000)

The measurements represent the connection between the visitor's browser and the deployed test server. Results may vary depending on server location, network conditions, routing, and testing methodology.

## 📁 Project Structure

```text
NetScope-Python/
│
├── app.py
├── requirements.txt
├── Procfile
├── README.md
├── .gitignore
│
├── database/
│   └── netscope.db
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   ├── js/
│   │   ├── app.js
│   │   ├── speedtest.js
│   │   └── history.js
│   │
│   └── images/
│
└── tests/
```

*The actual folder structure may contain additional files depending on the implementation.*

## ⚙️ Installation and Setup

To run the project locally for development:

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/NetScope-Python.git
```

### 2. Open the project folder

```bash
cd NetScope-Python
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

Open the local development address displayed in the terminal.

**Note:** Local execution is intended for development and testing. The deployed website is accessed through its public hosting URL.

## 🚀 Deployment

NetScope is designed to be deployed on a cloud hosting platform that supports Python Flask applications.

Deployment requirements include:

- Python runtime.
- Flask application.
- Gunicorn production server.
- Environment configuration.
- Persistent database storage.
- HTTPS support.

The application must be deployed with its Python backend running online. Static-only hosting is not sufficient.

## 🔮 Future Enhancements

Possible future improvements include:

- Multiple speed-test server locations.
- Daily and weekly network performance reports.
- Advanced network analytics.
- Improved historical comparisons.
- Authorized campus-wide network statistics.
- User accounts and personalized test history.
- Notifications for poor network performance.

## ⚠️ Limitations

- Speed-test results depend on the performance and location of the test server.
- Network congestion can affect measurements.
- Results may differ from other speed-testing services.
- Browser APIs provide limited access to network information.
- Accurate campus-wide device statistics require authorized network administrator access.

## 🎯 Project Objective

The main objective of NetScope is to demonstrate how Python, web development, networking concepts, and database management can be combined to create a practical internet performance monitoring application.

## 👨‍💻 Developer

**Project Name:** NetScope – Campus Wi-Fi Analyzer

**Department:** Computer Science and Engineering

**Institution:** JAIN (Deemed-to-be University), Faculty of Engineering and Technology

**Academic Year:** 2026–2027

## 📚 References

- [Python Documentation](https://docs.python.org/3/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [MDN Web Docs](https://developer.mozilla.org/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Chart.js Documentation](https://www.chartjs.org/docs/)

---

**NetScope – Making Network Performance Easier to Understand.**
