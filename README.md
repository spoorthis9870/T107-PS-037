7# 🏨 Hotel Revenue Management System

## 📌 Project Overview

The **Hotel Revenue Management System** is a Python-based application designed to simplify hotel booking management and improve revenue tracking.

The system provides booking creation, modification, cancellation, dynamic pricing, room availability checking, and revenue analytics through an interactive Streamlit dashboard.

It helps hotels manage reservations, monitor booking channels, calculate commissions, and analyze revenue.

## ✨ Features

- **Booking Management**
  - Create new reservations.
  - Modify existing bookings.
  - Cancel reservations.
  - Search and filter bookings.

- **Dynamic Pricing**
  - Calculate room prices based on seasonal rates.
  - Apply pricing multipliers.
  - Calculate total booking costs.

- **Room Availability**
  - Check room availability.
  - Verify channel-wise room allotments.
  - Check availability for selected dates and durations.

- **Revenue Management**
  - Calculate gross revenue.
  - Calculate booking channel commissions.
  - Calculate net revenue.
  - Generate monthly revenue reports.

- **Interactive Dashboard**
  - Revenue overview.
  - Channel-wise revenue analysis.
  - Monthly revenue charts.
  - Room availability dashboard.
  - Booking analytics dashboard.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Interactive dashboard |
| Pandas | Data processing |
| CSV | Data storage |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## 📂 Project Structure

```text
Hotel-Revenue-Management-System/
│
├── app.py
│
├── data/
│   ├── room_types.csv
│   ├── seasons.csv
│   ├── channels.csv
│   ├── allotments.csv
│   └── on_the_books.csv
│
├── src/
│   ├── main.py
│   ├── booking.py
│   ├── pricing.py
│   ├── reporting.py
│   └── monthly_report.py
│
├── tests/
│   ├── test_booking.py
│   ├── test_pricing.py
│   ├── test_rules.py
│   ├── test_reporting.py
│   └── test_monthly_report.py
│
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/spoorthis9870/Hotel-Revenue-Management-System.git
```

### 2. Navigate to the project folder

```bash
cd Hotel-Revenue-Management-System
```

### 3. Install the required packages

```bash
python -m pip install streamlit pandas pytest
```

### 4. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 🧪 Run Tests

To execute the automated test cases, run:

```bash
python -m pytest -v
```

**Testing Result:** 50 tests passed.

## 📊 Dashboard Modules

1. Revenue Overview
2. Channel-wise Revenue Analysis
3. Monthly Revenue Report
4. Room Availability Dashboard
5. Booking Analytics Dashboard
6. Booking Search and Filters
7. Booking Management

## 🚀 Future Enhancements

- MySQL database integration.
- User authentication and role-based access.
- Advanced revenue forecasting.
- Email booking confirmations.
- Hotel performance prediction using machine learning.

## 👩‍💻 Developer

**Spoorthi S and Spoorthi Raya Palankar**

Information Science and Engineering Student

Demo video
https://drive.google.com/file/d/10SfjQoQANuKU0CdUGDpW76TWr1Lq1suU/view?usp=drivesdk

## 🔗 GitHub Repository

[Hotel Revenue Management System](https://drive.google.com/file/d/1EXMHbjEq6TQ9zBXEOo1W7zR-3FyvtvS4/view?usp=drivesdk)

---

*Developed as a Python-based Hotel Revenue Management project.*
