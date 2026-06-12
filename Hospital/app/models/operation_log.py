from models.db import get_db
import pytz
from datetime import datetime

class OperationLogModel:
    def __init__(self, row):
        self.id = row["id"]
        self.user_id = row["user_id"]
        self.username = row["username"]
        self.action = row["action"]
        self.module = row["module"]
        self.target_id = row["target_id"]
        self.detail = row["detail"]
        self.ip_address = row["ip_address"]
        self.created_at = row["created_at"]
    
    def to_dict(self):
        # 转换为东8区时间
        try:
            # 尝试解析时间字符串
            if self.created_at:
                # 处理不同的时间格式
                if isinstance(self.created_at, str):
                    try:
                        dt = datetime.strptime(self.created_at, "%Y-%m-%d %H:%M:%S")
                    except:
                        try:
                            dt = datetime.fromisoformat(self.created_at)
                        except:
                            dt = datetime.strptime(self.created_at, "%Y-%m-%d %H:%M:%S.%f")
                
                # 设置为东8区时间显示
                tz = pytz.timezone('Asia/Shanghai')
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=pytz.utc).astimezone(tz)
                else:
                    dt = dt.astimezone(tz)
                
                formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
            else:
                formatted_time = ""
        except:
            formatted_time = self.created_at if self.created_at else ""
        
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.username,
            "action": self.action,
            "module": self.module,
            "target_id": self.target_id,
            "detail": self.detail,
            "ip_address": self.ip_address,
            "created_at": formatted_time
        }
    
    @staticmethod
    def create(user_id, username, action, module, target_id=0, detail="", ip_address=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO operation_logs (user_id, username, action, module, target_id, detail, ip_address) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (user_id, username, action, module, target_id, detail, ip_address))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def get_list(page, limit, module="", user_id="", action=""):
        conn = get_db()
        cursor = conn.cursor()
        offset = (page - 1) * limit
        query = "SELECT * FROM operation_logs WHERE 1=1"
        params = []
        if module:
            query += " AND module = ?"
            params.append(module)
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        if action:
            query += " AND action = ?"
            params.append(action)
        query += " ORDER BY id DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return [OperationLogModel(row) for row in rows]
    
    @staticmethod
    def get_count(module="", user_id="", action=""):
        conn = get_db()
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM operation_logs WHERE 1=1"
        params = []
        if module:
            query += " AND module = ?"
            params.append(module)
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        if action:
            query += " AND action = ?"
            params.append(action)
        cursor.execute(query, tuple(params))
        count = cursor.fetchone()[0]
        conn.close()
        return count
