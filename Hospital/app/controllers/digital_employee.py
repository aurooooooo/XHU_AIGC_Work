from tornado.web import authenticated
from controllers.base import BaseHandler
import requests
import json

class DigitalEmployeeHandler(BaseHandler):
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        data = json.loads(data)
        disease_name = data.get("disease_name", "")
        
        if not disease_name:
            self.write_json({"code": -1, "message": "请输入疾病名称"}, 400)
            return
        
        api_url = "https://v2.xxapi.cn/api/disease"
        
        try:
            response = requests.get(
                api_url,
                params={"word": disease_name},
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            
            if result.get("code") == 200:
                # API返回的data是数组，取第一个元素
                disease_data = result.get("data", [])
                if isinstance(disease_data, list) and len(disease_data) > 0:
                    self.write_json({"code": 0, "message": "success", "data": disease_data[0]})
                elif disease_data:
                    self.write_json({"code": 0, "message": "success", "data": disease_data})
                else:
                    self.write_json({"code": -1, "message": "未找到相关疾病信息"}, 404)
            else:
                self.write_json({"code": -1, "message": result.get("msg", "查询失败")}, 500)
        
        except requests.exceptions.RequestException as e:
            self.write_json({"code": -1, "message": f"接口调用失败: {str(e)}"}, 500)
            return