"""协作沟通模块 - 控制器"""
import json
import tornado.web
import asyncio
from openai import AsyncOpenAI
from app.controllers.base import BaseHandler
from app.models.collaboration import CollabGroupRepository, CollabMemberRepository, CollabMessageRepository
from app.services.api_skill_executor import execute_api_skill, find_api_skills


class CollabPageHandler(BaseHandler):
    """群组列表页面"""
    @tornado.web.authenticated
    def get(self):
        self.render("collaboration/list.html", title="协作沟通")


class CollabChatPageHandler(BaseHandler):
    """群聊聊天页面"""
    @tornado.web.authenticated
    def get(self):
        group_id = int(self.get_argument("group_id", 0))
        group = CollabGroupRepository.get_by_id(group_id)
        if not group:
            self.redirect("/collaboration/list")
            return
        members = CollabMemberRepository.get_members(group_id)
        self.render("collaboration/chat.html", title=group['name'], group=group, members=members)


class CollabApiHandler(BaseHandler):
    """群组 CRUD + 成员管理 API"""

    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "list")
        user = self.current_user
        user_id = user['id'] if user else 0

        if action == "members":
            group_id = int(self.get_argument("group_id", 0))
            members = CollabMemberRepository.get_members(group_id)
            self.write({"code": 0, "data": members})
            return

        if action == "available_users":
            group_id = self.get_argument("group_id", None)
            if group_id:
                group_id = int(group_id)
            users = CollabMemberRepository.get_available_users(group_id)
            self.write({"code": 0, "data": users})
            return

        if action == "available_employees":
            group_id = self.get_argument("group_id", None)
            if group_id:
                group_id = int(group_id)
            employees = CollabMemberRepository.get_available_employees(group_id)
            self.write({"code": 0, "data": employees})
            return

        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        rows, total = CollabGroupRepository.get_list(page, limit, user_id)
        self.write({"code": 0, "msg": "", "count": total, "data": rows})

    @tornado.web.authenticated
    def post(self):
        action = self.get_argument("action", "")
        user = self.current_user
        user_id = user['id'] if user else 0

        if action == "add":
            name = self.get_argument("name", "").strip()
            description = self.get_argument("description", "")
            if not name:
                return self.write({"code": 1, "msg": "群组名称不能为空"})
            gid = CollabGroupRepository.create(name, user_id, description)
            self.write({"code": 0, "msg": "群组创建成功", "data": {"id": gid}})

        elif action == "edit":
            group_id = int(self.get_argument("id", 0))
            name = self.get_argument("name", "").strip()
            description = self.get_argument("description", "")
            if not group_id or not name:
                return self.write({"code": 1, "msg": "参数错误"})
            CollabGroupRepository.update(group_id, name, description)
            self.write({"code": 0, "msg": "修改成功"})

        elif action == "delete":
            group_id = int(self.get_argument("id", 0))
            CollabGroupRepository.delete(group_id)
            self.write({"code": 0, "msg": "删除成功"})

        elif action == "batch_delete":
            ids_str = self.get_argument("ids", "")
            ids = [int(i) for i in ids_str.split(",") if i.strip().isdigit()]
            if CollabGroupRepository.delete_batch(ids):
                self.write({"code": 0, "msg": "批量删除成功"})
            else:
                self.write({"code": 1, "msg": "没有可删除的记录"})

        # ---- 成员管理 ----
        elif action == "invite_user":
            group_id = int(self.get_argument("group_id", 0))
            target_user_id = int(self.get_argument("user_id", 0))
            if not group_id or not target_user_id:
                return self.write({"code": 1, "msg": "参数错误"})
            CollabMemberRepository.add_member(group_id, 'user', target_user_id)
            self.write({"code": 0, "msg": "邀请用户成功"})

        elif action == "invite_employee":
            group_id = int(self.get_argument("group_id", 0))
            employee_id = int(self.get_argument("employee_id", 0))
            if not group_id or not employee_id:
                return self.write({"code": 1, "msg": "参数错误"})
            CollabMemberRepository.add_member(group_id, 'employee', employee_id)
            self.write({"code": 0, "msg": "邀请数字员工成功"})

        elif action == "remove_member":
            group_id = int(self.get_argument("group_id", 0))
            member_type = self.get_argument("member_type", "")
            member_id = int(self.get_argument("member_id", 0))
            if not group_id or not member_type or not member_id:
                return self.write({"code": 1, "msg": "参数错误"})
            CollabMemberRepository.remove_member(group_id, member_type, member_id)
            self.write({"code": 0, "msg": "移除成员成功"})

        elif action == "invite_batch":
            group_id = int(self.get_argument("group_id", 0))
            user_ids = self.get_argument("user_ids", "")  # 逗号分隔
            employee_ids = self.get_argument("employee_ids", "")  # 逗号分隔
            if not group_id:
                return self.write({"code": 1, "msg": "参数错误"})
            if user_ids:
                for uid in user_ids.split(","):
                    uid = uid.strip()
                    if uid.isdigit():
                        CollabMemberRepository.add_member(group_id, 'user', int(uid))
            if employee_ids:
                for eid in employee_ids.split(","):
                    eid = eid.strip()
                    if eid.isdigit():
                        CollabMemberRepository.add_member(group_id, 'employee', int(eid))
            self.write({"code": 0, "msg": "批量邀请成功"})

        else:
            self.write({"code": 1, "msg": "未知操作"})


