from tornado.web import authenticated
from controllers.base import BaseHandler
from models.system_config import SystemConfigModel

class SystemConfigHandler(BaseHandler):
    @authenticated
    def get(self):
        configs = SystemConfigModel.get_all()
        config_dict = {c.key: c.value for c in configs}
        self.write_json({"code": 0, "data": config_dict})
    
    @authenticated
    def put(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        for key, value in data.items():
            SystemConfigModel.set(key, value)
        self.write_json({"code": 0, "message": "配置更新成功"})
