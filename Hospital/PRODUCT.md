# 医院挂号预约系统 - 产品规格文档

## 1. 产品概述

医院挂号预约系统是一个基于 Tornado + Bootstrap 的现代化医疗预约管理平台，旨在提升医院服务效率，优化患者就诊体验。

## 2. 功能模块

### 2.1 用户认证
- 用户登录/注册
- 密码加密存储
- Session 管理

### 2.2 患者管理
- 患者信息录入
- 患者信息查询与编辑
- 患者列表分页展示

### 2.3 医生管理
- 医生信息管理
- 科室关联
- 职称管理

### 2.4 科室管理
- 科室信息维护
- 科室位置管理

### 2.5 预约管理
- 预约创建
- 预约状态管理
- 预约查询

### 2.6 排班管理
- 医生排班设置
- 号源管理

### 2.7 病历管理
- 病历记录
- 诊断信息存储

### 2.8 系统管理
- 用户管理
- 角色管理
- 菜单管理

## 3. 技术架构

### 3.1 后端技术栈
- Web框架：Tornado 6.x
- 数据库：SQLite（默认）/ MySQL（可选）
- 数据库驱动：sqlite3 / pymysql

### 3.2 前端技术栈
- UI框架：Bootstrap 5.3.8
- 图表库：ECharts 5.x
- 图标库：FontAwesome 5.15.4

## 4. 数据模型

### 4.1 用户表 (users)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键 |
| username | TEXT | 用户名 |
| password | TEXT | 密码(MD5) |
| name | TEXT | 姓名 |
| phone | TEXT | 手机号 |
| role_id | INTEGER | 角色ID |

### 4.2 患者表 (patients)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键 |
| name | TEXT | 姓名 |
| id_card | TEXT | 身份证号 |
| phone | TEXT | 手机号 |
| gender | TEXT | 性别 |
| birthday | TEXT | 出生日期 |
| address | TEXT | 地址 |

### 4.3 医生表 (doctors)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键 |
| name | TEXT | 姓名 |
| department_id | INTEGER | 科室ID |
| title | TEXT | 职称 |
| specialty | TEXT | 专业特长 |

### 4.4 预约表 (appointments)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键 |
| patient_id | INTEGER | 患者ID |
| doctor_id | INTEGER | 医生ID |
| schedule_id | INTEGER | 排班ID |
| appt_date | TEXT | 预约日期 |
| status | TEXT | 状态(pending/confirmed/visited/canceled) |

## 5. API 接口

### 5.1 认证接口
- `POST /login` - 用户登录
- `POST /register` - 用户注册
- `DELETE /login` - 用户退出

### 5.2 患者接口
- `GET /api/patients` - 获取患者列表
- `POST /api/patients` - 创建患者
- `GET /api/patients/{id}` - 获取患者详情
- `PUT /api/patients/{id}` - 更新患者
- `DELETE /api/patients/{id}` - 删除患者

### 5.3 医生接口
- `GET /api/doctors` - 获取医生列表
- `POST /api/doctors` - 创建医生
- `GET /api/doctors/{id}` - 获取医生详情
- `PUT /api/doctors/{id}` - 更新医生
- `DELETE /api/doctors/{id}` - 删除医生

### 5.4 预约接口
- `GET /api/appointments` - 获取预约列表
- `POST /api/appointments` - 创建预约
- `GET /api/appointments/{id}` - 获取预约详情
- `PUT /api/appointments/{id}` - 更新预约
- `DELETE /api/appointments/{id}` - 删除预约

## 6. 部署说明

### 6.1 环境要求
- Python 3.8+
- Tornado 6.x
- SQLite（内置）或 MySQL 5.7+

### 6.2 启动方式
```bash
cd app
python app.py
```

### 6.3 访问地址
- 开发环境：http://localhost:8888
- 默认管理员账号：admin/admin

## 7. 安全考虑

- 密码使用 MD5 加密存储
- 使用 Tornado 安全 Cookie
- 接口权限控制
- SQL 注入防护

## 8. 版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| 1.0.0 | 2026| 初始版本 |