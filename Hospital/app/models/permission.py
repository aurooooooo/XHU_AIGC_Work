from models.db import get_db

class PermissionModel:
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.code = row["code"]
        self.description = row["description"]
        self.created_at = row["created_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "created_at": self.created_at
        }
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM permissions")
        rows = cursor.fetchall()
        conn.close()
        return [PermissionModel(row) for row in rows]
    
    @staticmethod
    def create(name, code, description=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO permissions (name, code, description) VALUES (?, ?, ?)",
                      (name, code, description))
        conn.commit()
        perm_id = cursor.lastrowid
        conn.close()
        return PermissionModel.get_by_id(perm_id)
    
    @staticmethod
    def get_by_id(perm_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM permissions WHERE id = ?", (perm_id,))
        row = cursor.fetchone()
        conn.close()
        return PermissionModel(row) if row else None
