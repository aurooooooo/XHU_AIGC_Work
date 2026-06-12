from models.db import get_db
import time
import uuid

class AppointmentModel:
    def __init__(self, row):
        self.id = row["id"]
        self.patient_id = row["patient_id"]
        self.doctor_id = row["doctor_id"]
        self.schedule_id = row["schedule_id"]
        self.appt_date = row["appt_date"]
        self.status = row["status"]
        self.payment_status = row["payment_status"]
        self.order_no = row["order_no"]
        self.amount = row["amount"]
        self.pre_hold_expire_time = row["pre_hold_expire_time"]
        self.notes = row["notes"]
        self.checked_in = row["checked_in"]
        self.queue_number = row["queue_number"]
        self.created_at = row["created_at"]
        self.updated_at = row["updated_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "schedule_id": self.schedule_id,
            "appt_date": self.appt_date,
            "status": self.status,
            "payment_status": self.payment_status,
            "order_no": self.order_no,
            "amount": self.amount,
            "pre_hold_expire_time": self.pre_hold_expire_time,
            "notes": self.notes,
            "checked_in": self.checked_in,
            "queue_number": self.queue_number,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def get_by_id(appt_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM appointments WHERE id = ?", (appt_id,))
        row = cursor.fetchone()
        conn.close()
        return AppointmentModel(row) if row else None
    
    @staticmethod
    def get_by_order_no(order_no):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM appointments WHERE order_no = ?", (order_no,))
        row = cursor.fetchone()
        conn.close()
        return AppointmentModel(row) if row else None
    
    @staticmethod
    def get_list(page, limit, patient_id="", doctor_id="", status="", order_no=""):
        conn = get_db()
        cursor = conn.cursor()
        offset = (page - 1) * limit
        query = "SELECT * FROM appointments WHERE 1=1"
        params = []
        if patient_id:
            query += " AND patient_id = ?"
            params.append(patient_id)
        if doctor_id:
            query += " AND doctor_id = ?"
            params.append(doctor_id)
        if status:
            query += " AND status = ?"
            params.append(status)
        if order_no:
            query += " AND order_no = ?"
            params.append(order_no)
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return [AppointmentModel(row) for row in rows]
    
    @staticmethod
    def has_active_appointment(patient_id, doctor_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM appointments WHERE patient_id = ? AND doctor_id = ? AND status IN ('confirmed', 'pending_payment')",
            (patient_id, doctor_id),
        )
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0

    @staticmethod
    def has_confirmed_appointment(patient_id, doctor_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM appointments WHERE patient_id = ? AND doctor_id = ? AND status = 'confirmed'",
            (patient_id, doctor_id),
        )
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0

    @staticmethod
    def get_confirmed_patients(doctor_id=""):
        conn = get_db()
        cursor = conn.cursor()
        query = """
            SELECT DISTINCT p.id, p.name, p.phone
            FROM patients p
            INNER JOIN appointments a ON p.id = a.patient_id
            WHERE a.status = 'confirmed'
        """
        params = []
        if doctor_id:
            query += " AND a.doctor_id = ?"
            params.append(doctor_id)
        query += " ORDER BY p.name"
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return [{"id": row["id"], "name": row["name"], "phone": row["phone"]} for row in rows]

    @staticmethod
    def get_count(patient_id="", doctor_id="", status="", order_no=""):
        conn = get_db()
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM appointments WHERE 1=1"
        params = []
        if patient_id:
            query += " AND patient_id = ?"
            params.append(patient_id)
        if doctor_id:
            query += " AND doctor_id = ?"
            params.append(doctor_id)
        if status:
            query += " AND status = ?"
            params.append(status)
        if order_no:
            query += " AND order_no = ?"
            params.append(order_no)
        cursor.execute(query, tuple(params))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    @staticmethod
    def generate_order_no():
        timestamp = str(int(time.time()))
        random_str = str(uuid.uuid4()).replace("-", "")[:8]
        return f"ORD{timestamp}{random_str}"
    
    @staticmethod
    def create_pre_hold(patient_id, doctor_id, schedule_id, appt_date, amount=0.0):
        from models.schedule import ScheduleModel
        
        if not ScheduleModel.check_available(schedule_id):
            return None, "号源已满"
        
        ScheduleModel.increment_pre_hold(schedule_id)
        
        order_no = AppointmentModel.generate_order_no()
        expire_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() + 15 * 60))
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO appointments (patient_id, doctor_id, schedule_id, appt_date, status, payment_status, order_no, amount, pre_hold_expire_time) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (patient_id, doctor_id, schedule_id, appt_date, "pending_payment", "unpaid", order_no, amount, expire_time))
        conn.commit()
        appt_id = cursor.lastrowid
        conn.close()
        
        return AppointmentModel.get_by_id(appt_id), None
    
    @staticmethod
    def confirm_payment(order_no):
        from models.schedule import ScheduleModel
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM appointments WHERE order_no = ?", (order_no,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False, "订单不存在"
        
        appt = AppointmentModel(row)
        
        if appt.status != "pending_payment":
            conn.close()
            return False, "订单状态不正确"
        
        if appt.payment_status != "unpaid":
            conn.close()
            return False, "支付状态不正确"
        
        current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        if current_time > appt.pre_hold_expire_time:
            ScheduleModel.decrement_pre_hold(appt.schedule_id)
            cursor.execute("UPDATE appointments SET status = 'expired', updated_at = CURRENT_TIMESTAMP WHERE order_no = ?", (order_no,))
            conn.commit()
            conn.close()
            return False, "预约已过期"
        
        ScheduleModel.increment_current_num(appt.schedule_id)
        cursor.execute("UPDATE appointments SET status = 'confirmed', payment_status = 'paid', updated_at = CURRENT_TIMESTAMP WHERE order_no = ?", (order_no,))
        conn.commit()
        conn.close()
        
        return True, "支付成功"
    
    @staticmethod
    def cancel_pre_hold(order_no):
        from models.schedule import ScheduleModel
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM appointments WHERE order_no = ?", (order_no,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False, "订单不存在"
        
        appt = AppointmentModel(row)
        
        if appt.status == "confirmed":
            conn.close()
            return False, "订单已支付，无法取消"
        
        ScheduleModel.decrement_pre_hold(appt.schedule_id)
        cursor.execute("UPDATE appointments SET status = 'cancelled', updated_at = CURRENT_TIMESTAMP WHERE order_no = ?", (order_no,))
        conn.commit()
        conn.close()
        
        return True, "取消成功"
    
    @staticmethod
    def check_in(appt_id):
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM appointments WHERE id = ?", (appt_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return False, "预约不存在"
        
        appt = AppointmentModel(row)
        if appt.status != "confirmed":
            conn.close()
            return False, "预约状态不正确"
        
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE schedule_id = ? AND checked_in = 1 AND queue_number IS NOT NULL", (appt.schedule_id,))
        count = cursor.fetchone()[0]
        queue_number = count + 1
        
        cursor.execute("UPDATE appointments SET checked_in = 1, queue_number = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (queue_number, appt_id))
        conn.commit()
        conn.close()
        
        return True, f"取号成功，您的排队号是：{queue_number}"
    
    @staticmethod
    def get_queue_list(schedule_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM appointments WHERE schedule_id = ? AND checked_in = 1 ORDER BY queue_number ASC", (schedule_id,))
        rows = cursor.fetchall()
        conn.close()
        return [AppointmentModel(row) for row in rows]
    
    @staticmethod
    def get_current_patients():
        conn = get_db()
        cursor = conn.cursor()
        today = time.strftime("%Y-%m-%d")
        cursor.execute("SELECT * FROM appointments WHERE appt_date = ? AND checked_in = 1 AND status = 'confirmed' ORDER BY queue_number ASC", (today,))
        rows = cursor.fetchall()
        conn.close()
        return [AppointmentModel(row) for row in rows]
    
    @staticmethod
    def get_waiting_patients():
        conn = get_db()
        cursor = conn.cursor()
        today = time.strftime("%Y-%m-%d")
        cursor.execute("SELECT * FROM appointments WHERE appt_date = ? AND checked_in = 0 AND status = 'confirmed' ORDER BY created_at ASC", (today,))
        rows = cursor.fetchall()
        conn.close()
        return [AppointmentModel(row) for row in rows]
    
    @staticmethod
    def get_today_stats():
        conn = get_db()
        cursor = conn.cursor()
        today = time.strftime("%Y-%m-%d")
        
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE appt_date = ?", (today,))
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE appt_date = ? AND status = 'confirmed'", (today,))
        confirmed = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE appt_date = ? AND checked_in = 1", (today,))
        checked_in = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total": total,
            "confirmed": confirmed,
            "checked_in": checked_in
        }
