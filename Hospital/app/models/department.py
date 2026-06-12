from models.db import get_db

class DepartmentModel:
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.description = row["description"]
        self.location = row["location"]
        self.created_at = row["created_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "location": self.location,
            "created_at": self.created_at
        }
    
    @staticmethod
    def get_by_id(dept_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM departments WHERE id = ?", (dept_id,))
        row = cursor.fetchone()
        conn.close()
        return DepartmentModel(row) if row else None
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM departments")
        rows = cursor.fetchall()
        conn.close()
        return [DepartmentModel(row) for row in rows]
    
    @staticmethod
    def create(name, description="", location=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO departments (name, description, location) VALUES (?, ?, ?)",
                      (name, description, location))
        conn.commit()
        dept_id = cursor.lastrowid
        conn.close()
        return DepartmentModel.get_by_id(dept_id)
    
    @staticmethod
    def update(dept_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ["name", "description", "location"]:
                fields.append(f"{key} = ?")
                values.append(value)
        values.append(dept_id)
        if fields:
            cursor.execute(f"UPDATE departments SET {', '.join(fields)} WHERE id = ?", tuple(values))
            conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def delete(dept_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM departments WHERE id = ?", (dept_id,))
        conn.commit()
        conn.close()
        return True