class CollabChatApiHandler(BaseHandler):
    """群聊消息 API —— 获取消息 / 发送消息 / AI流式回复"""

    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "messages")
        group_id = int(self.get_argument("group_id", 0))

        if not group_id:
            self.write({"code": 1, "msg": "group_id 必填"})
            return

        if action == "messages":
            limit = int(self.get_argument("limit", 100))
            before_id = self.get_argument("before_id", None)
            if before_id:
                before_id = int(before_id)
            messages = CollabMessageRepository.get_messages(group_id, limit, before_id)
            self.write({"code": 0, "data": messages})
            return

        if action == "group_info":
            group = CollabGroupRepository.get_by_id(group_id)
            members = CollabMemberRepository.get_members(group_id)
            self.write({"code": 0, "data": {"group": group, "members": members}})
            return

        self.write({"code": 1, "msg": "未知操作"})

    @tornado.web.authenticated
    async def post(self):
        action = self.get_argument("action", "")
        user = self.current_user
        user_id = user['id'] if user else 0

        if action == "send":
            group_id = int(self.get_argument("group_id", 0))
            content = self.get_argument("content", "").strip()
            mentioned_id = self.get_argument("mentioned_id", None)
            # 防御：前端可能传字符串 "null" / "undefined" / 空字符串
            if mentioned_id and mentioned_id not in ("null", "undefined", ""):
                try:
                    mentioned_id = int(mentioned_id)
                except (ValueError, TypeError):
                    mentioned_id = None
            else:
                mentioned_id = None

            if not group_id or not content:
                self.write({"code": 1, "msg": "群组ID和消息内容不能为空"})
                return

            # 保存用户消息
            msg_id = CollabMessageRepository.add_message(group_id, 'user', user_id, content, mentioned_id)

            # 如果@了数字员工，需要AI回复
            if mentioned_id:
                await self._handle_employee_reply(group_id, mentioned_id, content, user_id, msg_id)
            else:
                # 检查消息中是否包含 @数字员工名称 的模式
                await self._handle_mention_reply(group_id, content, user_id, msg_id)

        else:
            self.write({"code": 1, "msg": "未知操作"})

    def _send_sse_event(self, data: dict, done: bool = False):
        """发送SSE事件片段（不设置headers，调用者需先设置）"""
        payload = dict(data)
        payload['done'] = done
        self.write(f"data: {json.dumps(payload, ensure_ascii=False)}\n\n")

    async def _handle_employee_reply(self, group_id, employee_id, content, user_id, trigger_msg_id):
        """处理对数字员工的@回复 —— 优先调用API技能，无则降级AI"""
        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Connection", "keep-alive")
        self.set_header("X-Accel-Buffering", "no")

        emp_info = CollabMessageRepository.get_employee_info(employee_id)
        if not emp_info:
            self._send_sse_event({"error": True, "content": "数字员工不存在或已被删除。"}, done=True)
            await self.flush()
            self.finish()
            return

        # 提取用户真实问题（去掉@提及部分）
        import re
        clean_query = re.sub(r'@\S+\s*', '', content).strip()
        if not clean_query:
            clean_query = content

        # ---- 优先：尝试执行 API 技能 ----
        api_skills = find_api_skills(emp_info)
        if api_skills:
            await self._execute_api_skills(group_id, employee_id, emp_info, api_skills, clean_query, content, trigger_msg_id)
            return

        # ---- 降级：AI 模型回复 ----
        actual_model = emp_info.get('model_id_name') or emp_info.get('model_name', '')
        if not emp_info.get('api_key') or not actual_model:
            self._send_sse_event({"error": True, "content": f"数字员工「{emp_info['name']}」未绑定AI模型，且没有可执行的API技能。请在数字员工管理中为其绑定模型引擎或API技能。"}, done=True)
            await self.flush()
            self.finish()
            return

        prompt = self._build_employee_prompt(emp_info, content)
        await self._stream_ai_response(group_id, employee_id, emp_info, prompt, trigger_msg_id)

    async def _handle_mention_reply(self, group_id, content, user_id, trigger_msg_id):
        """解析消息中的@数字员工，自动触发回复（优先API技能）"""
        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Connection", "keep-alive")
        self.set_header("X-Accel-Buffering", "no")

        members = CollabMemberRepository.get_members(group_id)
        employees = [m for m in members if m['member_type'] == 'employee']

        if not employees:
            self._send_sse_event({"error": True, "content": "当前群组没有数字员工。"}, done=True)
            await self.flush()
            self.finish()
            return

        import re
        mentioned_emp = None
        for emp in employees:
            emp_name = emp.get('display_name', '') or emp.get('member_name', '')
            if emp_name and ('@' + emp_name) in content:
                mentioned_emp = emp
                break

        if not mentioned_emp:
            self._send_sse_event({"error": True, "content": "未在消息中找到@提及的数字员工。"}, done=True)
            await self.flush()
            self.finish()
            return

        employee_id = mentioned_emp['member_id']
        emp_info = CollabMessageRepository.get_employee_info(employee_id)
        if not emp_info:
            self._send_sse_event({"error": True, "content": "数字员工不存在或已被删除。"}, done=True)
            await self.flush()
            self.finish()
            return

        # 提取真实问题
        clean_query = re.sub(r'@\S+\s*', '', content).strip()
        if not clean_query:
            clean_query = content

        # ---- 优先：尝试执行 API 技能 ----
        api_skills = find_api_skills(emp_info)
        if api_skills:
            await self._execute_api_skills(group_id, employee_id, emp_info, api_skills, clean_query, content, trigger_msg_id)
            return

        # ---- 降级：AI 模型回复 ----
        actual_model = emp_info.get('model_id_name') or emp_info.get('model_name', '')
        if not emp_info.get('api_key') or not actual_model:
            self._send_sse_event({"error": True, "content": f"数字员工「{emp_info['name']}」未绑定AI模型，且没有可执行的API技能。"}, done=True)
            await self.flush()
            self.finish()
            return

        prompt = self._build_employee_prompt(emp_info, content)
        await self._stream_ai_response(group_id, employee_id, emp_info, prompt, trigger_msg_id)

    async def _execute_api_skills(self, group_id, employee_id, emp_info, api_skills, clean_query, original_content, trigger_msg_id):
        """执行API类型技能，通过SSE返回结果"""
        emp_name = emp_info['name']
        total_skills = len(api_skills)

        # 检查 query 是否为空
        if not clean_query or not clean_query.strip():
            self._send_sse_event({
                "status": "thinking",
                "status_text": f"⚠️ 请提供具体问题，如：@英语老师tim average"
            })
            await self.flush()
            self._send_sse_event({
                "content": f"👋 你好！我是「{emp_name}」，请告诉我你想查询什么？\n\n"
                           f"💡 用法示例：\n@英语老师tim average\n@百科助手 人工智能",
                "employee_id": employee_id,
                "emp_name": emp_name
            })
            await self.flush()
            CollabMessageRepository.add_message(group_id, 'employee', employee_id,
                f"👋 你好！我是「{emp_name}」，请告诉我你想查询什么？\n\n💡 用法示例：@英语老师tim average")
            self._send_sse_event({"employee_id": employee_id}, done=True)
            await self.flush()
            self.finish()
            return

        # 发送开始状态
        self._send_sse_event({
            "status": "thinking",
            "status_text": f"⚡ 正在调用 {emp_name} 的API技能（共{total_skills}个）..."
        })
        await self.flush()

        all_results = []
        success_count = 0

        for idx, skill in enumerate(api_skills):
            skill_name = skill.get('name', f'技能{idx+1}')
            api_url = skill.get('api_url', '')

            # 发送单技能执行状态
            if total_skills > 1:
                self._send_sse_event({
                    "status": "generating",
                    "status_text": f"⚡ [{idx+1}/{total_skills}] 调用「{skill_name}」..."
                })
                await self.flush()

            # 在线程池中执行同步的API调用
            import tornado.ioloop
            result = await tornado.ioloop.IOLoop.current().run_in_executor(
                None, lambda s=skill, q=clean_query: execute_api_skill(s, q)
            )

            if result.get('success'):
                success_count += 1
                # 美化结果展示
                skill_result = f"━━━ {skill_name} ━━━\n{result['content']}"
                all_results.append(skill_result)
            else:
                error_msg = result.get('error', '未知错误')
                all_results.append(f"━━━ {skill_name} ━━━\n⚠️ 调用失败: {error_msg}")

        # 拼接所有结果
        separator = "\n\n"
        final_content = separator.join(all_results)

        # 发送完成状态
        status_emoji = "✅" if success_count == total_skills else "⚠️"
        self._send_sse_event({
            "status": "generating",
            "status_text": f"{status_emoji} API调用完成 ({success_count}/{total_skills}成功)"
        })
        await self.flush()

        # 流式发送结果
        chunk_size = 5
        for i in range(0, len(final_content), chunk_size):
            chunk = final_content[i:i+chunk_size]
            self._send_sse_event({"content": chunk, "employee_id": employee_id, "emp_name": emp_name})
            await self.flush()
            await asyncio.sleep(0.008)

        # 保存到数据库
        CollabMessageRepository.add_message(group_id, 'employee', employee_id, final_content)

        self._send_sse_event({"employee_id": employee_id}, done=True)
        await self.flush()
        self.finish()

    def _build_employee_prompt(self, emp_info, content):
        """根据数字员工的角色和技能构建prompt"""
        role_desc = emp_info.get('role_desc', '')
        skills = emp_info.get('skill_details', [])

        skill_desc = ""
        has_skills = bool(skills)
        if skills:
            skill_desc = "\n【你掌握的能力】：\n"
            for sk in skills:
                skill_desc += f"- {sk['name']}：{sk.get('description', '无描述')}\n"
                if sk.get('parameters'):
                    skill_desc += f"  需要的参数：{sk['parameters']}\n"

        # 根据是否有技能来调整指令
        if has_skills:
            execution_note = (
                "\n【重要能力说明】：\n"
                "你是文本AI助手，不能真正执行代码或访问外部网络。\n"
                "但你可以基于技能描述中的知识，提供专业的方案、指导、代码示例和分析。\n"
                "如果是爬虫类任务：请提供完整的爬虫代码方案（Python/requests/BeautifulSoup等），\n"
                "说明每个步骤的作用，预估可能遇到的问题并给出解决思路。\n"
                "如果是其他技术任务：请给出具体可操作的步骤和示例代码。\n"
            )
        else:
            execution_note = ""

        prompt = f"""你是一个名为"{emp_info['name']}"的AI数字员工。

【角色定位】：
{role_desc if role_desc else '通用的AI助手，帮助用户解决问题'}

{skill_desc}
{execution_note}
---
用户在群聊中@了你，以下是用户的消息：
{content}
---

回复要求：
1. 先确认你理解了用户的需求（一句话概括）
2. 给出你的回答/方案/分析
3. 如果是爬虫类请求：提供完整的Python代码方案，说明运行方式和预期结果
4. 如果是方案类请求：分步骤清晰说明
5. 结尾给一个简短的总结或下一步建议

回复要专业、具体、可操作。不要只是泛泛而谈。"""

        return prompt

    async def _stream_ai_response(self, group_id, employee_id, emp_info, prompt, trigger_msg_id):
        """流式调用AI模型并返回SSE响应（headers由调用者设置）"""
        full_response = ""

        try:
            # 发送状态：正在思考
            self._send_sse_event({"status": "thinking", "status_text": "🤔 正在理解你的问题..."})
            await self.flush()

            client = AsyncOpenAI(
                api_key=emp_info['api_key'],
                base_url=emp_info.get('base_url', '') or None
            )
            stream = await client.chat.completions.create(
                model=emp_info.get('model_id_name') or emp_info.get('model_name', ''),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=2000,
                stream=True
            )

            # 发送状态：正在生成回复
            self._send_sse_event({"status": "generating", "status_text": "✍️ 正在生成回复..."})
            await self.flush()

            first_token = True
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                    token = chunk.choices[0].delta.content
                    if first_token:
                        first_token = False
                    full_response += token
                    self._send_sse_event({"content": token, "employee_id": employee_id, "emp_name": emp_info['name']})
                    await self.flush()

            # 保存AI回复到数据库
            if full_response:
                CollabMessageRepository.add_message(group_id, 'employee', employee_id, full_response)

            # 记录token消耗
            from app.models.model_engine import ModelEngineRepository
            if emp_info.get('model_engine_id'):
                try:
                    from app.models.db import get_connection
                    with get_connection() as conn:
                        ModelEngineRepository.add_tokens(emp_info['model_engine_id'], 0)
                except:
                    pass

            self._send_sse_event({"employee_id": employee_id}, done=True)
            await self.flush()

        except Exception as e:
            import traceback
            self._send_sse_event({"error": True, "content": f"AI调用失败: {str(e)}"}, done=True)
            await self.flush()
        finally:
            self.finish()
