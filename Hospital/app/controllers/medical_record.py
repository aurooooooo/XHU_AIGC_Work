from tornado.web import authenticated
from controllers.base import BaseHandler
from utils.permissions import is_doctor
from models.medical_record import MedicalRecordModel
from models.patient import PatientModel
from models.doctor import DoctorModel
from models.department import DepartmentModel
from models.schedule import ScheduleModel
from models.appointment import AppointmentModel

class MedicalRecordHandler(BaseHandler):
    @authenticated
    def get(self, record_id=None):
        if record_id:
            record = MedicalRecordModel.get_by_id(record_id)
            if record:
                if not self.doctor_can_access_record(record.doctor_id):
                    self.deny_doctor_scope()
                    return
                self.write_json({"code": 0, "data": record.to_dict()})
            else:
                self.write_json({"code": -1, "message": "病历不存在"}, 404)
        else:
            if self.get_argument("eligible_patients", ""):
                doctor_id = ""
                if is_doctor(self.get_logged_in_user()):
                    doctor_id = self.get_doctor_scope_id()
                    if not doctor_id:
                        self.write_json({"code": 0, "data": []})
                        return
                patients = AppointmentModel.get_confirmed_patients(doctor_id)
                self.write_json({"code": 0, "data": patients})
                return

            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 10))
            patient_id = self.get_argument("patient_id", "")
            doctor_id = ""
            if is_doctor(self.get_logged_in_user()):
                doctor_id = self.get_doctor_scope_id()
                if not doctor_id:
                    self.write_json({"code": 0, "data": {"list": [], "total": 0}})
                    return
            records = MedicalRecordModel.get_list(page, limit, patient_id, doctor_id)
            total = MedicalRecordModel.get_count(patient_id, doctor_id)
            result = []
            for record in records:
                data = record.to_dict()
                patient = PatientModel.get_by_id(data["patient_id"])
                doctor = DoctorModel.get_by_id(data["doctor_id"])
                if patient:
                    data["patient_name"] = patient.name
                if doctor:
                    data["doctor_name"] = doctor.name
                    if doctor.department_id:
                        dept = DepartmentModel.get_by_id(doctor.department_id)
                        if dept:
                            data["department_name"] = dept.name
                result.append(data)
            self.write_json({"code": 0, "data": {"list": result, "total": total}})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        patient_id = data.get("patient_id")
        doctor_id = data.get("doctor_id")
        diagnosis = data.get("diagnosis")
        
        if not patient_id or not doctor_id:
            self.write_json({"code": -1, "message": "患者和医生必填"}, 400)
            return

        if is_doctor(self.get_logged_in_user()):
            doctor_id = self.get_doctor_scope_id()
            if not doctor_id:
                self.write_json({"code": -1, "message": "未找到与您姓名匹配的医生档案"}, 403)
                return

        if not AppointmentModel.has_confirmed_appointment(patient_id, doctor_id):
            self.write_json({"code": -1, "message": "该患者无挂号成功的预约记录，无法添加病历"}, 400)
            return
        
        record = MedicalRecordModel.create(patient_id, doctor_id, diagnosis, data.get("treatment", ""), data.get("notes", ""))
        
        # 医生每新添加一个病历，对应的排班号源+1
        schedules = ScheduleModel.get_by_doctor(doctor_id)
        for schedule in schedules:
            ScheduleModel.increase_max_num(schedule.id, 1)
        
        self.write_json({"code": 0, "message": "创建成功", "data": record.to_dict()})
    
    @authenticated
    def delete(self, record_id):
        record = MedicalRecordModel.get_by_id(record_id)
        if not record:
            self.write_json({"code": -1, "message": "病历不存在"}, 404)
            return
        if not self.doctor_can_access_record(record.doctor_id):
            self.deny_doctor_scope()
            return
        if MedicalRecordModel.delete(record_id):
            self.write_json({"code": 0, "message": "删除成功"})
        else:
            self.write_json({"code": -1, "message": "删除失败"}, 500)
