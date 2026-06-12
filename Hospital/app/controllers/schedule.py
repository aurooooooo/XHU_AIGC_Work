from tornado.web import authenticated
from controllers.base import BaseHandler
from utils.permissions import is_doctor
from models.schedule import ScheduleModel
from models.doctor import DoctorModel
from models.operation_log import OperationLogModel

class ScheduleHandler(BaseHandler):
    @authenticated
    def get(self, schedule_id=None):
        if schedule_id:
            # 获取单个排班信息
            schedule = ScheduleModel.get_by_id(schedule_id)
            if schedule:
                if not self.doctor_can_access_record(schedule.doctor_id):
                    self.deny_doctor_scope()
                    return
                data = schedule.to_dict()
                doctor = DoctorModel.get_by_id(data["doctor_id"])
                if doctor:
                    data["doctor_name"] = doctor.name
                    data["department_id"] = doctor.department_id
                data["status_text"] = self.get_status_text(data["status"], data["available_num"])
                data["status_color"] = self.get_status_color(data["status"], data["available_num"])
                data["session_text"] = self.get_session_text(data["session_type"])
                self.write_json({"code": 0, "data": data})
            else:
                self.write_json({"code": -1, "message": "排班不存在"}, 404)
        else:
            # 获取排班列表
            doctor_id = self.get_argument("doctor_id", "")
            date = self.get_argument("date", "")
            session_type = self.get_argument("session_type", "")
            if is_doctor(self.get_logged_in_user()):
                doctor_id = self.get_doctor_scope_id()
                if not doctor_id:
                    self.write_json({"code": 0, "data": []})
                    return
            
            schedules = ScheduleModel.get_list(doctor_id, date)
            
            result = []
            for schedule in schedules:
                data = schedule.to_dict()
                doctor = DoctorModel.get_by_id(data["doctor_id"])
                if doctor:
                    data["doctor_name"] = doctor.name
                    data["department_id"] = doctor.department_id
                data["status_text"] = self.get_status_text(data["status"], data["available_num"])
                data["status_color"] = self.get_status_color(data["status"], data["available_num"])
                data["session_text"] = self.get_session_text(data["session_type"])
                if session_type and data["session_type"] != session_type:
                    continue
                result.append(data)
            
            self.write_json({"code": 0, "data": result})
    
    def get_status_text(self, status, available_num):
        if status == "suspended":
            return "停诊"
        elif available_num > 0:
            return "可预约"
        else:
            return "已满"
    
    def get_status_color(self, status, available_num):
        if status == "suspended":
            return "gray"
        elif available_num > 0:
            return "green"
        else:
            return "red"
    
    def get_session_text(self, session_type):
        session_map = {
            "morning": "上午",
            "afternoon": "下午",
            "evening": "夜诊"
        }
        return session_map.get(session_type, session_type)
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        doctor_id = data.get("doctor_id")
        work_date = data.get("work_date")
        session_type = data.get("session_type", "morning")
        start_time = data.get("start_time")
        end_time = data.get("end_time")
        max_num = data.get("max_num", 20)
        room_number = data.get("room_number", "")
        
        if not doctor_id or not work_date or not start_time or not end_time:
            self.write_json({"code": -1, "message": "医生、日期和时间必填"}, 400)
            return

        if is_doctor(self.get_logged_in_user()):
            doctor_id = self.get_doctor_scope_id()
            if not doctor_id:
                self.write_json({"code": -1, "message": "未找到与您姓名匹配的医生档案"}, 403)
                return
        
        doctor = DoctorModel.get_by_id(doctor_id)
        if not doctor:
            self.write_json({"code": -1, "message": "医生不存在"}, 400)
            return
        
        existing_schedules = ScheduleModel.get_list(doctor_id, work_date)
        for s in existing_schedules:
            if s.session_type == session_type:
                self.write_json({"code": -1, "message": "该医生当天该时段已有排班"}, 400)
                return
        
        schedule = ScheduleModel.create(doctor_id, work_date, session_type, start_time, end_time, max_num, room_number)
        
        OperationLogModel.create(1, "admin", "create", "schedule", schedule.id, f"创建排班: {doctor.name} {work_date} {session_type}")
        self.write_json({"code": 0, "message": "创建成功", "data": schedule.to_dict()})
    
    @authenticated
    def put(self, schedule_id):
        schedule = ScheduleModel.get_by_id(schedule_id)
        if not schedule:
            self.write_json({"code": -1, "message": "排班不存在"}, 404)
            return
        if not self.doctor_can_access_record(schedule.doctor_id):
            self.deny_doctor_scope()
            return

        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        if is_doctor(self.get_logged_in_user()):
            data.pop("doctor_id", None)
        
        if "action" in data:
            if data["action"] == "suspend":
                ScheduleModel.update(schedule_id, status="suspended")
                OperationLogModel.create(1, "admin", "suspend", "schedule", int(schedule_id), "停诊")
                self.write_json({"code": 0, "message": "已设置为停诊"})
                return
            elif data["action"] == "resume":
                ScheduleModel.update(schedule_id, status="available")
                OperationLogModel.create(1, "admin", "resume", "schedule", int(schedule_id), "恢复出诊")
                self.write_json({"code": 0, "message": "已恢复出诊"})
                return
        
        ScheduleModel.update(schedule_id, **data)
        OperationLogModel.create(1, "admin", "update", "schedule", int(schedule_id), "更新排班")
        schedule = ScheduleModel.get_by_id(schedule_id)
        self.write_json({"code": 0, "message": "更新成功", "data": schedule.to_dict()})
    
    @authenticated
    def delete(self, schedule_id):
        schedule = ScheduleModel.get_by_id(schedule_id)
        if not schedule:
            self.write_json({"code": -1, "message": "排班不存在"}, 404)
            return
        if not self.doctor_can_access_record(schedule.doctor_id):
            self.deny_doctor_scope()
            return

        OperationLogModel.create(1, "admin", "delete", "schedule", int(schedule_id), "删除排班")
        if schedule:
            doctor = DoctorModel.get_by_id(schedule.doctor_id)
            self.write_json({"code": 0, "message": f"已删除 {doctor.name} 的排班"})
        else:
            self.write_json({"code": -1, "message": "排班不存在"}, 404)
