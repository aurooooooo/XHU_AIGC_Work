ADMIN_ROLE_ID = 1
DOCTOR_ROLE_ID = 3

# 普通用户端可访问的页面
USER_PAGES = {"home", "appointment", "payments", "digital_employee", "profile"}

# 医生端可访问的页面
DOCTOR_PAGES = {"appointments", "schedules", "records", "ai_diagnosis", "profile"}

# 管理员端可访问的页面
ADMIN_PAGES = {
    "patients", "doctors", "departments",
    "users", "logs", "dashboard",
}

ADMIN_DEFAULT_PAGE = "dashboard"
DOCTOR_DEFAULT_PAGE = "appointments"
USER_DEFAULT_PAGE = "appointment"

# 普通用户端可访问的 API（完整读写）
USER_API_PREFIXES = (
    "/api/appointments",
    "/api/payments",
    "/api/digital_employee",
    "/api/profile",
)

# 普通用户端只读 API（预约挂号、支付结算依赖）
USER_READONLY_API_PREFIXES = (
    "/api/departments",
    "/api/doctors",
    "/api/schedules",
    "/api/patients",
)

# 医生端可访问的 API（完整读写）
DOCTOR_API_PREFIXES = (
    "/api/appointments",
    "/api/schedules",
    "/api/records",
    "/api/ai/diagnosis",
    "/api/profile",
)

# 医生端只读 API（业务页面依赖）
DOCTOR_READONLY_API_PREFIXES = (
    "/api/patients",
    "/api/doctors",
    "/api/departments",
)

PUBLIC_PATHS = {"/", "/login", "/register", "/logout"}


def is_admin(user):
    return user is not None and user.role_id == ADMIN_ROLE_ID


def is_doctor(user):
    return user is not None and user.role_id == DOCTOR_ROLE_ID


def is_regular_user(user):
    return user is not None and not is_admin(user) and not is_doctor(user)


def is_user_page(page):
    return page in USER_PAGES


def is_doctor_page(page):
    return page in DOCTOR_PAGES


def is_admin_page(page):
    return page in ADMIN_PAGES


def get_default_page(user):
    if is_admin(user):
        return ADMIN_DEFAULT_PAGE
    if is_doctor(user):
        return DOCTOR_DEFAULT_PAGE
    return "home"


def get_login_redirect(user):
    if is_admin(user):
        return "/" + ADMIN_DEFAULT_PAGE
    if is_doctor(user):
        return "/" + DOCTOR_DEFAULT_PAGE
    return "/" + USER_DEFAULT_PAGE


def is_page_allowed(user, page):
    if is_admin(user):
        return page in ADMIN_PAGES
    if is_doctor(user):
        return page in DOCTOR_PAGES
    return page in USER_PAGES


def _match_api_prefix(path, prefixes):
    for prefix in prefixes:
        if path == prefix or path.startswith(prefix + "/"):
            return True
    return False


def is_user_api_allowed(path, method):
    method = method.upper()
    if _match_api_prefix(path, USER_API_PREFIXES):
        return True
    if method == "GET" and _match_api_prefix(path, USER_READONLY_API_PREFIXES):
        return True
    return False


def is_doctor_api_allowed(path, method):
    method = method.upper()
    if _match_api_prefix(path, DOCTOR_API_PREFIXES):
        return True
    if method == "GET" and _match_api_prefix(path, DOCTOR_READONLY_API_PREFIXES):
        return True
    return False
