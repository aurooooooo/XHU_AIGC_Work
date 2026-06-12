# XHU_AIGC_Work

本仓库包含两个基于 AI 技术开发的项目：智能瞭望与问数系统 **XHUAgentOS** 和医院挂号预约系统 **Hospital**。

---

## � XHUAgentOS - 智能瞭望与智能问数系统

基于 Tornado 框架构建的企业级 AI 智能助手平台，集成多源数据采集、智能分析和协作沟通能力。

### 核心功能模块

#### 1. 智能瞭望采集系统
多源新闻数据自动采集引擎，支持：
- **数据源管理**：百度新闻、头条搜索、360资讯、搜狗微信等主流资讯平台
- **关键词采集**：支持自定义关键词搜索和多页采集
- **反爬机制**：智能 User-Agent 轮换、请求间隔控制、反爬验证检测
- **实时监控**：支持 Server-Sent Events 实时推送采集进度

#### 2. 深度采集模块
- 自动解析搜索跳转链接，提取真实目标 URL
- 支持 Requests 快速爬取和 Playwright 浏览器渲染两种策略
- 智能正文提取：自动识别文章内容区域（article 标签、常见内容容器类）
- 图片下载与本地化存储
- 自动降级机制：常规爬虫失败时自动切换到浏览器渲染

#### 3. 数据仓库
- 结构化存储采集数据（标题、URL、摘要、正文、图片）
- 支持批量数据入库和查询
- 数据去重与更新

#### 4. 智能舆情分析
基于规则的真实新闻舆情风险分析系统：
- **风险等级识别**：严重(critical)、高(high)、中(medium)、低(low)
- **主题分类**：网络安全、AI技术、芯片半导体、新能源、数字经济等 10+ 主题
- **关键词提取**：自动识别敏感词和风险词
- **趋势分析**：风险分布、时间趋势、来源分布统计

#### 5. AI 技能管理
- **技能配置**：支持 function_call（API调用）和 skill.md（提示词模板）两种类型
- **AI 智能生成**：根据描述自动生成技能配置
- **参数管理**：API URL、请求方法、请求头、响应路径配置

#### 6. 模型引擎
- 多 AI 模型管理（支持自定义 API Key 和 Base URL）
- 模型测试和调用
- Token 消耗统计

#### 7. 数据大屏
- 可视化仪表盘展示
- 实时图表和数据统计
- 支持文件上传分析

#### 8. 协作沟通
- 实时聊天功能
- 会话管理
- 消息存储与查询

#### 9. 系统管理
- 用户管理（注册、登录、权限控制）
- 角色管理（超级管理员、普通用户）
- 菜单管理（动态菜单配置）
- 权限管理（细粒度菜单权限控制）

### 技术架构

```
├── app/
│   ├── controllers/          # 控制器层
│   │   ├── spy.py            # 瞭望采集
│   │   ├── deep_collect.py   # 深度采集
│   │   ├── sentiment.py      # 舆情分析
│   │   ├── skill.py          # 技能管理
│   │   ├── model_engine.py   # 模型引擎
│   │   └── ...
│   ├── models/               # 数据模型层
│   ├── services/             # 业务服务层
│   ├── templates/            # 前端模板
│   └── static/               # 静态资源
├── app.py                    # 应用入口
└── uploads/                  # 文件上传目录
```

### 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| Web框架 | Tornado | 6.x |
| 数据库 | SQLite | - |
| HTML解析 | BeautifulSoup | 4.x |
| HTTP请求 | Requests | 2.x |
| 浏览器渲染 | Playwright | - |
| 前端框架 | LayUI | - |

### 快速开始

```bash
# 安装依赖
pip install tornado requests beautifulsoup4

# 启动服务
python app.py
```

**访问地址**：http://localhost:10086

**默认账号**：admin / admin888

### 核心 API 接口

| 模块 | 接口 | 方法 | 说明 |
|------|------|------|------|
| 瞭望采集 | `/api/spy/run` | GET | 执行采集任务（SSE） |
| 深度采集 | `/api/deep_collect/run` | GET | 执行深度采集 |
| 舆情分析 | `/api/sentiment` | POST | 执行舆情分析 |
| 技能管理 | `/api/skill` | GET/POST | 技能 CRUD |
| 模型引擎 | `/api/model_engine` | GET/POST | 模型管理 |
| 用户管理 | `/api/user` | GET/POST | 用户 CRUD |

---

## 🏥 Hospital - 医院挂号预约系统

基于 Tornado + Bootstrap 的现代化医疗预约管理平台。

### 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| Web框架 | Tornado | 6.x |
| 数据库 | SQLite / MySQL | - |
| UI框架 | Bootstrap | 5.3.8 |
| 图表库 | ECharts | 5.x |
| 图标库 | FontAwesome | 5.15.4 |

### 功能模块

#### 1. 用户认证模块
- 用户登录/注册
- 密码 MD5 加密存储
- Session 管理
- 权限控制

#### 2. 患者管理模块
- 患者信息录入（姓名、身份证、电话、性别、出生日期、地址）
- 患者信息查询与编辑
- 患者列表分页展示

#### 3. 医生管理模块
- 医生信息管理（姓名、科室、职称、专业特长）
- 科室关联管理
- 职称管理

#### 4. 科室管理模块
- 科室信息维护
- 科室位置管理

#### 5. 预约管理模块
- 预约创建
- 预约状态管理（待确认/已确认/已就诊/已取消）
- 预约查询

#### 6. 排班管理模块
- 医生排班设置
- 号源管理

#### 7. 病历管理模块
- 病历记录
- 诊断信息存储

#### 8. 系统管理模块
- 用户管理
- 角色管理
- 菜单管理
- 操作日志

### 数据模型

| 表名 | 核心字段 |
|------|----------|
| users | id, username, password, name, phone, role_id |
| patients | id, name, id_card, phone, gender, birthday, address |
| doctors | id, name, department_id, title, specialty |
| appointments | id, patient_id, doctor_id, schedule_id, appt_date, status |

### 快速开始

```bash
cd Hospital/app
python app.py
```

访问地址：http://localhost:8888

默认管理员账号：`admin` / `admin`

---

## 📄 许可证

- **XHUAgentOS**：MIT License
- **Hospital**：MIT License

---

## 📞 联系方式

如有问题或建议，请提交 Issue 或联系项目维护者。