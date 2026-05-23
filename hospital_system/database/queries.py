"""
All SQL queries for the Hospital Management System.
Import and call these from the GUI modules — keeps SQL out of the UI layer.
"""
from .connection import execute_query, execute_many


# ── Patients ──────────────────────────────────────────────────────────────────

def get_all_patients(search=""):
    return execute_query(
        "SELECT patient_id, full_name, ssn, gender, birth_date, phone "
        "FROM Patient WHERE full_name LIKE %s OR ssn LIKE %s "
        "ORDER BY full_name",
        (f"%{search}%", f"%{search}%"), fetch=True)

def get_patient_by_id(patient_id):
    rows = execute_query(
        "SELECT * FROM Patient WHERE patient_id = %s", (patient_id,), fetch=True)
    return rows[0] if rows else None

def add_patient(full_name, ssn, gender, birth_date, phone, medical_history):
    return execute_query(
        "INSERT INTO Patient (full_name, ssn, gender, birth_date, phone, medical_history) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (full_name, ssn, gender, birth_date, phone, medical_history))

def update_patient(patient_id, full_name, ssn, gender, birth_date, phone, medical_history):
    execute_query(
        "UPDATE Patient SET full_name=%s, ssn=%s, gender=%s, "
        "birth_date=%s, phone=%s, medical_history=%s "
        "WHERE patient_id=%s",
        (full_name, ssn, gender, birth_date, phone, medical_history, patient_id))

def delete_patient(patient_id):
    execute_query("DELETE FROM Patient WHERE patient_id=%s", (patient_id,))


# ── Doctors ───────────────────────────────────────────────────────────────────

def get_all_doctors(search="", specialization=""):
    query = ("SELECT d.doctor_id, d.full_name, d.specialization, d.degree, "
             "dep.department_name "
             "FROM Doctor d "
             "LEFT JOIN Department dep ON d.department_id = dep.department_id "
             "WHERE (d.full_name LIKE %s OR d.specialization LIKE %s)")
    params = [f"%{search}%", f"%{search}%"]
    if specialization:
        query += " AND d.specialization = %s"
        params.append(specialization)
    query += " ORDER BY d.full_name"
    return execute_query(query, params, fetch=True)

def get_doctor_by_id(doctor_id):
    rows = execute_query(
        "SELECT * FROM Doctor WHERE doctor_id = %s", (doctor_id,), fetch=True)
    return rows[0] if rows else None

def add_doctor(full_name, specialization, degree, department_id):
    return execute_query(
        "INSERT INTO Doctor (full_name, specialization, degree, department_id) "
        "VALUES (%s, %s, %s, %s)",
        (full_name, specialization, degree, department_id))

def update_doctor(doctor_id, full_name, specialization, degree, department_id):
    execute_query(
        "UPDATE Doctor SET full_name=%s, specialization=%s, degree=%s, "
        "department_id=%s WHERE doctor_id=%s",
        (full_name, specialization, degree, department_id, doctor_id))

def delete_doctor(doctor_id):
    execute_query("DELETE FROM Doctor WHERE doctor_id=%s", (doctor_id,))

def get_doctor_patient_assignments(doctor_id):
    return execute_query(
        "SELECT p.patient_id, p.full_name, dp.hours_per_week "
        "FROM Doctor_Patient dp "
        "JOIN Patient p ON dp.patient_id = p.patient_id "
        "WHERE dp.doctor_id = %s", (doctor_id,), fetch=True)

def assign_doctor_patient(doctor_id, patient_id, hours_per_week):
    execute_query(
        "INSERT INTO Doctor_Patient (doctor_id, patient_id, hours_per_week) "
        "VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE hours_per_week=%s",
        (doctor_id, patient_id, hours_per_week, hours_per_week))

def remove_doctor_patient(doctor_id, patient_id):
    execute_query(
        "DELETE FROM Doctor_Patient WHERE doctor_id=%s AND patient_id=%s",
        (doctor_id, patient_id))


# ── Departments ───────────────────────────────────────────────────────────────

def get_all_departments():
    return execute_query(
        "SELECT dep.department_id, dep.department_name, "
        "d.full_name AS chairman_name "
        "FROM Department dep "
        "LEFT JOIN Doctor d ON dep.chairman_id = d.doctor_id "
        "ORDER BY dep.department_name", fetch=True)

def add_department(department_name, chairman_id=None):
    return execute_query(
        "INSERT INTO Department (department_name, chairman_id) VALUES (%s, %s)",
        (department_name, chairman_id))

def update_department(department_id, department_name, chairman_id):
    execute_query(
        "UPDATE Department SET department_name=%s, chairman_id=%s "
        "WHERE department_id=%s",
        (department_name, chairman_id, department_id))

def delete_department(department_id):
    execute_query(
        "DELETE FROM Department WHERE department_id=%s", (department_id,))


# ── Nurses ────────────────────────────────────────────────────────────────────

def get_all_nurses(search=""):
    return execute_query(
        "SELECT n.nurse_id, n.full_name, dep.department_name "
        "FROM Nurse n "
        "LEFT JOIN Department dep ON n.department_id = dep.department_id "
        "WHERE n.full_name LIKE %s ORDER BY n.full_name",
        (f"%{search}%",), fetch=True)

def add_nurse(full_name, department_id):
    return execute_query(
        "INSERT INTO Nurse (full_name, department_id) VALUES (%s, %s)",
        (full_name, department_id))

def delete_nurse(nurse_id):
    execute_query("DELETE FROM Nurse WHERE nurse_id=%s", (nurse_id,))


# ── Rooms ─────────────────────────────────────────────────────────────────────

def get_all_rooms(available_only=False):
    query = "SELECT room_id, room_type, availability_status FROM Room"
    if available_only:
        query += " WHERE availability_status = 'Available'"
    query += " ORDER BY room_id"
    return execute_query(query, fetch=True)

def add_room(room_type, availability_status="Available"):
    return execute_query(
        "INSERT INTO Room (room_type, availability_status) VALUES (%s, %s)",
        (room_type, availability_status))

def update_room_status(room_id, status):
    execute_query(
        "UPDATE Room SET availability_status=%s WHERE room_id=%s",
        (status, room_id))


# ── Appointments ──────────────────────────────────────────────────────────────

def get_all_appointments(search=""):
    return execute_query(
        "SELECT a.appointment_id, p.full_name AS patient, "
        "d.full_name AS doctor, r.room_type, "
        "a.appointment_date, a.status "
        "FROM Appointment a "
        "JOIN Patient p ON a.patient_id = p.patient_id "
        "JOIN Doctor d ON a.doctor_id = d.doctor_id "
        "LEFT JOIN Room r ON a.room_id = r.room_id "
        "WHERE p.full_name LIKE %s OR d.full_name LIKE %s "
        "ORDER BY a.appointment_date DESC",
        (f"%{search}%", f"%{search}%"), fetch=True)

def add_appointment(patient_id, doctor_id, room_id, appointment_date):
    appt_id = execute_query(
        "INSERT INTO Appointment "
        "(patient_id, doctor_id, room_id, appointment_date, status) "
        "VALUES (%s, %s, %s, %s, 'Scheduled')",
        (patient_id, doctor_id, room_id, appointment_date))
    if room_id:
        update_room_status(room_id, "Occupied")
    return appt_id

def update_appointment_status(appointment_id, status):
    execute_query(
        "UPDATE Appointment SET status=%s WHERE appointment_id=%s",
        (status, appointment_id))
    if status in ("Completed", "Cancelled"):
        rows = execute_query(
            "SELECT room_id FROM Appointment WHERE appointment_id=%s",
            (appointment_id,), fetch=True)
        if rows and rows[0]["room_id"]:
            update_room_status(rows[0]["room_id"], "Available")

def delete_appointment(appointment_id):
    execute_query(
        "DELETE FROM Appointment WHERE appointment_id=%s", (appointment_id,))


# ── Payments ──────────────────────────────────────────────────────────────────

def get_all_payments(search=""):
    return execute_query(
        "SELECT pay.payment_id, p.full_name AS patient, "
        "a.appointment_date, pay.amount, pay.payment_status "
        "FROM Payment pay "
        "JOIN Appointment a ON pay.appointment_id = a.appointment_id "
        "JOIN Patient p ON a.patient_id = p.patient_id "
        "WHERE p.full_name LIKE %s ORDER BY a.appointment_date DESC",
        (f"%{search}%",), fetch=True)

def get_unpaid_appointments():
    return execute_query(
        "SELECT a.appointment_id, p.full_name AS patient, "
        "d.full_name AS doctor, a.appointment_date "
        "FROM Appointment a "
        "JOIN Patient p ON a.patient_id = p.patient_id "
        "JOIN Doctor d ON a.doctor_id = d.doctor_id "
        "LEFT JOIN Payment pay ON a.appointment_id = pay.appointment_id "
        "WHERE pay.payment_id IS NULL AND a.status = 'Completed' "
        "ORDER BY a.appointment_date", fetch=True)

def add_payment(appointment_id, amount, payment_status="Paid"):
    return execute_query(
        "INSERT INTO Payment (appointment_id, amount, payment_status) "
        "VALUES (%s, %s, %s)",
        (appointment_id, amount, payment_status))

def update_payment_status(payment_id, status):
    execute_query(
        "UPDATE Payment SET payment_status=%s WHERE payment_id=%s",
        (status, payment_id))


# ── Prescriptions ─────────────────────────────────────────────────────────────

def get_prescriptions(search=""):
    return execute_query(
        "SELECT pr.prescription_id, p.full_name AS patient, "
        "d.full_name AS doctor, pr.prescription_date "
        "FROM Prescription pr "
        "JOIN Patient p ON pr.patient_id = p.patient_id "
        "JOIN Doctor d ON pr.doctor_id = d.doctor_id "
        "WHERE p.full_name LIKE %s OR d.full_name LIKE %s "
        "ORDER BY pr.prescription_date DESC",
        (f"%{search}%", f"%{search}%"), fetch=True)

def get_prescription_medications(prescription_id):
    return execute_query(
        "SELECT m.medication_name, pm.dosage, pm.frequency, "
        "pm.start_date, pm.end_date "
        "FROM Prescription_Medication pm "
        "JOIN Medication m ON pm.medication_id = m.medication_id "
        "WHERE pm.prescription_id = %s",
        (prescription_id,), fetch=True)

def add_prescription(patient_id, doctor_id, prescription_date):
    return execute_query(
        "INSERT INTO Prescription (patient_id, doctor_id, prescription_date) "
        "VALUES (%s, %s, %s)",
        (patient_id, doctor_id, prescription_date))

def add_prescription_medication(prescription_id, medication_id,
                                dosage, frequency, start_date, end_date):
    execute_query(
        "INSERT INTO Prescription_Medication "
        "(prescription_id, medication_id, dosage, frequency, start_date, end_date) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (prescription_id, medication_id, dosage, frequency, start_date, end_date))

def get_all_medications():
    return execute_query(
        "SELECT medication_id, medication_name FROM Medication "
        "ORDER BY medication_name", fetch=True)

def add_medication(medication_name):
    return execute_query(
        "INSERT INTO Medication (medication_name) VALUES (%s)", (medication_name,))


# ── Radiology ─────────────────────────────────────────────────────────────────

def get_all_scans(search=""):
    return execute_query(
        "SELECT rs.scan_id, p.full_name AS patient, d.full_name AS doctor, "
        "rs.scan_type, rs.scan_date, r.room_type, "
        "CASE WHEN rp.report_id IS NOT NULL THEN 'Yes' ELSE 'No' END AS has_report "
        "FROM Radiology_Scan rs "
        "JOIN Patient p ON rs.patient_id = p.patient_id "
        "JOIN Doctor d ON rs.doctor_id = d.doctor_id "
        "LEFT JOIN Room r ON rs.room_id = r.room_id "
        "LEFT JOIN Report rp ON rs.scan_id = rp.scan_id "
        "WHERE p.full_name LIKE %s OR rs.scan_type LIKE %s "
        "ORDER BY rs.scan_date DESC",
        (f"%{search}%", f"%{search}%"), fetch=True)

def add_scan(patient_id, doctor_id, appointment_id, room_id, scan_type, scan_date):
    return execute_query(
        "INSERT INTO Radiology_Scan "
        "(patient_id, doctor_id, appointment_id, room_id, scan_type, scan_date) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (patient_id, doctor_id, appointment_id, room_id, scan_type, scan_date))

def get_report_for_scan(scan_id):
    rows = execute_query(
        "SELECT rp.report_id, d.full_name AS doctor, rp.report_details "
        "FROM Report rp "
        "JOIN Doctor d ON rp.doctor_id = d.doctor_id "
        "WHERE rp.scan_id = %s", (scan_id,), fetch=True)
    return rows[0] if rows else None

def add_report(scan_id, doctor_id, report_details):
    return execute_query(
        "INSERT INTO Report (scan_id, doctor_id, report_details) "
        "VALUES (%s, %s, %s)",
        (scan_id, doctor_id, report_details))


# ── Reports (analytics) ───────────────────────────────────────────────────────

def report_patients_per_doctor():
    return execute_query(
        "SELECT d.full_name AS doctor, d.specialization, "
        "COUNT(DISTINCT dp.patient_id) AS patient_count, "
        "COALESCE(SUM(dp.hours_per_week), 0) AS total_hours "
        "FROM Doctor d "
        "LEFT JOIN Doctor_Patient dp ON d.doctor_id = dp.doctor_id "
        "GROUP BY d.doctor_id, d.full_name, d.specialization "
        "ORDER BY patient_count DESC", fetch=True)

def report_revenue_by_month():
    return execute_query(
        "SELECT DATE_FORMAT(a.appointment_date, '%Y-%m') AS month, "
        "COUNT(pay.payment_id) AS total_payments, "
        "SUM(pay.amount) AS total_revenue "
        "FROM Payment pay "
        "JOIN Appointment a ON pay.appointment_id = a.appointment_id "
        "WHERE pay.payment_status = 'Paid' "
        "GROUP BY month ORDER BY month DESC", fetch=True)

def report_appointments_by_status():
    return execute_query(
        "SELECT status, COUNT(*) AS count FROM Appointment "
        "GROUP BY status ORDER BY count DESC", fetch=True)

def report_department_load():
    return execute_query(
        "SELECT dep.department_name, "
        "COUNT(DISTINCT d.doctor_id) AS doctor_count, "
        "COUNT(DISTINCT n.nurse_id) AS nurse_count, "
        "COUNT(DISTINCT a.appointment_id) AS appointment_count "
        "FROM Department dep "
        "LEFT JOIN Doctor d ON dep.department_id = d.department_id "
        "LEFT JOIN Nurse n ON dep.department_id = n.department_id "
        "LEFT JOIN Appointment a ON d.doctor_id = a.doctor_id "
        "GROUP BY dep.department_id, dep.department_name "
        "ORDER BY appointment_count DESC", fetch=True)

def report_unpaid_summary():
    return execute_query(
        "SELECT p.full_name AS patient, d.full_name AS doctor, "
        "a.appointment_date, a.status "
        "FROM Appointment a "
        "JOIN Patient p ON a.patient_id = p.patient_id "
        "JOIN Doctor d ON a.doctor_id = d.doctor_id "
        "LEFT JOIN Payment pay ON a.appointment_id = pay.appointment_id "
        "WHERE pay.payment_id IS NULL "
        "ORDER BY a.appointment_date", fetch=True)


# ── Dropdown helpers (used by all windows) ────────────────────────────────────

def dropdown_patients():
    rows = execute_query(
        "SELECT patient_id, full_name FROM Patient ORDER BY full_name", fetch=True)
    return {f"{r['patient_id']} – {r['full_name']}": r['patient_id'] for r in rows}

def dropdown_doctors():
    rows = execute_query(
        "SELECT doctor_id, full_name, specialization FROM Doctor ORDER BY full_name",
        fetch=True)
    return {f"{r['doctor_id']} – {r['full_name']} ({r['specialization']})": r['doctor_id']
            for r in rows}

def dropdown_departments():
    rows = execute_query(
        "SELECT department_id, department_name FROM Department ORDER BY department_name",
        fetch=True)
    return {f"{r['department_id']} – {r['department_name']}": r['department_id']
            for r in rows}

def dropdown_rooms(available_only=False):
    rows = get_all_rooms(available_only=available_only)
    return {f"{r['room_id']} – {r['room_type']} ({r['availability_status']})": r['room_id']
            for r in rows}

def dropdown_medications():
    rows = get_all_medications()
    return {f"{r['medication_id']} – {r['medication_name']}": r['medication_id']
            for r in rows}

def dropdown_appointments(completed_only=False):
    query = ("SELECT a.appointment_id, p.full_name, a.appointment_date "
             "FROM Appointment a "
             "JOIN Patient p ON a.patient_id = p.patient_id")
    if completed_only:
        query += " WHERE a.status = 'Completed'"
    query += " ORDER BY a.appointment_date DESC"
    rows = execute_query(query, fetch=True)
    return {f"{r['appointment_id']} – {r['full_name']} ({r['appointment_date']})": r['appointment_id']
            for r in rows}

def dropdown_scans():
    rows = execute_query(
        "SELECT rs.scan_id, p.full_name, rs.scan_type, rs.scan_date "
        "FROM Radiology_Scan rs "
        "JOIN Patient p ON rs.patient_id = p.patient_id "
        "ORDER BY rs.scan_date DESC", fetch=True)
    return {f"{r['scan_id']} – {r['full_name']} ({r['scan_type']}, {r['scan_date']})": r['scan_id']
            for r in rows}

def dropdown_radiologists():
    rows = execute_query(
        "SELECT doctor_id, full_name FROM Doctor WHERE specialization LIKE '%Radiology%' "
        "ORDER BY full_name", fetch=True)
    return {f"{r['doctor_id']} – {r['full_name']}": r['doctor_id']
            for r in rows}

def get_all_reports(search=""):
    return execute_query(
        "SELECT rp.report_id, rs.scan_id, p.full_name AS patient, "
        "rs.scan_type, rp.report_date, d.full_name AS radiologist, "
        "rp.findings, d.doctor_id AS radiologist_id "
        "FROM Report rp "
        "JOIN Radiology_Scan rs ON rp.scan_id = rs.scan_id "
        "JOIN Patient p ON rs.patient_id = p.patient_id "
        "JOIN Doctor d ON rp.doctor_id = d.doctor_id "
        "WHERE p.full_name LIKE %s OR rs.scan_type LIKE %s "
        "ORDER BY rp.report_date DESC",
        (f"%{search}%", f"%{search}%"), fetch=True)

def add_report(scan_id, radiologist_id, report_date, findings):
    return execute_query(
        "INSERT INTO Report (scan_id, doctor_id, report_date, findings) "
        "VALUES (%s, %s, %s, %s)",
        (scan_id, radiologist_id, report_date, findings))

def update_report(report_id, scan_id, radiologist_id, report_date, findings):
    execute_query(
        "UPDATE Report SET scan_id=%s, doctor_id=%s, report_date=%s, findings=%s "
        "WHERE report_id=%s",
        (scan_id, radiologist_id, report_date, findings, report_id))

def delete_report(report_id):
    execute_query("DELETE FROM Report WHERE report_id=%s", (report_id,))