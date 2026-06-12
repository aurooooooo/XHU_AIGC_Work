from tornado.web import authenticated
from controllers.base import BaseHandler
from models.role import RoleModel

class RoleHandler(BaseHandler):
    @authenticated
    def get(self, role_id=None):
        if role_id:
            role = RoleModel.get_by_id(role_id)
            if role:
                self.write_json({"code": 0, "data": role.to_dict()})
            else:
                self.write_json({"code": -1, "message": "角色不存在"}, 404)
        else:
            roles = RoleModel.get_all()
            self.write_json({"code": 0, "data": [r.to_dict() for r in roles]})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        name = data.get("name")
        description = data.get("description", "")
        
        if not name:
            self.write_json({"code": -1, "message": "角色名称必填"}, 400)
            return
        
        role = RoleModel.create(name, description)
        self.write_json({"code": 0, "message": "创建成功", "data": role.to_dict()})
    
    @authenticated
    def put(self, role_id):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        if RoleModel.update(role_id, **data):
            role = RoleModel.get_by_id(role_id)
            self.write_json({"code": 0, "message": "更新成功", "data": role.to_dict()})
        else:
            self.write_json({"code": -1, "message": "更新失败"}, 500)
    
    @authenticated
    def delete(self, role_id):
        if RoleModel.delete(role_id):
            self.write_json({"code": 0, "message": "删除成功"})
        else:
            self.write_json({"code": -1, "message": "删除失败"}, 500)
