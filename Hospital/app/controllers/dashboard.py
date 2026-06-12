from tornado.web import authenticated
from controllers.base import BaseHandler
from models.appointment import AppointmentModel
from models.patient import PatientModel
from models.doctor import DoctorModel

class DashboardHandler(BaseHandler):
    @authenticated
    def get(self):
        # 获取当前就诊患者（已签到的患者）
        current_patients = AppointmentModel.get_current_patients()
        
        # 获取等待就诊患者（已预约但未签到）
        waiting_patients = AppointmentModel.get_waiting_patients()
        
        # 获取今日就诊统计
        today_stats = AppointmentModel.get_today_stats()
        
        # 获取当前出诊医生
        current_doctors = DoctorModel.get_current_doctors()
        
        result = {
            "current_patients": [p.to_dict() for p in current_patients],
            "waiting_patients": [p.to_dict() for p in waiting_patients],
            "today_stats": today_stats,
            "current_doctors": [d.to_dict() for d in current_doctors]
        }
        
        self.write_json({"code": 0, "data": result})