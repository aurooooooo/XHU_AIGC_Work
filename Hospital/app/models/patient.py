from models.db import get_db
from models.user import UserModel

class PatientModel:
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.id_card = row["id_card"]
        self.phone = row["phone"]
        self.gender = row["gender"]
        self.birthday = row["birthday"]
        self.address = row["address"]
        self.balance = row["balance"] if "balance" in row.keys() else 0.0
        self.created_at = row["created_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "id_card": self.id_card,
            "phone": self.phone,
            "gender": self.gender,
            "birthday": self.birthday,
            "address": self.address,
            "balance": self.balance,
            "created_at": self.created_at
        }
    
    @staticmethod
    def get_by_id(patient_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
        row = cursor.fetchone()
        conn.close()
        return PatientModel(row) if row else None
    
    @staticmethod
    def get_list(page, limit, name="", id_card=""):
        conn = get_db()
        cursor = conn.cursor()
        offset = (page - 1) * limit
        query = "SELECT * FROM patients WHERE 1=1"
        params = []
        if name:
            query += " AND name LIKE ?"
            params.append(f"%{name}%")
        if id_card:
            query += " AND id_card LIKE ?"
            params.append(f"%{id_card}%")
        query += " LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return [PatientModel(row) for row in rows]
    
    @staticmethod
    def get_count(name="", id_card=""):
        conn = get_db()
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM patients WHERE 1=1"
        params = []
        if name:
            query += " AND name LIKE ?"
            params.append(f"%{name}%")
        if id_card:
            query += " AND id_card LIKE ?"
            params.append(f"%{id_card}%")
        cursor.execute(query, tuple(params))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    @staticmethod
    def create(name, id_card, phone=None, gender="", birthday="", address=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO patients (name, id_card, phone, gender, birthday, address) VALUES (?, ?, ?, ?, ?, ?)",
                      (name, id_card, phone, gender, birthday, address))
        conn.commit()
        patient_id = cursor.lastrowid
        conn.close()
        return PatientModel.get_by_id(patient_id)
    
    @staticmethod
    def update(patient_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ["name", "id_card", "phone", "gender", "birthday", "address"]:
                fields.append(f"{key} = ?")
                values.append(value)
        values.append(patient_id)
        if fields:
            cursor.execute(f"UPDATE patients SET {', '.join(fields)} WHERE id = ?", tuple(values))
            conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def get_by_id_card(id_card):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE id_card = ?", (id_card,))
        row = cursor.fetchone()
        conn.close()
        return PatientModel(row) if row else None

    @staticmethod
    def get_by_phone(phone):
        if not phone:
            return None
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE phone = ? LIMIT 1", (phone,))
        row = cursor.fetchone()
        conn.close()
        return PatientModel(row) if row else None

    @staticmethod
    def get_or_create_by_user(user):
        if user.patient_id:
            patient = PatientModel.get_by_id(user.patient_id)
            if patient:
                return patient

        id_card = f"U{user.id:08d}"
        patient = PatientModel.get_by_id_card(id_card)
        if not patient:
            patient = PatientModel.create(user.name, id_card, user.phone)

        if user.patient_id != patient.id:
            UserModel.update(user.id, patient_id=patient.id)
            user.patient_id = patient.id

        return patient
    
    @staticmethod
    def delete(patient_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def get_balance(patient_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM patients WHERE id = ?", (patient_id,))
        row = cursor.fetchone()
        conn.close()
        return row["balance"] if row else 0.0
    
    @staticmethod
    def add_balance(patient_id, amount):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE patients SET balance = balance + ? WHERE id = ?", (amount, patient_id))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def deduct_balance(patient_id, amount):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM patients WHERE id = ?", (patient_id,))
        row = cursor.fetchone()
        if not row or row["balance"] < amount:
            conn.close()
            return False
        cursor.execute("UPDATE patients SET balance = balance - ? WHERE id = ?", (amount, patient_id))
        conn.commit()
        conn.close()
        return True
