import hashlib
from tornado.web import authenticated
from controllers.base import BaseHandler
from models.user import UserModel
from utils.permissions import get_login_redirect

class AuthHandler(BaseHandler):
    def get(self, action=None):
        # 检查是否是logout路径
        if self.request.path == "/logout":
            self.clear_cookie("user")
            self.redirect("/login")
            return
        if action == "logout":
            self.clear_cookie("user")
            self.redirect("/login")
            return
        if self.get_current_user():
            user = self.get_logged_in_user()
            if user:
                self.redirect(get_login_redirect(user))
            else:
                self.redirect("/login")
            return
        self.render("login.html")
    
    def post(self):
        try:
            data = self.request.body.decode("utf-8")
            import json
            data = json.loads(data)
            action = data.get("action", "login")
            username = data.get("username", "")
            password = data.get("password", "")
        except:
            action = self.get_argument("action", "login")
            username = self.get_argument("username", "")
            password = self.get_argument("password", "")
        
        if action == "login":
            user = UserModel.get_by_username(username)
            if user and user.password == hashlib.md5(password.encode()).hexdigest():
                self.set_secure_cookie("user", username)
                user_data = user.to_dict()
                user_data.pop("password", None)
                self.write_json({"code": 0, "message": "登录成功", "data": user_data})
            else:
                self.write_json({"code": -1, "message": "用户名或密码错误"}, 401)
        else:
            self.write_json({"code": -1, "message": "无效操作"}, 400)
    
    def delete(self):
        self.clear_cookie("user")
        self.write_json({"code": 0, "message": "退出成功"})
