from tornado.web import authenticated
from controllers.base import BaseHandler
from utils.permissions import is_doctor
from models.doctor import DoctorModel

class DoctorHandler(BaseHandler):
    @authenticated
    def get(self, doctor_id=None):
        if is_doctor(self.get_logged_in_user()):
            doctor = self.get_linked_doctor()
            if not doctor:
                self.write_json({"code": 0, "data": {"list": [], "total": 0}})
                return
            if doctor_id and str(doctor.id) != str(doctor_id):
                self.deny_doctor_scope()
                return
            self.write_json({"code": 0, "data": doctor.to_dict() if doctor_id else {"list": [doctor.to_dict()], "total": 1}})
            return

        if doctor_id:
            doctor = DoctorModel.get_by_id(doctor_id)
            if doctor:
                self.write_json({"code": 0, "data": doctor.to_dict()})
            else:
                self.write_json({"code": -1, "message": "医生不存在"}, 404)
        else:
            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 10))
            department_id = self.get_argument("department_id", "")
            doctors = DoctorModel.get_list(page, limit, department_id)
            total = DoctorModel.get_count(department_id)
            self.write_json({"code": 0, "data": {"list": [d.to_dict() for d in doctors], "total": total}})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        name = data.get("name")
        department_id = data.get("department_id")
        title = data.get("title")
        
        if not name or not department_id:
            self.write_json({"code": -1, "message": "姓名和科室必填"}, 400)
            return
        
        doctor = DoctorModel.create(name, department_id, title, data.get("phone", ""), data.get("specialty", ""), data.get("fee", 50))
        self.write_json({"code": 0, "message": "创建成功", "data": doctor.to_dict()})
    
    @authenticated
    def put(self, doctor_id):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        if DoctorModel.update(doctor_id, **data):
            doctor = DoctorModel.get_by_id(doctor_id)
            self.write_json({"code": 0, "message": "更新成功", "data": doctor.to_dict()})
        else:
            self.write_json({"code": -1, "message": "更新失败"}, 500)
    
    @authenticated
    def delete(self, doctor_id):
        if DoctorModel.delete(doctor_id):
            self.write_json({"code": 0, "message": "删除成功"})
        else:
            self.write_json({"code": -1, "message": "删除失败"}, 500)
