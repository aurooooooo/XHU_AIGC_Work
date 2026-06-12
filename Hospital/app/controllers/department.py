from tornado.web import authenticated
from controllers.base import BaseHandler
from models.department import DepartmentModel

class DepartmentHandler(BaseHandler):
    @authenticated
    def get(self, dept_id=None):
        if dept_id:
            dept = DepartmentModel.get_by_id(dept_id)
            if dept:
                self.write_json({"code": 0, "data": dept.to_dict()})
            else:
                self.write_json({"code": -1, "message": "科室不存在"}, 404)
        else:
            depts = DepartmentModel.get_all()
            self.write_json({"code": 0, "data": [d.to_dict() for d in depts]})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        name = data.get("name")
        
        if not name:
            self.write_json({"code": -1, "message": "科室名称必填"}, 400)
            return
        
        dept = DepartmentModel.create(name, data.get("description", ""), data.get("location", ""))
        self.write_json({"code": 0, "message": "创建成功", "data": dept.to_dict()})
    
    @authenticated
    def put(self, dept_id):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        if DepartmentModel.update(dept_id, **data):
            dept = DepartmentModel.get_by_id(dept_id)
            self.write_json({"code": 0, "message": "更新成功", "data": dept.to_dict()})
        else:
            self.write_json({"code": -1, "message": "更新失败"}, 500)
    
    @authenticated
    def delete(self, dept_id):
        if DepartmentModel.delete(dept_id):
            self.write_json({"code": 0, "message": "删除成功"})
        else:
            self.write_json({"code": -1, "message": "删除失败"}, 500)
