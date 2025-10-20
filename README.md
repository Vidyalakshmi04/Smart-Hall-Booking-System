# 🧠 Smart Staff Booking System

A **Streamlit-based intelligent web application** for managing staff and time slot bookings efficiently with **automatic conflict resolution** and **priority-based scheduling**.

This project combines the power of **Python**, **SQLAlchemy**, and **SQLite** for backend logic, and **Streamlit** for an interactive, real-time frontend interface.



## 🧾 Overview

In any organization, managing room or staff time slots can become chaotic due to overlapping schedules or uneven distribution.  
This **Smart Staff Booking System** solves that problem by allowing staff to book slots while the system intelligently resolves conflicts based on **booking frequency** — ensuring **fair and balanced** allocations.

Admins can manage staff, view databases, and clear all data with a simple, password-protected dashboard.



## 🚀 Features

### 👩‍💼 Staff Booking
- Staff can **request bookings** for slots (1–6) on any date.
- **Automatic conflict resolution**:
  - If multiple staff book the same slot, the system gives priority to the one with **fewer previous bookings**.
- Prevents **duplicate bookings** for the same date and slot.
- Displays **clear feedback** messages (✅ success, ⚠️ warning, ❌ error).

### 🧑‍💻 Admin Dashboard
- **Password-protected access** (`admin123` by default).
- **Table-based admin controls**:

  | Action | Description | Execute |
  |--------|-------------|---------|
  | Add Staff | Add new staff members | Button |
  | Show Database | Display all staff and booking data | Button |
  | Clear Data | Delete all records permanently | Button |

- **Add Staff**: Enter ID and Name to register new staff.  
- **Show Database**: Displays all tables in interactive dataframes.  
- **Clear All Data**: Wipes the database after confirmation.

### 🧠 Intelligent System Logic
- Maintains a **booking count** for each staff member.
- When a conflict occurs (same slot/date):
  - The system compares booking counts.
  - The staff with **fewer total bookings** gets the slot.
  - Others receive a **conflict message**.
- Automatically updates booking counts on successful bookings.



## 🛠️ Technical Features
- Developed in **Python 3.10+**.
- Uses **Streamlit** for interactive web UI.
- **SQLAlchemy ORM** handles database models and queries.
- **SQLite** ensures lightweight persistent storage.
- **Session state management** with `st.session_state` for preserving user actions and form data.
- Clean, modern interface with colored feedback messages.

