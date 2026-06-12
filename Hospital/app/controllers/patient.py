from tornado.web import authenticated
from controllers.base import BaseHandler
from models.patient import PatientModel

class PatientHandler(BaseHandler):
    @authenticated
    def get(self, patient_id=None):
        if patient_id:
            patient = PatientModel.get_by_id(patient_id)
            if patient:
                self.write_json({"code": 0, "data": patient.to_dict()})
            else:
                self.write_json({"code": -1, "message": "患者不存在"}, 404)
        else:
            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 10))
            name = self.get_argument("name", "")
            id_card = self.get_argument("id_card", "")
            patients = PatientModel.get_list(page, limit, name, id_card)
            total = PatientModel.get_count(name, id_card)
            self.write_json({"code": 0, "data": {"list": [p.to_dict() for p in patients], "total": total}})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        name = data.get("name")
        id_card = data.get("id_card")
        phone = data.get("phone")
        
        if not name or not id_card:
            self.write_json({"code": -1, "message": "姓名和身份证号必填"}, 400)
            return
        
        patient = PatientModel.create(name, id_card, phone, data.get("gender", ""), data.get("birthday", ""), data.get("address", ""))
        self.write_json({"code": 0, "message": "创建成功", "data": patient.to_dict()})
    
    @authenticated
    def put(self, patient_id):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        if PatientModel.update(patient_id, **data):
            patient = PatientModel.get_by_id(patient_id)
            self.write_json({"code": 0, "message": "更新成功", "data": patient.to_dict()})
        else:
            self.write_json({"code": -1, "message": "更新失败"}, 500)
    
    @authenticated
    def delete(self, patient_id):
        if PatientModel.delete(patient_id):
            self.write_json({"code": 0, "message": "删除成功"})
        else:
            self.write_json({"code": -1, "message": "删除失败"}, 500)
