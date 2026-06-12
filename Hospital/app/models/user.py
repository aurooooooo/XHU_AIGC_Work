from models.db import get_db

class UserModel:
    def __init__(self, row):
        self.id = row["id"]
        self.username = row["username"]
        self.password = row["password"]
        self.name = row["name"]
        self.phone = row["phone"]
        self.role_id = row["role_id"]
        self.patient_id = row["patient_id"] if "patient_id" in row.keys() else None
        self.created_at = row["created_at"]
        self.updated_at = row["updated_at"]
    
    def to_dict(self):
        role_name = "user"
        if self.role_id == 1:
            role_name = "admin"
        elif self.role_id == 3:
            role_name = "doctor"
        return {
            "id": self.id,
            "username": self.username,
            "name": self.name,
            "phone": self.phone,
            "role_id": self.role_id,
            "patient_id": self.patient_id,
            "role_name": role_name,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def get_by_id(user_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        return UserModel(row) if row else None
    
    @staticmethod
    def get_by_username(username):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        return UserModel(row) if row else None
    
    @staticmethod
    def get_list(page, limit):
        conn = get_db()
        cursor = conn.cursor()
        offset = (page - 1) * limit
        cursor.execute("SELECT * FROM users LIMIT ? OFFSET ?", (limit, offset))
        rows = cursor.fetchall()
        conn.close()
        return [UserModel(row) for row in rows]
    
    @staticmethod
    def get_count():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    @staticmethod
    def create(username, password, name, phone=None, role_id=2):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password, name, phone, role_id) VALUES (?, ?, ?, ?, ?)",
                      (username, password, name, phone, role_id))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return UserModel.get_by_id(user_id)
    
    @staticmethod
    def update(user_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ["username", "password", "name", "phone", "role_id", "patient_id"]:
                fields.append(f"{key} = ?")
                values.append(value)
        values.append(user_id)
        if fields:
            fields.append("updated_at = CURRENT_TIMESTAMP")
            cursor.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = ?", tuple(values))
            conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def delete(user_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        return True
