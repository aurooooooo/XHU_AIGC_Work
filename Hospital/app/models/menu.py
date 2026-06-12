from models.db import get_db

class MenuModel:
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.path = row["path"]
        self.parent_id = row["parent_id"]
        self.icon = row["icon"]
        self.sort = row["sort"]
        self.created_at = row["created_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "path": self.path,
            "parent_id": self.parent_id,
            "icon": self.icon,
            "sort": self.sort,
            "created_at": self.created_at,
            "children": []
        }
    
    @staticmethod
    def get_by_id(menu_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM menus WHERE id = ?", (menu_id,))
        row = cursor.fetchone()
        conn.close()
        return MenuModel(row) if row else None
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM menus ORDER BY sort")
        rows = cursor.fetchall()
        conn.close()
        return [MenuModel(row) for row in rows]
    
    @staticmethod
    def get_tree():
        menus = MenuModel.get_all()
        menu_dict = {menu.id: menu.to_dict() for menu in menus}
        result = []
        for menu in menus:
            menu_dict[menu.id]["children"] = []
            if menu.parent_id == 0:
                result.append(menu_dict[menu.id])
            else:
                if menu.parent_id in menu_dict:
                    menu_dict[menu.parent_id]["children"].append(menu_dict[menu.id])
        return result
    
    @staticmethod
    def create(name, path="", parent_id=0, icon="", sort=0):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO menus (name, path, parent_id, icon, sort) VALUES (?, ?, ?, ?, ?)",
                      (name, path, parent_id, icon, sort))
        conn.commit()
        menu_id = cursor.lastrowid
        conn.close()
        return MenuModel.get_by_id(menu_id)
    
    @staticmethod
    def update(menu_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ["name", "path", "parent_id", "icon", "sort"]:
                fields.append(f"{key} = ?")
                values.append(value)
        values.append(menu_id)
        if fields:
            cursor.execute(f"UPDATE menus SET {', '.join(fields)} WHERE id = ?", tuple(values))
            conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def delete(menu_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM menus WHERE id = ? OR parent_id = ?", (menu_id, menu_id))
        conn.commit()
        conn.close()
        return True
