from tornado.web import authenticated
from controllers.base import BaseHandler
from models.operation_log import OperationLogModel

class OperationLogHandler(BaseHandler):
    @authenticated
    def get(self):
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 10))
        module = self.get_argument("module", "")
        user_id = self.get_argument("user_id", "")
        log_type = self.get_argument("type", "")
        
        logs = OperationLogModel.get_list(page, limit, module, user_id, log_type)
        total = OperationLogModel.get_count(module, user_id, log_type)
        
        result = [log.to_dict() for log in logs]
        self.write_json({"code": 0, "data": {"list": result, "total": total}})
