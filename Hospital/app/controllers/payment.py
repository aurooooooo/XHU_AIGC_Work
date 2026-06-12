from tornado.web import authenticated
from controllers.base import BaseHandler
from utils.permissions import is_regular_user
from models.appointment import AppointmentModel
from models.patient import PatientModel
from models.operation_log import OperationLogModel
import sqlite3
import time
import uuid

class PaymentHandler(BaseHandler):
    @authenticated
    def get(self, payment_id=None):
        if payment_id:
            # 获取支付详情
            payment = self.get_payment_by_id(payment_id)
            if payment:
                self.write_json({"code": 0, "data": payment})
            else:
                self.write_json({"code": -1, "message": "支付记录不存在"}, 404)
        else:
            # 获取支付列表
            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 10))
            order_no = self.get_argument("order_no", "")
            patient_id = self.get_argument("patient_id", "")
            status = self.get_argument("status", "")
            user = self.get_logged_in_user()
            if is_regular_user(user):
                patient = PatientModel.get_or_create_by_user(user)
                patient_id = str(patient.id)
            
            payments = self.get_payment_list(page, limit, order_no, patient_id, status)
            total = self.get_payment_count(order_no, patient_id, status)
            
            self.write_json({"code": 0, "data": payments, "total": total})
    
    def get_payment_by_id(self, payment_id):
        conn = self.get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM payments WHERE id = ?", (payment_id,))
        row = cursor.fetchone()
        conn.close()
        return row if row else None

    def get_payment_by_order_no(self, order_no):
        conn = self.get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM payments WHERE order_no = ?", (order_no,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def _normalize_payment_row(self, row):
        data = dict(row)
        if data.get("total_amount") is None and data.get("amount") is not None:
            data["total_amount"] = float(data["amount"])
        if data.get("personal_amount") is None:
            data["personal_amount"] = float(data.get("total_amount") or 0)
        if data.get("insurance_amount") is None:
            data["insurance_amount"] = 0.0
        if not data.get("status"):
            if data.get("refund_status") == "refunded":
                data["status"] = "refunded"
            elif data.get("pay_status") in ("paid", "completed"):
                data["status"] = "completed"
            else:
                data["status"] = data.get("pay_status") or "completed"
        if not data.get("pay_method"):
            data["pay_method"] = data.get("pay_type") or ""
        data["total_amount"] = float(data.get("total_amount") or 0)
        data["personal_amount"] = float(data.get("personal_amount") or 0)
        data["insurance_amount"] = float(data.get("insurance_amount") or 0)
        return data

    def _enrich_payment_rows(self, rows):
        result = []
        for row in rows:
            data = self._normalize_payment_row(row)
            patient = None
            if data.get("patient_id"):
                patient = PatientModel.get_by_id(data["patient_id"])
            if not patient and data.get("appointment_id"):
                appt = AppointmentModel.get_by_id(data["appointment_id"])
                if appt:
                    patient = PatientModel.get_by_id(appt.patient_id)
                    data["patient_id"] = appt.patient_id
            if patient:
                data["patient_name"] = patient.name
            result.append(data)
        return result

    def _query_payment_rows(self, order_no="", patient_id="", status=""):
        conn = self.get_db()
        cursor = conn.cursor()
        query = "SELECT * FROM payments WHERE 1=1"
        params = []

        if order_no:
            query += " AND order_no = ?"
            params.append(order_no)
        if patient_id:
            query += " AND patient_id = ?"
            params.append(patient_id)
        if status == "completed":
            query += " AND (status = 'completed' OR (status IS NULL AND (pay_status IN ('paid', 'completed') OR pay_status IS NULL) AND (refund_status IS NULL OR refund_status != 'refunded')))"
        elif status == "refunded":
            query += " AND (status = 'refunded' OR refund_status = 'refunded')"
        elif status:
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY created_at DESC"
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_payment_list(self, page, limit, order_no="", patient_id="", status=""):
        if status == "pending_payment":
            return self.get_pending_payment_list(page, limit, order_no, patient_id)

        if status == "":
            pending = self.get_pending_payment_list(1, 1000, order_no, patient_id)
            paid = self._enrich_payment_rows(self._query_payment_rows(order_no, patient_id, ""))
            merged = pending + paid
            merged.sort(key=lambda item: item.get("created_at") or "", reverse=True)
            offset = (page - 1) * limit
            return merged[offset:offset + limit]

        offset = (page - 1) * limit
        rows = self._query_payment_rows(order_no, patient_id, status)
        enriched = self._enrich_payment_rows(rows)
        return enriched[offset:offset + limit]

    def get_payment_count(self, order_no="", patient_id="", status=""):
        if status == "pending_payment":
            return AppointmentModel.get_count(patient_id, "", "pending_payment", order_no)

        if status == "":
            pending_count = AppointmentModel.get_count(patient_id, "", "pending_payment", order_no)
            paid_rows = self._query_payment_rows(order_no, patient_id, "")
            return pending_count + len(paid_rows)

        rows = self._query_payment_rows(order_no, patient_id, status)
        return len(rows)

    def get_pending_payment_list(self, page, limit, order_no="", patient_id=""):
        from models.doctor import DoctorModel
        from models.schedule import ScheduleModel

        appts = AppointmentModel.get_list(page, limit, patient_id, "", "pending_payment", order_no)
        result = []
        for appt in appts:
            data = {
                "id": appt.id,
                "order_no": appt.order_no,
                "patient_id": appt.patient_id,
                "total_amount": float(appt.amount or 0),
                "personal_amount": 0,
                "insurance_amount": 0,
                "pay_method": "",
                "transaction_id": "",
                "status": "pending_payment",
                "created_at": appt.created_at,
                "pre_hold_expire_time": appt.pre_hold_expire_time,
                "is_pending": True,
            }
            patient = PatientModel.get_by_id(appt.patient_id)
            doctor = DoctorModel.get_by_id(appt.doctor_id)
            schedule = ScheduleModel.get_by_id(appt.schedule_id)
            if patient:
                data["patient_name"] = patient.name
            if doctor:
                data["doctor_name"] = doctor.name
            if schedule:
                data["session_type"] = schedule.session_type
                data["appt_date"] = appt.appt_date
            result.append(data)
        return result

    def _resolve_patient_id_for_user(self, user, data):
        """解析当前登录用户对应的患者 ID（普通用户只能操作本人账户）"""
        if not user:
            return None, "未登录，请重新登录"

        if is_regular_user(user):
            patient = PatientModel.get_or_create_by_user(user)
            return patient.id, None

        patient_id = data.get("patient_id")
        if patient_id:
            return int(patient_id), None

        patient = PatientModel.get_or_create_by_user(user)
        return patient.id, None
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        
        action = data.get("action", "pay")
        
        if action == "check_balance":
            # 余额查询
            user = self.get_logged_in_user()
            patient_id, error = self._resolve_patient_id_for_user(user, data)
            if error:
                self.write_json({"code": -1, "message": error}, 401 if not user else 400)
                return
            balance = PatientModel.get_balance(patient_id)
            patient = PatientModel.get_by_id(patient_id)
            self.write_json({
                "code": 0,
                "data": {
                    "patient_id": patient_id,
                    "patient_name": patient.name if patient else "",
                    "balance": balance
                }
            })
            return
        
        if action == "recharge":
            # 余额充值（普通用户只能为自己充值）
            user = self.get_logged_in_user()
            amount = data.get("amount")
            pay_method = data.get("pay_method", "wechat")

            if amount is None or amount == "":
                self.write_json({"code": -1, "message": "请输入充值金额"}, 400)
                return

            try:
                amount = float(amount)
            except (TypeError, ValueError):
                self.write_json({"code": -1, "message": "充值金额无效"}, 400)
                return

            if amount <= 0:
                self.write_json({"code": -1, "message": "充值金额必须大于0"}, 400)
                return

            patient_id, error = self._resolve_patient_id_for_user(user, data)
            if error:
                self.write_json({"code": -1, "message": error}, 401 if not user else 400)
                return
            
            # 模拟第三方支付
            pay_result = self.simulate_payment(pay_method, amount)
            
            if pay_result["success"]:
                # 充值成功，增加余额
                PatientModel.add_balance(patient_id, amount)
                patient = PatientModel.get_by_id(patient_id)
                
                # 创建充值记录
                payment_id = self.create_payment_record(
                    f"RECHARGE_{int(time.time())}",
                    patient_id,
                    amount,
                    amount,
                    0,
                    pay_method,
                    pay_result["transaction_id"]
                )
                
                OperationLogModel.create(1, "admin", "recharge", "payment", payment_id, f"充值 {amount} 元")
                
                self.write_json({
                    "code": 0,
                    "message": "充值成功",
                    "data": {
                        "patient_id": patient_id,
                        "patient_name": patient.name if patient else "",
                        "balance": PatientModel.get_balance(patient_id),
                        "recharge_amount": amount,
                        "transaction_id": pay_result["transaction_id"]
                    }
                })
            else:
                self.write_json({"code": -1, "message": pay_result["message"]}, 400)
            return
        
        # 默认支付操作
        order_no = data.get("order_no")
        pay_method = data.get("pay_method", "wechat")
        use_balance = data.get("use_balance", False)
        use_medical_insurance = data.get("use_medical_insurance", False)
        medical_insurance_amount = data.get("medical_insurance_amount", 0)
        
        if not order_no:
            self.write_json({"code": -1, "message": "订单号必填"}, 400)
            return
        
        # 获取预约信息
        appt = AppointmentModel.get_by_order_no(order_no)
        if not appt:
            self.write_json({"code": -1, "message": "订单不存在"}, 400)
            return

        user = self.get_logged_in_user()
        if is_regular_user(user):
            patient = PatientModel.get_or_create_by_user(user)
            if appt.patient_id != patient.id:
                self.write_json({"code": -1, "message": "无权支付该订单"}, 403)
                return
        
        existing_payment = self.get_payment_by_order_no(order_no)
        if existing_payment or appt.status == "confirmed":
            if existing_payment:
                data = self._payment_response_data(
                    order_no, existing_payment["transaction_id"], existing_payment["total_amount"],
                    existing_payment["personal_amount"], existing_payment["insurance_amount"],
                    existing_payment["pay_method"], appt.patient_id
                )
            else:
                data = self._payment_response_data(
                    order_no, "-", float(appt.amount), float(appt.amount), 0, "-", appt.patient_id
                )
            self.write_json({"code": 0, "message": "订单已支付", "data": data})
            return

        if appt.status != "pending_payment":
            self.write_json({"code": -1, "message": "订单状态不正确"}, 400)
            return

        total_amount = float(appt.amount)
        insurance_amount = 0
        balance_amount = 0
        out_of_pocket = total_amount

        if use_medical_insurance:
            max_insurance = total_amount * 0.8
            if float(medical_insurance_amount) > 0:
                insurance_amount = min(float(medical_insurance_amount), max_insurance)
            else:
                insurance_amount = max_insurance
            out_of_pocket = total_amount - insurance_amount

        if use_balance:
            balance = PatientModel.get_balance(appt.patient_id)
            balance_amount = min(balance, out_of_pocket)
            out_of_pocket = out_of_pocket - balance_amount

        cash_amount = out_of_pocket
        record_pay_method = pay_method

        if cash_amount <= 0:
            if balance_amount > 0:
                record_pay_method = "balance"
            elif insurance_amount > 0:
                record_pay_method = "insurance"
            transaction_id = self._generate_transaction_id(record_pay_method)
        else:
            pay_result = self.simulate_payment(pay_method, cash_amount)
            if not pay_result["success"]:
                self.write_json({"code": -1, "message": pay_result["message"]}, 400)
                return
            transaction_id = pay_result["transaction_id"]
            if balance_amount > 0 and insurance_amount > 0:
                record_pay_method = pay_method
            elif balance_amount > 0:
                record_pay_method = "balance"

        personal_paid = balance_amount + cash_amount
        success, message, payment_data = self._finalize_payment(
            order_no=order_no,
            appt=appt,
            total_amount=total_amount,
            personal_paid=personal_paid,
            insurance_amount=insurance_amount,
            balance_amount=balance_amount,
            pay_method=record_pay_method,
            transaction_id=transaction_id,
        )
        if success:
            self.write_json({"code": 0, "message": "支付成功", "data": payment_data})
        else:
            self.write_json({"code": -1, "message": message}, 400)

    def _generate_transaction_id(self, pay_method):
        prefix = (pay_method or "P")[0].upper()
        return f"{prefix}{int(time.time())}{str(uuid.uuid4()).replace('-', '')[:10]}"

    def _payment_response_data(self, order_no, transaction_id, total_amount, personal_amount,
                               insurance_amount, pay_method, patient_id, balance_amount=0):
        return {
            "order_no": order_no,
            "transaction_id": transaction_id,
            "total_amount": float(total_amount),
            "personal_amount": float(personal_amount),
            "insurance_amount": float(insurance_amount),
            "balance_amount": float(balance_amount),
            "pay_method": pay_method,
            "remaining_balance": PatientModel.get_balance(patient_id),
        }

    def _finalize_payment(self, order_no, appt, total_amount, personal_paid, insurance_amount,
                          balance_amount, pay_method, transaction_id):
        balance_deducted = False
        if balance_amount > 0:
            if not PatientModel.deduct_balance(appt.patient_id, balance_amount):
                return False, "余额不足", None
            balance_deducted = True

        success, message = AppointmentModel.confirm_payment(order_no)
        if not success:
            if balance_deducted:
                PatientModel.add_balance(appt.patient_id, balance_amount)
            return False, message, None

        try:
            payment_id = self.create_payment_record(
                order_no,
                appt.patient_id,
                total_amount,
                personal_paid,
                insurance_amount,
                pay_method,
                transaction_id,
            )
            OperationLogModel.create(1, "admin", "pay", "payment", payment_id, f"支付订单: {order_no}")
        except sqlite3.IntegrityError:
            existing_payment = self.get_payment_by_order_no(order_no)
            if not existing_payment:
                return False, "支付记录创建失败，请联系管理员", None
            transaction_id = existing_payment["transaction_id"]
            personal_paid = existing_payment["personal_amount"]
            insurance_amount = existing_payment["insurance_amount"]
            pay_method = existing_payment["pay_method"]

        return True, "支付成功", self._payment_response_data(
            order_no, transaction_id, total_amount, personal_paid,
            insurance_amount, pay_method, appt.patient_id, balance_amount
        )

    def simulate_payment(self, pay_method, amount):
        """模拟第三方支付网关"""
        if amount <= 0:
            return {"success": True, "message": "支付成功", "transaction_id": self._generate_transaction_id(pay_method)}

        time.sleep(0.5)
        transaction_id = self._generate_transaction_id(pay_method)
        return {
            "success": True,
            "message": "支付成功",
            "transaction_id": transaction_id,
            "pay_method": pay_method,
        }
    
    def create_payment_record(self, order_no, patient_id, total_amount, personal_amount, insurance_amount, pay_method, transaction_id):
        conn = self.get_db()
        cursor = conn.cursor()
        appt = AppointmentModel.get_by_order_no(order_no)
        appointment_id = appt.id if appt else None

        cursor.execute("""
            INSERT INTO payments (
                order_no, appointment_id, patient_id, amount, total_amount, personal_amount,
                insurance_amount, pay_method, pay_type, transaction_id, status, pay_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'completed', 'paid')
        """, (
            order_no, appointment_id, patient_id, total_amount, total_amount, personal_amount,
            insurance_amount, pay_method, pay_method, transaction_id,
        ))

        conn.commit()
        payment_id = cursor.lastrowid
        conn.close()

        return payment_id
    
    @authenticated
    def put(self, payment_id):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        
        if "action" in data and data["action"] == "refund":
            # 处理退款
            refund_result = self.process_refund(payment_id)
            if refund_result["success"]:
                OperationLogModel.create(1, "admin", "refund", "payment", int(payment_id), "退款")
                self.write_json({"code": 0, "message": "退款成功", "data": refund_result})
            else:
                self.write_json({"code": -1, "message": refund_result["message"]}, 400)
        else:
            self.write_json({"code": -1, "message": "无效操作"}, 400)
    
    def process_refund(self, payment_id):
        """处理退款"""
        payment = self.get_payment_by_id(payment_id)
        if not payment:
            return {"success": False, "message": "支付记录不存在"}
        
        if payment["status"] != "completed":
            return {"success": False, "message": "订单未支付或已退款"}
        
        # 模拟退款延迟
        time.sleep(1)
        
        # 更新支付状态
        conn = self.get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE payments SET status = 'refunded', updated_at = CURRENT_TIMESTAMP WHERE id = ?", (payment_id,))
        conn.commit()
        conn.close()
        
        # 取消预约
        order_no = payment["order_no"]
        AppointmentModel.cancel_pre_hold(order_no)
        
        refund_transaction_id = f"RF{int(time.time())}"
        
        return {
            "success": True,
            "message": "退款成功",
            "refund_transaction_id": refund_transaction_id,
            "refund_amount": payment["total_amount"]
        }
    
    def get_db(self):
        from models.db import get_db
        return get_db()