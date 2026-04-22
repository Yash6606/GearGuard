from flask import Blueprint, render_template, session, redirect, Response
from extensions import mysql
from datetime import datetime
from fpdf import FPDF
import tempfile

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import os

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    cur = mysql.connection.cursor()

    # ================= KPI COUNTS =================
    cur.execute("SELECT COUNT(*) c FROM equipment")
    total_equipment = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) c FROM maintenance_requests WHERE status='New'")
    new_requests = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) c FROM maintenance_requests WHERE status='In Progress'")
    in_progress = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) c FROM maintenance_requests WHERE status='Repaired'")
    completed = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) c FROM maintenance_requests WHERE status='Scrap'")
    scrap_count = cur.fetchone()["c"]

    # ==================================================
    # GRAPH 1: Maintenance Status Distribution (bar Chart)
    # ==================================================
    status_labels = ["New", "In Progress", "Repaired", "Scrap"]
    status_values = [new_requests, in_progress, completed, scrap_count]

    plt.figure(figsize=(5, 5))
    plt.bar(status_labels, status_values, color=["blue", "orange", "green", "red"])
    plt.title("Maintenance Status Distribution")

    status_chart_path = os.path.join("static", "status_pie.png")
    plt.savefig(status_chart_path)
    plt.close()

    # ==================================================
    # GRAPH 2: Preventive vs Corrective Requests (Pie Chart)
    # ==================================================
    cur.execute("""
        SELECT type, COUNT(*) AS total
        FROM maintenance_requests
        GROUP BY type
    """)
    type_data = cur.fetchall()

    preventive = 0
    corrective = 0

    for row in type_data:
        if row["type"] == "Preventive":
            preventive = row["total"]
        elif row["type"] == "Corrective":
            corrective = row["total"]

    type_labels = ["Preventive", "Corrective"]
    type_values = [preventive, corrective]

    plt.figure(figsize=(5, 5))
    plt.pie(type_values, labels=type_labels, autopct="%1.1f%%", colors=["#66b3ff", "#ff0000"])
    plt.title("Preventive vs Corrective Requests")

    type_chart_path = os.path.join("static", "type_pie.png")
    plt.savefig(type_chart_path)
    plt.close()

    # ================= RETURN TEMPLATE =================
    return render_template(
        "dashboard.html",
        total_equipment=total_equipment,
        new_requests=new_requests,
        in_progress=in_progress,
        completed=completed,
        status_chart="status_pie.png",
        type_chart="type_pie.png",
        type_data=type_data
    )

@dashboard_bp.route("/monthly-report")
def monthly_report():
    if "user_id" not in session:
        return redirect("/login")
        
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT 
            COUNT(*) AS total_requests,
            SUM(CASE WHEN mr.status = 'Repaired' THEN 1 ELSE 0 END) AS total_repaired,
            SUM(CASE WHEN mr.status = 'Scrap' THEN 1 ELSE 0 END) AS total_scrap,
            SUM(CASE WHEN mr.status IN ('New', 'In Progress') THEN 1 ELSE 0 END) AS total_pending,
            SUM(CASE WHEN mr.type = 'Preventive' THEN 1 ELSE 0 END) AS total_preventive,
            SUM(CASE WHEN mr.type = 'Corrective' THEN 1 ELSE 0 END) AS total_corrective
        FROM maintenance_requests mr
        WHERE MONTH(mr.created_at) = MONTH(CURRENT_DATE())
          AND YEAR(mr.created_at) = YEAR(CURRENT_DATE())
    """)
    record = cur.fetchone()

    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_font("Arial", 'B', 18)
    pdf.cell(0, 10, txt="Monthly Maintenance Summary Report", ln=True, align='C')
    pdf.set_font("Arial", 'I', 12)
    pdf.cell(0, 10, txt=f"Report Period: {datetime.now().strftime('%B %Y')}", ln=True, align='C')
    pdf.ln(10)
    
    # Table Header
    pdf.set_fill_color(200, 220, 255)
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(32, 10, "Total", 1, 0, 'C', fill=True)
    pdf.cell(32, 10, "Repaired", 1, 0, 'C', fill=True)
    pdf.cell(32, 10, "Scrapped", 1, 0, 'C', fill=True)
    pdf.cell(32, 10, "Pending", 1, 0, 'C', fill=True)
    pdf.cell(31, 10, "Preventive", 1, 0, 'C', fill=True)
    pdf.cell(31, 10, "Corrective", 1, 1, 'C', fill=True)
    
    # Table Body
    pdf.set_font("Arial", '', 10)
    
    if not record or record['total_requests'] == 0:
        pdf.cell(190, 10, "No maintenance requests found for this month.", 1, 1, 'C')
    else:
        pdf.cell(32, 10, str(record['total_requests'] or 0), 1, 0, 'C')
        pdf.cell(32, 10, str(record['total_repaired'] or 0), 1, 0, 'C')
        pdf.cell(32, 10, str(record['total_scrap'] or 0), 1, 0, 'C')
        pdf.cell(32, 10, str(record['total_pending'] or 0), 1, 0, 'C')
        pdf.cell(31, 10, str(record['total_preventive'] or 0), 1, 0, 'C')
        pdf.cell(31, 10, str(record['total_corrective'] or 0), 1, 1, 'C')

    pdf.ln(10)
    pdf.set_font("Arial", 'I', 8)
    pdf.cell(0, 10, f"Generated automatically by GearGuard AI on {datetime.now().strftime('%Y-%m-%d %H:%M')}", 0, 1, 'R')
        
    temp_fd, temp_path = tempfile.mkstemp(suffix=".pdf")
    os.close(temp_fd)
    pdf.output(temp_path)
    
    with open(temp_path, "rb") as f:
        pdf_data = f.read()
    
    os.remove(temp_path)
    
    return Response(
        pdf_data,
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment;filename=monthly_report_{datetime.now().strftime('%Y_%m')}.pdf"}
    )
