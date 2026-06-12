from tornado.web import authenticated
from controllers.base import BaseHandler
import requests
import json

class AIDiagnosisHandler(BaseHandler):
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        data = json.loads(data)
        symptoms = data.get("symptoms", "")
        
        if not symptoms:
            self.write_json({"code": -1, "message": "请输入患者症状描述"}, 400)
            return
        
        api_key = "sk-aigc-3c0e22d962f543b2f4982463ba8f325b8620f3d4"
        api_url = "https://aigc-api.aitoolcore.com/api/v1/chat/completions"
        model_name = "deepseek-v3.2"
        
        prompt = f"""
你是一位专业的诊断分析助手，专门用于辅助医生进行疾病诊断。请根据患者描述的症状，给出专业的诊断建议和治疗方案。

患者症状：
{symptoms}

请按照以下格式输出：
【诊断结果】：你的诊断结论
【治疗方案】：详细的治疗建议

注意：
1. 只提供医学相关的诊断和治疗建议
2. 不要回答与医疗诊断无关的问题
3. 如果信息不足，建议进一步检查
4. 你的回答仅供参考，不能替代专业医生的诊断
"""
        
        try:
            response = requests.post(
                api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                },
                json={
                    "model": model_name,
                    "messages": [
                        {"role": "system", "content": "你是一位专业的诊断分析助手，专门用于辅助医生进行疾病诊断。"},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7
                },
                timeout=60
            )
            
            response.raise_for_status()
            result = response.json()
            
            if result.get("choices") and len(result["choices"]) > 0:
                content = result["choices"][0]["message"]["content"]
                self.write_json({"code": 0, "message": "success", "data": content})
            else:
                self.write_json({"code": -1, "message": "AI返回结果异常"}, 500)
        
        except requests.exceptions.RequestException as e:
            self.write_json({"code": -1, "message": f"AI接口调用失败: {str(e)}"}, 500)
            return