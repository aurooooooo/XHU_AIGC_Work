from models.db import get_db
import time

class PaymentModel:
    def __init__(self, row):
        self.id = row["id"]
        self.order_no = row["order_no"]
        self.appointment_id = row["appointment_id"]
        self.amount = row["amount"]
        self.pay_type = row["pay_type"]
        self.pay_status = row["pay_status"]
        self.transaction_id = row["transaction_id"]
        self.refund_status = row["refund_status"]
        self.refund_amount = row["refund_amount"]
        self.created_at = row["created_at"]
        self.updated_at = row["updated_at"]
    
    def to_dict(self):
        return {
            "id": self.id,
            "order_no": self.order_no,
            "appointment_id": self.appointment_id,
            "amount": self.amount,
            "pay_type": self.pay_type,
            "pay_status": self.pay_status,
            "transaction_id": self.transaction_id,
            "refund_status": self.refund_status,
            "refund_amount": self.refund_amount,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def create(order_no, appointment_id, amount, pay_type="wechat"):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO payments (order_no, appointment_id, amount, pay_type) VALUES (?, ?, ?, ?)",
                      (order_no, appointment_id, amount, pay_type))
        conn.commit()
        payment_id = cursor.lastrowid
        conn.close()
        return PaymentModel.get_by_id(payment_id)
    
    @staticmethod
    def get_by_id(payment_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM payments WHERE id = ?", (payment_id,))
        row = cursor.fetchone()
        conn.close()
        return PaymentModel(row) if row else None
    
    @staticmethod
    def get_by_order_no(order_no):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM payments WHERE order_no = ?", (order_no,))
        row = cursor.fetchone()
        conn.close()
        return PaymentModel(row) if row else None
    
    @staticmethod
    def update_status(order_no, pay_status, transaction_id=""):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE payments SET pay_status = ?, transaction_id = ?, updated_at = CURRENT_TIMESTAMP WHERE order_no = ?",
                      (pay_status, transaction_id, order_no))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def refund(order_no, refund_amount):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE payments SET refund_status = 'refunded', refund_amount = ?, updated_at = CURRENT_TIMESTAMP WHERE order_no = ?",
                      (refund_amount, order_no))
        conn.commit()
        conn.close()
        return True
