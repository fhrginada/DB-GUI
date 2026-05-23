create database Project;
use Project;

CREATE TABLE Hospital (
    hospital_id INT PRIMARY KEY,
    hospital_name VARCHAR(100)
);

CREATE TABLE Department (
    department_id INT PRIMARY KEY,
    department_name VARCHAR(100),
    chairman_id INT
);

CREATE TABLE Doctor (
    doctor_id INT PRIMARY KEY,
    full_name VARCHAR(100),
    specialization VARCHAR(100),
    degree VARCHAR(100),
    department_id INT,
    FOREIGN KEY (department_id) REFERENCES Department(department_id)
);

CREATE TABLE Patient (
    patient_id INT PRIMARY KEY,
    full_name VARCHAR(100),
    ssn VARCHAR(20) UNIQUE,
    gender VARCHAR(10),
    birth_date DATE,
    phone VARCHAR(20),
    medical_history TEXT
);

CREATE TABLE Nurse (
    nurse_id INT PRIMARY KEY,
    full_name VARCHAR(100),
    department_id INT,
    FOREIGN KEY (department_id) REFERENCES Department(department_id)
);

CREATE TABLE Room (
    room_id INT PRIMARY KEY,
    room_type VARCHAR(50),
    availability_status VARCHAR(50)
);

CREATE TABLE Appointment (
    appointment_id INT PRIMARY KEY,
    patient_id INT,
    doctor_id INT,
    room_id INT,
    appointment_date DATE,
    status VARCHAR(50),
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (room_id) REFERENCES Room(room_id)
);

CREATE TABLE Payment (
    payment_id INT PRIMARY KEY,
    appointment_id INT,
    amount DECIMAL(10,2),
    payment_status VARCHAR(50),
    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id)
);

CREATE TABLE Radiology_Scan (
    scan_id INT PRIMARY KEY,
    patient_id INT,
    doctor_id INT,
    appointment_id INT,
    room_id INT,
    scan_type VARCHAR(100),
    scan_date DATE,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id),
    FOREIGN KEY (room_id) REFERENCES Room(room_id)
);

CREATE TABLE Report (
    report_id INT PRIMARY KEY,
    scan_id INT,
    doctor_id INT,
    report_details TEXT,
    FOREIGN KEY (scan_id) REFERENCES Radiology_Scan(scan_id),
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id)
);

CREATE TABLE Prescription (
    prescription_id INT PRIMARY KEY,
    patient_id INT,
    doctor_id INT,
    prescription_date DATE,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id)
);

CREATE TABLE Medication (
    medication_id INT PRIMARY KEY,
    medication_name VARCHAR(100)
);

CREATE TABLE Prescription_Medication (
    prescription_id INT,
    medication_id INT,
    dosage VARCHAR(50),
    frequency VARCHAR(50),
    start_date DATE,
    end_date DATE,
    PRIMARY KEY (prescription_id, medication_id),
    FOREIGN KEY (prescription_id) REFERENCES Prescription(prescription_id),
    FOREIGN KEY (medication_id) REFERENCES Medication(medication_id)
);



CREATE TABLE Doctor_Patient (
    doctor_id INT,
    patient_id INT,
    hours_per_week INT,
    PRIMARY KEY (doctor_id, patient_id),
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id)
);

CREATE TABLE Location (
    location_id INT PRIMARY KEY,
    hospital_id INT,
    city VARCHAR(100),
    address VARCHAR(255),
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    FOREIGN KEY (hospital_id) REFERENCES Hospital(hospital_id)
);