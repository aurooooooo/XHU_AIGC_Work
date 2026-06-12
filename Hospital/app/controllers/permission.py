from tornado.web import authenticated
from controllers.base import BaseHandler
from models.permission import PermissionModel

class PermissionHandler(BaseHandler):
    @authenticated
    def get(self):
        permissions = PermissionModel.get_all()
        self.write_json({"code": 0, "data": [p.to_dict() for p in permissions]})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        name = data.get("name")
        code = data.get("code")
        
        if not name or not code:
            self.write_json({"code": -1, "message": "权限名称和标识必填"}, 400)
            return
        
        permission = PermissionModel.create(name, code, data.get("description", ""))
        self.write_json({"code": 0, "message": "创建成功", "data": permission.to_dict()})
