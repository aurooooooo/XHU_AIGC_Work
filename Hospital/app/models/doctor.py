from models.db import get_db

class DoctorModel:
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.department_id = row["department_id"]
        self.title = row["title"]
        self.phone = row["phone"]
        self.specialty = row["specialty"]
        self.fee = row["fee"] if "fee" in row.keys() else 50
        self.status = row["status"] if "status" in row.keys() else "active"
        self.created_at = row["created_at"]
    
    def to_dict(self):
        # 获取科室名称
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM departments WHERE id = ?", (self.department_id,))
        dept_row = cursor.fetchone()
        department_name = dept_row["name"] if dept_row else ""
        conn.close()
        
        # 状态文本映射
        status_map = {
            "active": "在职",
            "on_leave": "休息",
            "resigned": "离职"
        }
        
        return {
            "id": self.id,
            "name": self.name,
            "department_id": self.department_id,
            "department_name": department_name,
            "title": self.title,
            "phone": self.phone,
            "specialty": self.specialty,
            "fee": self.fee,
            "status": self.status,
            "status_text": status_map.get(self.status, self.status),
            "created_at": self.created_at
        }
    
    @staticmethod
    def get_by_name(name):
        if not name:
            return None
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM doctors WHERE name = ?", (name,))
        row = cursor.fetchone()
        conn.close()
        return DoctorModel(row) if row else None

    @staticmethod
    def get_by_id(doctor_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,))
        row = cursor.fetchone()
        conn.close()
        return DoctorModel(row) if row else None
    
    @staticmethod
    def get_list(page, limit, department_id=""):
        conn = get_db()
        cursor = conn.cursor()
        offset = (page - 1) * limit
        query = "SELECT * FROM doctors WHERE 1=1"
        params = []
        if department_id:
            query += " AND department_id = ?"
            params.append(department_id)
        query += " LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return [DoctorModel(row) for row in rows]
    
    @staticmethod
    def get_count(department_id=""):
        conn = get_db()
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM doctors WHERE 1=1"
        params = []
        if department_id:
            query += " AND department_id = ?"
            params.append(department_id)
        cursor.execute(query, tuple(params))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    @staticmethod
    def create(name, department_id, title="", phone="", specialty="", fee=50):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO doctors (name, department_id, title, phone, specialty, fee) VALUES (?, ?, ?, ?, ?, ?)",
                      (name, department_id, title, phone, specialty, fee))
        conn.commit()
        doctor_id = cursor.lastrowid
        conn.close()
        return DoctorModel.get_by_id(doctor_id)
    
    @staticmethod
    def update(doctor_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ["name", "department_id", "title", "phone", "specialty", "fee", "status"]:
                fields.append(f"{key} = ?")
                values.append(value)
        values.append(doctor_id)
        if fields:
            cursor.execute(f"UPDATE doctors SET {', '.join(fields)} WHERE id = ?", tuple(values))
            conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def delete(doctor_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def get_by_department(department_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM doctors WHERE department_id = ?", (department_id,))
        rows = cursor.fetchall()
        conn.close()
        return [DoctorModel(row) for row in rows]
    
    @staticmethod
    def get_current_doctors():
        import time
        conn = get_db()
        cursor = conn.cursor()
        today = time.strftime("%Y-%m-%d")
        cursor.execute('''
            SELECT DISTINCT d.* FROM doctors d
            JOIN schedules s ON d.id = s.doctor_id
            WHERE s.work_date = ? AND s.status = 'available'
        ''', (today,))
        rows = cursor.fetchall()
        conn.close()
        return [DoctorModel(row) for row in rows]
