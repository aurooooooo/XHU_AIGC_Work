import hashlib
from controllers.base import BaseHandler
from models.user import UserModel
from models.patient import PatientModel

class RegisterHandler(BaseHandler):
    def get(self):
        if self.get_current_user():
            self.redirect("/")
            return
        self.render("register.html")
    
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        username = data.get("username")
        password = data.get("password")
        name = data.get("name")
        phone = data.get("phone")
        
        if not username or not password or not name:
            self.write_json({"code": -1, "message": "用户名、密码和姓名必填"}, 400)
            return
        
        if UserModel.get_by_username(username):
            self.write_json({"code": -1, "message": "用户名已存在"}, 400)
            return
        
        user = UserModel.create(username, hashlib.md5(password.encode()).hexdigest(), name, phone, 2)
        PatientModel.get_or_create_by_user(user)
        user = UserModel.get_by_id(user.id)
        self.write_json({"code": 0, "message": "注册成功", "data": user.to_dict()})
