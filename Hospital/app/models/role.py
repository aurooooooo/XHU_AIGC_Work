from models.db import get_db

class RoleModel:
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.description = row["description"]
        self.created_at = row["created_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at
        }
    
    @staticmethod
    def get_by_id(role_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM roles WHERE id = ?", (role_id,))
        row = cursor.fetchone()
        conn.close()
        return RoleModel(row) if row else None
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM roles")
        rows = cursor.fetchall()
        conn.close()
        return [RoleModel(row) for row in rows]
    
    @staticmethod
    def create(name, description=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO roles (name, description) VALUES (?, ?)", (name, description))
        conn.commit()
        role_id = cursor.lastrowid
        conn.close()
        return RoleModel.get_by_id(role_id)
    
    @staticmethod
    def update(role_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ["name", "description"]:
                fields.append(f"{key} = ?")
                values.append(value)
        values.append(role_id)
        if fields:
            cursor.execute(f"UPDATE roles SET {', '.join(fields)} WHERE id = ?", tuple(values))
            conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def delete(role_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM roles WHERE id = ?", (role_id,))
        conn.commit()
        conn.close()
        return True
