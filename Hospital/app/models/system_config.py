from models.db import get_db

class SystemConfigModel:
    def __init__(self, row):
        self.id = row["id"]
        self.key = row["key"]
        self.value = row["value"]
        self.description = row["description"]
        self.updated_at = row["updated_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "description": self.description,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM system_configs")
        rows = cursor.fetchall()
        conn.close()
        return [SystemConfigModel(row) for row in rows]
    
    @staticmethod
    def get_by_key(key):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM system_configs WHERE key = ?", (key,))
        row = cursor.fetchone()
        conn.close()
        return SystemConfigModel(row) if row else None
    
    @staticmethod
    def set(key, value, description=""):
        conn = get_db()
        cursor = conn.cursor()
        existing = SystemConfigModel.get_by_key(key)
        if existing:
            cursor.execute("UPDATE system_configs SET value = ?, description = ?, updated_at = CURRENT_TIMESTAMP WHERE key = ?",
                          (value, description, key))
        else:
            cursor.execute("INSERT INTO system_configs (key, value, description) VALUES (?, ?, ?)",
                          (key, value, description))
        conn.commit()
        conn.close()
        return True
