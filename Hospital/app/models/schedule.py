from models.db import get_db
import time

class ScheduleModel:
    def __init__(self, row):
        self.id = row["id"]
        self.doctor_id = row["doctor_id"]
        self.work_date = row["work_date"]
        self.session_type = row["session_type"]
        self.start_time = row["start_time"]
        self.end_time = row["end_time"]
        self.max_num = row["max_num"]
        self.current_num = row["current_num"]
        self.pre_hold_num = row["pre_hold_num"]
        self.status = row["status"]
        self.room_number = row["room_number"]
        self.created_at = row["created_at"]
        self.updated_at = row["updated_at"]
    
    def to_dict(self):
        # 获取医生姓名
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM doctors WHERE id = ?", (self.doctor_id,))
        doctor_row = cursor.fetchone()
        doctor_name = doctor_row["name"] if doctor_row else ""
        
        # 时段文本映射
        session_map = {
            "morning": "上午",
            "afternoon": "下午", 
            "evening": "夜诊"
        }
        session_text = session_map.get(self.session_type, self.session_type)
        
        conn.close()
        
        return {
            "id": self.id,
            "doctor_id": self.doctor_id,
            "doctor_name": doctor_name,
            "work_date": self.work_date,
            "session_type": self.session_type,
            "session_text": session_text,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "max_num": self.max_num,
            "current_num": self.current_num,
            "pre_hold_num": self.pre_hold_num,
            "available_num": self.max_num - self.current_num - self.pre_hold_num,
            "status": self.status,
            "room_number": self.room_number,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def get_list(doctor_id="", date=""):
        conn = get_db()
        cursor = conn.cursor()
        query = "SELECT * FROM schedules WHERE 1=1"
        params = []
        if doctor_id:
            query += " AND doctor_id = ?"
            params.append(doctor_id)
        if date:
            query += " AND work_date = ?"
            params.append(date)
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return [ScheduleModel(row) for row in rows]
    
    @staticmethod
    def get_by_id(schedule_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM schedules WHERE id = ?", (schedule_id,))
        row = cursor.fetchone()
        conn.close()
        return ScheduleModel(row) if row else None
    
    @staticmethod
    def create(doctor_id, work_date, session_type, start_time, end_time, max_num=20, room_number=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO schedules (doctor_id, work_date, session_type, start_time, end_time, max_num, room_number) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (doctor_id, work_date, session_type, start_time, end_time, max_num, room_number))
        conn.commit()
        schedule_id = cursor.lastrowid
        conn.close()
        return ScheduleModel.get_by_id(schedule_id)
    
    @staticmethod
    def update(schedule_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ["doctor_id", "work_date", "session_type", "start_time", "end_time", "max_num", "current_num", "pre_hold_num", "status", "room_number"]:
                fields.append(f"{key} = ?")
                values.append(value)
        values.append(schedule_id)
        if fields:
            cursor.execute(f"UPDATE schedules SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", tuple(values))
            conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def increment_pre_hold(schedule_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE schedules SET pre_hold_num = pre_hold_num + 1, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (schedule_id,))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def decrement_pre_hold(schedule_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE schedules SET pre_hold_num = pre_hold_num - 1, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND pre_hold_num > 0", (schedule_id,))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def increment_current_num(schedule_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE schedules SET current_num = current_num + 1, pre_hold_num = pre_hold_num - 1, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (schedule_id,))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def check_available(schedule_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT max_num, current_num, pre_hold_num, status FROM schedules WHERE id = ?", (schedule_id,))
        row = cursor.fetchone()
        conn.close()
        if row and row["status"] == "available":
            return (row["max_num"] - row["current_num"] - row["pre_hold_num"]) > 0
        return False
    
    @staticmethod
    def get_available_count(schedule_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT max_num, current_num, pre_hold_num FROM schedules WHERE id = ?", (schedule_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return row["max_num"] - row["current_num"] - row["pre_hold_num"]
        return 0
    
    @staticmethod
    def increase_max_num(schedule_id, increment):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE schedules SET max_num = max_num + ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (increment, schedule_id))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def get_by_doctor(doctor_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM schedules WHERE doctor_id = ?", (doctor_id,))
        rows = cursor.fetchall()
        conn.close()
        return [ScheduleModel(row) for row in rows]
