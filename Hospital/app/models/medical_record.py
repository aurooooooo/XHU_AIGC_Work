from models.db import get_db

class MedicalRecordModel:
    def __init__(self, row):
        self.id = row["id"]
        self.patient_id = row["patient_id"]
        self.doctor_id = row["doctor_id"]
        self.diagnosis = row["diagnosis"]
        self.treatment = row["treatment"]
        self.notes = row["notes"]
        self.created_at = row["created_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "diagnosis": self.diagnosis,
            "treatment": self.treatment,
            "notes": self.notes,
            "created_at": self.created_at
        }
    
    @staticmethod
    def get_by_id(record_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM medical_records WHERE id = ?", (record_id,))
        row = cursor.fetchone()
        conn.close()
        return MedicalRecordModel(row) if row else None
    
    @staticmethod
    def get_by_patient(patient_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM medical_records WHERE patient_id = ? ORDER BY created_at DESC", (patient_id,))
        rows = cursor.fetchall()
        conn.close()
        return [MedicalRecordModel(row) for row in rows]
    
    @staticmethod
    def get_list(page, limit, patient_id="", doctor_id=""):
        conn = get_db()
        cursor = conn.cursor()
        offset = (page - 1) * limit
        query = "SELECT * FROM medical_records WHERE 1=1"
        params = []
        if patient_id:
            query += " AND patient_id = ?"
            params.append(patient_id)
        if doctor_id:
            query += " AND doctor_id = ?"
            params.append(doctor_id)
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return [MedicalRecordModel(row) for row in rows]
    
    @staticmethod
    def get_count(patient_id="", doctor_id=""):
        conn = get_db()
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM medical_records WHERE 1=1"
        params = []
        if patient_id:
            query += " AND patient_id = ?"
            params.append(patient_id)
        if doctor_id:
            query += " AND doctor_id = ?"
            params.append(doctor_id)
        cursor.execute(query, tuple(params))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    @staticmethod
    def create(patient_id, doctor_id, diagnosis="", treatment="", notes=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO medical_records (patient_id, doctor_id, diagnosis, treatment, notes) VALUES (?, ?, ?, ?, ?)",
                      (patient_id, doctor_id, diagnosis, treatment, notes))
        conn.commit()
        record_id = cursor.lastrowid
        conn.close()
        return MedicalRecordModel.get_by_id(record_id)
    
    @staticmethod
    def delete(record_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM medical_records WHERE id = ?", (record_id,))
        conn.commit()
        conn.close()
        return True
