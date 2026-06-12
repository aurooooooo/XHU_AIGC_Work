import hashlib
import json
from tornado.web import authenticated
from controllers.base import BaseHandler
from models.user import UserModel

class ProfileHandler(BaseHandler):
    @authenticated
    def get(self):
        user = self.get_logged_in_user()
        if not user:
            self.write_json({"code": -1, "message": "未登录"}, 401)
            return
        self.write_json({"code": 0, "data": user.to_dict()})

    @authenticated
    def put(self):
        user = self.get_logged_in_user()
        if not user:
            self.write_json({"code": -1, "message": "未登录"}, 401)
            return

        data = json.loads(self.request.body.decode("utf-8"))
        updates = {}

        username = data.get("username", "").strip()
        if username and username != user.username:
            if UserModel.get_by_username(username):
                self.write_json({"code": -1, "message": "用户名已存在"}, 400)
                return
            updates["username"] = username

        new_password = data.get("password", "")
        if new_password:
            old_password = data.get("old_password", "")
            if not old_password:
                self.write_json({"code": -1, "message": "修改密码需填写原密码"}, 400)
                return
            if user.password != hashlib.md5(old_password.encode()).hexdigest():
                self.write_json({"code": -1, "message": "原密码错误"}, 400)
                return
            if len(new_password) < 6:
                self.write_json({"code": -1, "message": "新密码长度不能少于6位"}, 400)
                return
            updates["password"] = hashlib.md5(new_password.encode()).hexdigest()

        if not updates:
            self.write_json({"code": -1, "message": "没有可更新的信息"}, 400)
            return

        UserModel.update(user.id, **updates)
        if "username" in updates:
            self.set_secure_cookie("user", updates["username"])

        updated = UserModel.get_by_id(user.id)
        self.write_json({"code": 0, "message": "保存成功", "data": updated.to_dict()})
