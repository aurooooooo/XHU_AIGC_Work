from tornado.web import authenticated
from controllers.base import BaseHandler

class AuthMeHandler(BaseHandler):
    @authenticated
    def get(self):
        user = self.get_logged_in_user()
        if user:
            self.write_json({"code": 0, "data": user.to_dict()})
        else:
            self.write_json({"code": -1, "message": "未登录"}, 401)
