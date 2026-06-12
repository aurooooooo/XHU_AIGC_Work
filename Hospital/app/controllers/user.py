import hashlib
from tornado.web import authenticated
from controllers.base import BaseHandler
from models.user import UserModel

class UserHandler(BaseHandler):
    @authenticated
    def get(self, user_id=None):
        if user_id:
            user = UserModel.get_by_id(user_id)
            if user:
                self.write_json({"code": 0, "data": user.to_dict()})
            else:
                self.write_json({"code": -1, "message": "用户不存在"}, 404)
        else:
            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 10))
            users = UserModel.get_list(page, limit)
            total = UserModel.get_count()
            self.write_json({"code": 0, "data": {"list": [u.to_dict() for u in users], "total": total}})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        username = data.get("username")
        password = data.get("password")
        name = data.get("name")
        phone = data.get("phone")
        role_id = data.get("role_id", 2)
        
        if not username or not password:
            self.write_json({"code": -1, "message": "用户名和密码必填"}, 400)
            return
        
        if UserModel.get_by_username(username):
            self.write_json({"code": -1, "message": "用户名已存在"}, 400)
            return
        
        user = UserModel.create(username, hashlib.md5(password.encode()).hexdigest(), name, phone, role_id)
        self.write_json({"code": 0, "message": "创建成功", "data": user.to_dict()})
    
    @authenticated
    def put(self, user_id):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        user = UserModel.get_by_id(user_id)
        if not user:
            self.write_json({"code": -1, "message": "用户不存在"}, 404)
            return
        
        if "password" in data:
            data["password"] = hashlib.md5(data["password"].encode()).hexdigest()
        
        UserModel.update(user_id, **data)
        updated = UserModel.get_by_id(user_id)
        self.write_json({"code": 0, "message": "更新成功", "data": updated.to_dict()})
    
    @authenticated
    def delete(self, user_id):
        if UserModel.delete(user_id):
            self.write_json({"code": 0, "message": "删除成功"})
        else:
            self.write_json({"code": -1, "message": "删除失败"}, 500)
