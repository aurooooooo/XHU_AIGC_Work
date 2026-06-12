from tornado.web import authenticated
from controllers.base import BaseHandler
from utils.permissions import is_doctor, is_regular_user
from models.appointment import AppointmentModel
from models.patient import PatientModel
from models.doctor import DoctorModel
from models.schedule import ScheduleModel
from models.operation_log import OperationLogModel
from models.department import DepartmentModel

class AppointmentHandler(BaseHandler):
    @authenticated
    def get(self, appt_id=None):
        if appt_id:
            appt = AppointmentModel.get_by_id(appt_id)
            if appt:
                if not self.doctor_can_access_record(appt.doctor_id):
                    self.deny_doctor_scope()
                    return
                data = appt.to_dict()
                patient = PatientModel.get_by_id(data["patient_id"])
                doctor = DoctorModel.get_by_id(data["doctor_id"])
                schedule = ScheduleModel.get_by_id(data["schedule_id"])
                if patient:
                    data["patient_name"] = patient.name
                if doctor:
                    data["doctor_name"] = doctor.name
                    data["doctor_title"] = doctor.title
                if schedule:
                    data["session_type"] = schedule.session_type
                    data["room_number"] = schedule.room_number
                self.write_json({"code": 0, "data": data})
            else:
                self.write_json({"code": -1, "message": "预约不存在"}, 404)
        else:
            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 10))
            patient_id = self.get_argument("patient_id", "")
            doctor_id = self.get_argument("doctor_id", "")
            status = self.get_argument("status", "")
            order_no = self.get_argument("order_no", "")
            user = self.get_logged_in_user()
            if is_doctor(user):
                doctor_id = self.get_doctor_scope_id()
                if not doctor_id:
                    self.write_json({"code": 0, "data": {"list": [], "total": 0}})
                    return
            elif is_regular_user(user):
                patient = PatientModel.get_or_create_by_user(user)
                patient_id = str(patient.id)
            appts = AppointmentModel.get_list(page, limit, patient_id, doctor_id, status, order_no)
            total = AppointmentModel.get_count(patient_id, doctor_id, status, order_no)
            result = []
            for appt in appts:
                data = appt.to_dict()
                patient = PatientModel.get_by_id(data["patient_id"])
                doctor = DoctorModel.get_by_id(data["doctor_id"])
                schedule = ScheduleModel.get_by_id(data["schedule_id"])
                if patient:
                    data["patient_name"] = patient.name
                if doctor:
                    data["doctor_name"] = doctor.name
                    data["doctor_title"] = doctor.title
                if schedule:
                    data["session_type"] = schedule.session_type
                    data["start_time"] = schedule.start_time
                    data["end_time"] = schedule.end_time
                result.append(data)
            self.write_json({"code": 0, "data": {"list": result, "total": total}})
    
    def find_alternative_doctor(self, target_doctor_id, target_date, session_type):
        """查找同专业同职称或更高职称的替代医生"""
        target_doctor = DoctorModel.get_by_id(target_doctor_id)
        if not target_doctor:
            return None, None
        
        title_priority = {'主任医师': 4, '副主任医师': 3, '主治医师': 2, '住院医师': 1}
        target_priority = title_priority.get(target_doctor.title, 1)
        
        # 获取同科室的其他医生
        doctors = DoctorModel.get_by_department(target_doctor.department_id)
        
        # 按职称优先级排序
        sorted_doctors = sorted(doctors, key=lambda d: title_priority.get(d.title, 1), reverse=True)
        
        for doctor in sorted_doctors:
            if doctor.id == target_doctor_id:
                continue
            
            # 检查该医生在目标日期是否有可用排班
            schedules = ScheduleModel.get_by_doctor(doctor.id)
            for schedule in schedules:
                if schedule.work_date == target_date and schedule.session_type == session_type:
                    if schedule.status == 'available' and schedule.current_num < schedule.max_num:
                        return doctor, schedule
        
        # 如果没有完全匹配的时段，查找同日期其他时段
        for doctor in sorted_doctors:
            if doctor.id == target_doctor_id:
                continue
            
            schedules = ScheduleModel.get_by_doctor(doctor.id)
            for schedule in schedules:
                if schedule.work_date == target_date:
                    if schedule.status == 'available' and schedule.current_num < schedule.max_num:
                        return doctor, schedule
        
        return None, None

    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        patient_id = data.get("patient_id")
        doctor_id = data.get("doctor_id")
        schedule_id = data.get("schedule_id")
        appt_date = data.get("appt_date")
        amount = data.get("amount", 0.0)
        
        user = self.get_logged_in_user()
        if not patient_id and is_regular_user(user):
            patient = PatientModel.get_or_create_by_user(user)
            patient_id = patient.id
        elif not patient_id:
            patient_name = data.get("patient_name", "")
            id_card = data.get("id_card", "")
            phone = data.get("phone", "")
            gender = data.get("gender", "")
            birthday = data.get("birthday", "")
            address = data.get("address", "")
            if not patient_name or not id_card:
                self.write_json({"code": -1, "message": "患者信息必填"}, 400)
                return
            patient = PatientModel.get_by_id_card(id_card)
            if not patient:
                patient = PatientModel.create(patient_name, id_card, phone, gender, birthday, address)
            patient_id = patient.id
            appt_date = data.get("appointment_date", "")
        
        if not doctor_id or not schedule_id:
            self.write_json({"code": -1, "message": "医生和排班必填"}, 400)
            return

        if is_doctor(self.get_logged_in_user()) and not self.doctor_can_access_record(doctor_id):
            self.deny_doctor_scope()
            return
        
        schedule = ScheduleModel.get_by_id(schedule_id)
        if not schedule or schedule.status != "available":
            self.write_json({"code": -1, "message": "号源不可用"}, 400)
            return
        
        if not appt_date:
            appt_date = schedule.work_date
        
        amount = data.get("fee", amount)
        
        patient = PatientModel.get_by_id(patient_id)
        if not patient:
            self.write_json({"code": -1, "message": "患者不存在"}, 400)
            return
        
        if AppointmentModel.has_active_appointment(patient_id, doctor_id):
            self.write_json({"code": -1, "message": "您已预约过该医生的号，请勿重复预约"}, 400)
            return
        
        # 检查号源是否已满
        if schedule.current_num >= schedule.max_num:
            # 查找替代医生
            alt_doctor, alt_schedule = self.find_alternative_doctor(doctor_id, appt_date, schedule.session_type)
            if alt_doctor and alt_schedule:
                # 使用替代医生
                doctor_id = alt_doctor.id
                schedule_id = alt_schedule.id
                amount = alt_doctor.fee
                message = f"原医生号源已满，已自动为您预约{alt_doctor.title}{alt_doctor.name}的号"
            else:
                self.write_json({"code": -1, "message": "当前医生号源已满，暂无其他同专业医生可预约"}, 400)
                return
        else:
            message = "预约成功，请在15分钟内完成支付"
        
        appt, error = AppointmentModel.create_pre_hold(patient_id, doctor_id, schedule_id, appt_date, amount)
        if error:
            self.write_json({"code": -1, "message": error}, 400)
            return
        
        OperationLogModel.create(1, "admin", "create", "appointment", appt.id, f"创建预约订单: {appt.order_no}")
        self.write_json({"code": 0, "message": message, "data": appt.to_dict()})
    
    @authenticated
    def put(self, appt_id):
        appt = AppointmentModel.get_by_id(appt_id)
        if not appt:
            self.write_json({"code": -1, "message": "预约不存在"}, 404)
            return
        if not self.doctor_can_access_record(appt.doctor_id):
            self.deny_doctor_scope()
            return

        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        
        if "action" in data:
            if data["action"] == "pay":
                order_no = data.get("order_no")
                if not order_no:
                    self.write_json({"code": -1, "message": "订单号必填"}, 400)
                    return
                
                success, message = AppointmentModel.confirm_payment(order_no)
                if success:
                    OperationLogModel.create(1, "admin", "pay", "appointment", 0, f"支付订单: {order_no}")
                    self.write_json({"code": 0, "message": message})
                else:
                    self.write_json({"code": -1, "message": message}, 400)
                return
            
            elif data["action"] == "cancel":
                order_no = data.get("order_no")
                if not order_no:
                    self.write_json({"code": -1, "message": "订单号必填"}, 400)
                    return
                
                success, message = AppointmentModel.cancel_pre_hold(order_no)
                if success:
                    OperationLogModel.create(1, "admin", "cancel", "appointment", 0, f"取消订单: {order_no}")
                    self.write_json({"code": 0, "message": message})
                else:
                    self.write_json({"code": -1, "message": message}, 400)
                return
            
            elif data["action"] == "checkin":
                success, message = AppointmentModel.check_in(appt_id)
                if success:
                    OperationLogModel.create(1, "admin", "checkin", "appointment", int(appt_id), "患者签到取号")
                    self.write_json({"code": 0, "message": message})
                else:
                    self.write_json({"code": -1, "message": message}, 400)
                return
        
        self.write_json({"code": -1, "message": "无效操作"}, 400)
    
    @authenticated
    def delete(self, appt_id):
        appt = AppointmentModel.get_by_id(appt_id)
        if not appt:
            self.write_json({"code": -1, "message": "预约不存在"}, 404)
            return
        if not self.doctor_can_access_record(appt.doctor_id):
            self.deny_doctor_scope()
            return
        
        if appt.status == "confirmed":
            success, message = AppointmentModel.cancel_pre_hold(appt.order_no)
            if success:
                OperationLogModel.create(1, "admin", "delete", "appointment", appt_id, "删除预约")
                self.write_json({"code": 0, "message": "取消成功"})
            else:
                self.write_json({"code": -1, "message": message}, 400)
        else:
            OperationLogModel.create(1, "admin", "delete", "appointment", appt_id, "删除预约")
            self.write_json({"code": 0, "message": "删除成功"})
