from tornado.web import authenticated
from controllers.base import BaseHandler
from utils.permissions import get_default_page, get_login_redirect, is_page_allowed

class HomeHandler(BaseHandler):
    @authenticated
    def get(self, page=None):
        user = self.get_logged_in_user()
        page = page or get_default_page(user)
        
        if not is_page_allowed(user, page):
            self.redirect(get_login_redirect(user))
            return
        
        page_map = {
            "home": "home.html",
            "appointment": "appointment.html",
            "payments": "payments.html",
            "patients": "patients.html",
            "doctors": "doctors.html",
            "departments": "departments.html",
            "appointments": "appointments.html",
            "schedules": "schedules.html",
            "records": "records.html",
            "users": "users.html",
            "logs": "logs.html",
            "ai_diagnosis": "ai_diagnosis.html",
            "dashboard": "dashboard.html",
            "digital_employee": "digital_employee.html",
            "profile": "profile.html",
        }
        
        template = page_map.get(page, "home.html")
        self.render(template)
