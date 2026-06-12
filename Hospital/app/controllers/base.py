import json
import tornado.web
from models.user import UserModel
from utils.doctor_scope import doctor_id_matches_user, get_linked_doctor
from utils.permissions import (
    PUBLIC_PATHS,
    get_default_page,
    get_login_redirect,
    is_admin,
    is_doctor,
    is_doctor_api_allowed,
    is_page_allowed,
    is_user_api_allowed,
)

class BaseHandler(tornado.web.RequestHandler):
    def set_default_headers(self):
        origin = self.request.headers.get("Origin", "*")
        self.set_header("Access-Control-Allow-Origin", origin)
        self.set_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.set_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.set_header("Access-Control-Allow-Credentials", "true")
    
    def options(self):
        self.set_status(204)
        self.finish()
    
    def write_json(self, data, status=200):
        self.set_status(status)
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps(data, ensure_ascii=False))
    
    def get_current_user(self):
        return self.get_secure_cookie("user")
    
    def get_logged_in_user(self):
        username = self.get_current_user()
        if not username:
            return None
        if isinstance(username, bytes):
            username = username.decode("utf-8")
        return UserModel.get_by_username(username)
    
    def current_user_is_admin(self):
        return is_admin(self.get_logged_in_user())

    def get_linked_doctor(self):
        return get_linked_doctor(self.get_logged_in_user())

    def get_doctor_scope_id(self):
        doctor = self.get_linked_doctor()
        return str(doctor.id) if doctor else ""

    def doctor_can_access_record(self, doctor_id):
        user = self.get_logged_in_user()
        if not is_doctor(user):
            return True
        return doctor_id_matches_user(user, doctor_id)

    def deny_doctor_scope(self, message="无权访问其他医生的数据"):
        self.write_json({"code": -1, "message": message}, 403)
        self.finish()
    
    def render(self, template, **kwargs):
        user = self.get_logged_in_user()
        kwargs.setdefault("current_user", user)
        kwargs.setdefault("is_admin", is_admin(user))
        kwargs.setdefault("is_doctor", is_doctor(user))
        super().render(template, **kwargs)
    
    def prepare(self):
        if self.request.method == "OPTIONS":
            return
        
        path = self.request.path
        if path in PUBLIC_PATHS or path.startswith("/static"):
            return
        
        user = self.get_logged_in_user()
        if not user:
            return
        
        if is_admin(user):
            if not path.startswith("/api/"):
                page = path.strip("/").split("/")[0] if path != "/" else "home"
                if not is_page_allowed(user, page):
                    self.redirect(get_login_redirect(user))
                    self.finish()
            return
        
        if is_doctor(user):
            if path.startswith("/api/"):
                if path == "/api/auth/me":
                    return
                if not is_doctor_api_allowed(path, self.request.method):
                    self.write_json({"code": -1, "message": "无权访问该功能"}, 403)
                    self.finish()
                return
            
            page = path.strip("/").split("/")[0] if path != "/" else "home"
            if not is_page_allowed(user, page):
                self.redirect(get_login_redirect(user))
                self.finish()
            return
        
        if path.startswith("/api/"):
            if path == "/api/auth/me":
                return
            if not is_user_api_allowed(path, self.request.method):
                self.write_json({"code": -1, "message": "无权访问该功能"}, 403)
                self.finish()
            return
        
        page = path.strip("/").split("/")[0] if path != "/" else "home"
        if not is_page_allowed(user, page):
            self.redirect(get_login_redirect(user))
            self.finish()
