import tornado.ioloop
import tornado.web
import tornado.autoreload
import os
from controllers.auth import AuthHandler
from controllers.auth_me import AuthMeHandler
from controllers.home import HomeHandler
from controllers.user import UserHandler
from controllers.role import RoleHandler
from controllers.menu import MenuHandler
from controllers.permission import PermissionHandler
from controllers.patient import PatientHandler
from controllers.doctor import DoctorHandler
from controllers.department import DepartmentHandler
from controllers.appointment import AppointmentHandler
from controllers.schedule import ScheduleHandler
from controllers.payment import PaymentHandler
from controllers.operation_log import OperationLogHandler
from controllers.medical_record import MedicalRecordHandler
from controllers.register import RegisterHandler
from controllers.system_config import SystemConfigHandler
from controllers.ai_diagnosis import AIDiagnosisHandler
from controllers.dashboard import DashboardHandler
from controllers.digital_employee import DigitalEmployeeHandler
from controllers.profile import ProfileHandler
from models.db import init_db

class Application(tornado.web.Application):
    def __init__(self):
        handlers = [
            (r"/", AuthHandler),
            (r"/login", AuthHandler),
            (r"/logout", AuthHandler),
            (r"/api/auth/me", AuthMeHandler),
            (r"/register", RegisterHandler),
            (r"/(home|appointment|payments|profile|patients|doctors|departments|appointments|schedules|records|users|logs|ai_diagnosis|dashboard|digital_employee)", HomeHandler),
            (r"/api/profile", ProfileHandler),
            (r"/api/users", UserHandler),
            (r"/api/users/(\d+)", UserHandler),
            (r"/api/roles", RoleHandler),
            (r"/api/roles/(\d+)", RoleHandler),
            (r"/api/menus", MenuHandler),
            (r"/api/permissions", PermissionHandler),
            (r"/api/patients", PatientHandler),
            (r"/api/patients/(\d+)", PatientHandler),
            (r"/api/doctors", DoctorHandler),
            (r"/api/doctors/(\d+)", DoctorHandler),
            (r"/api/departments", DepartmentHandler),
            (r"/api/departments/(\d+)", DepartmentHandler),
            (r"/api/appointments", AppointmentHandler),
            (r"/api/appointments/(\d+)", AppointmentHandler),
            (r"/api/schedules", ScheduleHandler),
            (r"/api/schedules/(\d+)", ScheduleHandler),
            (r"/api/payments", PaymentHandler),
            (r"/api/payments/(\d+)", PaymentHandler),
            (r"/api/logs", OperationLogHandler),
            (r"/api/records", MedicalRecordHandler),
            (r"/api/records/(\d+)", MedicalRecordHandler),
            (r"/api/system/config", SystemConfigHandler),
            (r"/api/ai/diagnosis", AIDiagnosisHandler),
            (r"/api/dashboard", DashboardHandler),
            (r"/api/digital_employee", DigitalEmployeeHandler),
        ]
        
        settings = {
            "template_path": os.path.join(os.path.dirname(__file__), "templates"),
            "static_path": os.path.join(os.path.dirname(__file__), "static"),
            "debug": True,
            "cookie_secret": "hospital_app_secret_key_2024",
            "login_url": "/login",
        }
        
        super(Application, self).__init__(handlers, **settings)

def main():
    init_db()
    app = Application()
    app.listen(8888)
    print("Server started on http://localhost:8888")
    tornado.autoreload.start()
    tornado.ioloop.IOLoop.current().start()

if __name__ == "__main__":
    main()
