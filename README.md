# XHU_AIGC_Work

本仓库包含两个基于 AI 技术开发的项目：AI 设计指导工具 **Impeccable** 和医院挂号预约系统。

---

## 🎨 XHUAgentOS (Impeccable)

AI 编码代理的设计指导工具，为 AI 编码工具提供专业的前端设计指导能力。

### 核心功能模块

#### 1. 设计命令系统
提供 23 个专业设计命令，覆盖完整的设计工作流：

| 命令类别 | 命令 | 功能描述 |
|---------|------|----------|
| **项目初始化** | `init` | 收集设计上下文，生成 PRODUCT.md 和 DESIGN.md |
| | `document` | 从现有代码生成 DESIGN.md |
| **设计规划** | `shape` | 编写代码前规划 UX/UI |
| | `craft` | 完整的设计到构建流程，支持可视化迭代 |
| **设计审查** | `critique` | UX 设计审查：层级、清晰度、情感共鸣 |
| | `audit` | 技术质量检查：可访问性、性能、响应式 |
| **优化完善** | `polish` | 最终优化、设计系统对齐、发布准备 |
| | `harden` | 错误处理、国际化、边缘情况处理 |
| | `optimize` | 性能优化 |
| **视觉设计** | `colorize` | 策略性色彩引入 |
| | `typeset` | 字体选择、层级、尺寸优化 |
| | `layout` | 布局、间距、视觉节奏修复 |
| | `animate` | 添加有目的的动画效果 |
| | `bolder` | 增强平淡设计的视觉冲击力 |
| | `quieter` | 降低过度设计的视觉强度 |
| | `distill` | 剥离冗余，保留核心 |
| | `delight` | 添加令人愉悦的交互细节 |
| | `overdrive` | 添加技术特效 |
| **用户体验** | `clarify` | 改善模糊的 UX 文案 |
| | `adapt` | 适配不同设备 |
| | `onboard` | 首次运行流程、空状态、激活路径 |
| **设计系统** | `extract` | 提取可复用组件和设计令牌 |
| **实时迭代** | `live` | 浏览器可视化变体模式，实时迭代 UI 元素 |

#### 2. 反模式检测引擎
内置 41 条确定性检测器规则，自动识别 AI 生成 UI 的常见问题：

- **AI 痕迹检测**：侧边框装饰、渐变文字、紫色/青色配色、嵌套卡片、弹性缓动等
- **设计质量检测**：对比度不足、行距过宽/过窄、字体层级扁平、触摸目标过小等
- **布局问题检测**：单调间距、卡片滥用、内容溢出等

#### 3. 实时代码迭代
支持浏览器端实时预览和编辑：
- 可视化变体模式
- 手动编辑缓冲区管理
- 会话状态持久化
- Svelte 组件支持

#### 4. 跨平台支持
兼容主流 AI 编码工具：
- Cursor、Claude Code、Gemini CLI、Codex CLI
- GitHub Copilot、Trae、Rovo Dev、Qoder

### 技术架构

```
├── skill/                    # 核心技能模块
│   ├── SKILL.src.md          # 技能定义入口
│   ├── reference/            # 23个命令参考文档
│   ├── scripts/              # 辅助脚本
│   │   └── live/             # 实时迭代脚本
│   └── agents/               # 子代理配置
├── cli/                      # 命令行工具
│   ├── engine/               # 检测引擎
│   │   ├── registry/         # 反模式规则注册
│   │   ├── rules/            # 检测规则实现
│   │   └── browsers/         # 浏览器适配
│   └── bin/                  # CLI 入口
└── extension/                # 浏览器扩展
```

### 安装方式

```bash
# CLI 安装（推荐）
npx impeccable skills install

# Git 子模块方式
git submodule add https://github.com/pbakaus/impeccable .impeccable
npx impeccable skills link --source=.impeccable --providers=claude,cursor
```

### 使用示例

```bash
# 初始化项目
/impeccable init

# 设计审查
/impeccable critique landing

# 运行审计
/impeccable audit blog

# 最终优化
/impeccable polish checkout

# 实时迭代
/impeccable live
```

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

### API 接口

| 模块 | 接口 | 方法 |
|------|------|------|
| 认证 | `/login` | POST |
| | `/register` | POST |
| 患者 | `/api/patients` | GET/POST |
| | `/api/patients/{id}` | GET/PUT/DELETE |
| 医生 | `/api/doctors` | GET/POST |
| | `/api/doctors/{id}` | GET/PUT/DELETE |
| 预约 | `/api/appointments` | GET/POST |
| | `/api/appointments/{id}` | GET/PUT/DELETE |

### 快速开始

```bash
cd Hospital/app
python app.py
```

访问地址：http://localhost:8888

默认管理员账号：`admin` / `admin`

---

## 📄 许可证

- **XHUAgentOS (Impeccable)**：Apache 2.0 License
- **Hospital**：MIT License

---

## 📞 联系方式

如有问题或建议，请提交 Issue 或联系项目维护者。