# ⚙️ GearGuard AI Maintenance Platform

GearGuard is a full-stack, comprehensive maintenance management system built with Python and Flask. It is designed to streamline facility operations by tracking equipment health, managing technician teams, and visualizing maintenance schedules. 

## ✨ Key Features

* **Role-Based Access Control:** Secure portal for Admins, Managers, Technicians, and Employees.
* **Interactive Maintenance Kanban:** Drag, drop, and manage work orders through their lifecycle (New ➔ In Progress ➔ Repaired/Scrap).
* **Smart Calendar View:** FullCalendar integration that visually tracks deadlines for Corrective (Yellow) and Preventive (Red) maintenance, turning Green upon completion.
* **Automated Team Chat:** A system-driven chat room for each team that generates End-of-Day summaries detailing pending maintenance tasks.
* **Professional Reporting:** Instantly generate aggregated, department-wise monthly summary reports in PDF format using FPDF.
* **Data-Driven Dashboard:** Visual analytics powered by Matplotlib to track preventive vs. corrective ratios and overall equipment status.
* **Equipment & Inventory Tracking:** Monitor active hardware and officially log scrapped equipment.

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Database:** MySQL (Flask-MySQLdb)
* **Frontend:** HTML5, Jinja2, Bootstrap 5, Vanilla CSS
* **Libraries:** 
  * `FullCalendar.js` (Interactive Scheduling)
  * `Matplotlib` (Dashboard Analytics)
  * `FPDF` (Automated PDF Report Generation)

## 🚀 Quick Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/gearguard.git
   cd gearguard
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the Database:**
   * Import `gearguard_db.sql` into your local MySQL server (e.g., via phpMyAdmin).
   * Rename `config.example.py` to `config.py`.
   * Update the database credentials in `config.py`.

4. **Run the application:**
   ```bash
   python app.py
   ```
   *The platform will be available at http://127.0.0.1:5000*
