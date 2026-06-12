import sqlite3
import os
import hashlib
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "hospital.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def fix_schema():
    """兼容旧数据库：添加缺失的列"""
    conn = get_db()
    cursor = conn.cursor()

    def add_column(table, col, defi):
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col} {defi}")
        except sqlite3.OperationalError:
            pass

    add_column("doctors", "fee", "REAL DEFAULT 50")
    add_column("doctors", "status", "TEXT DEFAULT 'active'")

    add_column("schedules", "session_type", "TEXT NOT NULL DEFAULT 'morning'")
    add_column("schedules", "pre_hold_num", "INTEGER DEFAULT 0")
    add_column("schedules", "status", "TEXT DEFAULT 'available'")
    add_column("schedules", "room_number", "TEXT")
    add_column("schedules", "updated_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

    add_column("appointments", "order_no", "TEXT")
    add_column("appointments", "amount", "REAL DEFAULT 0.0")
    add_column("appointments", "payment_status", "TEXT DEFAULT 'unpaid'")
    add_column("appointments", "pre_hold_expire_time", "TEXT")
    add_column("appointments", "checked_in", "INTEGER DEFAULT 0")
    add_column("appointments", "queue_number", "INTEGER")
    add_column("appointments", "updated_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    add_column("users", "patient_id", "INTEGER REFERENCES patients(id)")
    add_column("payments", "patient_id", "INTEGER")
    add_column("payments", "total_amount", "REAL DEFAULT 0")
    add_column("payments", "personal_amount", "REAL DEFAULT 0")
    add_column("payments", "insurance_amount", "REAL DEFAULT 0")
    add_column("payments", "pay_method", "TEXT")
    add_column("payments", "status", "TEXT DEFAULT 'completed'")

    conn.commit()
    conn.close()

def init_data():
    fix_schema()
    conn = get_db()
    cursor = conn.cursor()

    # 1. 科室数据
    departments = [
        ("内科", "负责常见病、多发病的诊治", "门诊楼1层"),
        ("外科", "负责手术及外科疾病诊治", "门诊楼2层"),
        ("妇产科", "妇科及产科疾病诊治", "门诊楼3层"),
        ("儿科", "儿童疾病诊治", "门诊楼1层东侧"),
        ("骨科", "骨骼肌肉系统疾病", "门诊楼2层西侧"),
        ("眼科", "眼部疾病诊治", "门诊楼4层"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO departments (name, description, location) VALUES (?, ?, ?)",
        departments
    )
    conn.commit()

    cursor.execute("SELECT id, name FROM departments")
    dept_map = {row["name"]: row["id"] for row in cursor.fetchall()}

    # 2. 医生数据
    doctors = [
        ("张伟", dept_map.get("内科"), "主任医师", "13800138001", "心血管疾病", 50),
        ("李娜", dept_map.get("内科"), "副主任医师", "13800138002", "呼吸系统疾病", 40),
        ("王强", dept_map.get("外科"), "主任医师", "13800138003", "普外科手术", 60),
        ("赵敏", dept_map.get("妇产科"), "副主任医师", "13800138004", "高危妊娠", 45),
        ("刘洋", dept_map.get("儿科"), "主治医师", "13800138005", "小儿呼吸", 35),
        ("陈静", dept_map.get("骨科"), "主任医师", "13800138006", "关节置换", 55),
        ("杨波", dept_map.get("眼科"), "副主任医师", "13800138007", "白内障手术", 40),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO doctors (name, department_id, title, phone, specialty, fee) VALUES (?, ?, ?, ?, ?, ?)",
        doctors
    )
    conn.commit()

    cursor.execute("SELECT id, name FROM doctors")
    doctor_map = {row["name"]: row["id"] for row in cursor.fetchall()}

    # 3. 患者数据 - 20个患者
    patients = [
        ("王芳", "110101199001011234", "13900139001", "女", "1990-01-01", "北京市朝阳区"),
        ("李明", "110101198505056789", "13900139002", "男", "1985-05-05", "北京市海淀区"),
        ("张华", "110101200003032221", "13900139003", "女", "2000-03-03", "北京市西城区"),
        ("赵强", "110101197808084444", "13900139004", "男", "1978-08-08", "北京市东城区"),
        ("刘丽", "110101199510105555", "13900139005", "女", "1995-10-10", "北京市丰台区"),
        ("陈刚", "110101198812126666", "13900139006", "男", "1988-12-12", "北京市朝阳区"),
        ("杨梅", "110101199203037777", "13900139007", "女", "1992-03-03", "北京市海淀区"),
        ("黄磊", "110101197506058888", "13900139008", "男", "1975-06-05", "北京市西城区"),
        ("周婷", "110101199808089999", "13900139009", "女", "1998-08-08", "北京市东城区"),
        ("吴军", "110101198210101010", "13900139010", "男", "1982-10-10", "北京市丰台区"),
        ("徐静", "110101199511111111", "13900139011", "女", "1995-11-11", "北京市石景山区"),
        ("孙伟", "110101198704042222", "13900139012", "男", "1987-04-04", "北京市门头沟区"),
        ("马丽", "110101199307073333", "13900139013", "女", "1993-07-07", "北京市房山区"),
        ("朱强", "110101198001014444", "13900139014", "男", "1980-01-01", "北京市通州区"),
        ("胡芳", "110101199602025555", "13900139015", "女", "1996-02-02", "北京市顺义区"),
        ("郭明", "110101198909096666", "13900139016", "男", "1989-09-09", "北京市昌平区"),
        ("何静", "110101199404047777", "13900139017", "女", "1994-04-04", "北京市大兴区"),
        ("林涛", "110101198312128888", "13900139018", "男", "1983-12-12", "北京市怀柔区"),
        ("高梅", "110101199106069999", "13900139019", "女", "1991-06-06", "北京市平谷区"),
        ("梁强", "110101197803031010", "13900139020", "男", "1978-03-03", "北京市密云区"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO patients (name, id_card, phone, gender, birthday, address) VALUES (?, ?, ?, ?, ?, ?)",
        patients
    )
    conn.commit()

    cursor.execute("SELECT id, name FROM patients")
    patient_map = {row["name"]: row["id"] for row in cursor.fetchall()}

    # 4. 排班数据（今天及未来6天，共7天）
    today = datetime.now().date()
    schedules = []
    session_configs = [
        ("morning", "08:00", "12:00"),
        ("afternoon", "14:00", "17:30"),
    ]

    doctor_names = ["张伟", "李娜", "王强", "赵敏", "刘洋", "陈静", "杨波"]
    for i, name in enumerate(doctor_names):
        doctor_id = doctor_map.get(name)
        if not doctor_id:
            continue
        for day_offset in range(0, 7):  # 从今天开始，包含今天
            work_date = (today + timedelta(days=day_offset)).strftime("%Y-%m-%d")
            for session_type, start_time, end_time in session_configs:
                max_num = 20 if session_type == "morning" else 15
                room = f"{101 + i}"
                schedules.append((doctor_id, work_date, session_type, start_time, end_time, max_num, room))

    cursor.executemany(
        """INSERT OR IGNORE INTO schedules
        (doctor_id, work_date, session_type, start_time, end_time, max_num, room_number)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        schedules
    )
    conn.commit()

    cursor.execute("SELECT id, doctor_id, work_date, session_type FROM schedules ORDER BY id LIMIT 10")
    schedule_rows = cursor.fetchall()

    # 5. 预约数据
    appointments = []
    patient_names = ["王芳", "李明", "张华", "赵强", "刘丽", "陈刚", "杨梅", "黄磊", "周婷", "吴军"]
    for idx, sched in enumerate(schedule_rows[:10]):
        patient_id = patient_map.get(patient_names[idx])
        if not patient_id:
            continue
        doctor_id = sched["doctor_id"]
        schedule_id = sched["id"]
        appt_date = sched["work_date"]
        amount = 50.0
        order_no = f"ORD202501{10000 + idx}"
        # 设置不同的状态
        if idx < 3:
            status = "confirmed"
            queue_number = idx + 1
        elif idx < 7:
            status = "pending_payment"
            queue_number = idx + 1
        else:
            status = "completed"
            queue_number = idx + 1
        appointments.append((patient_id, doctor_id, schedule_id, appt_date, status, order_no, amount, queue_number))

    cursor.executemany(
        """INSERT OR IGNORE INTO appointments
        (patient_id, doctor_id, schedule_id, appt_date, status, order_no, amount, queue_number)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        appointments
    )
    conn.commit()

    # 6. 病历数据
    records = [
        (patient_map.get("王芳"), doctor_map.get("张伟"), "高血压II期", "口服降压药，低盐饮食，定期复查", "血压控制良好"),
        (patient_map.get("李明"), doctor_map.get("王强"), "急性阑尾炎", "腹腔镜阑尾切除术，术后抗感染治疗", "术后恢复顺利"),
        (patient_map.get("张华"), doctor_map.get("赵敏"), "妊娠期糖尿病", "饮食控制，血糖监测，必要时胰岛素治疗", "血糖控制理想"),
        (patient_map.get("赵强"), doctor_map.get("刘洋"), "小儿支气管炎", "雾化吸入治疗，口服抗生素", "症状明显改善"),
        (patient_map.get("刘丽"), doctor_map.get("陈静"), "膝关节炎", "物理治疗，非甾体抗炎药", "关节功能有所恢复"),
        (patient_map.get("陈刚"), doctor_map.get("杨波"), "白内障", "建议手术治疗，定期复查", "等待手术安排"),
        (patient_map.get("杨梅"), doctor_map.get("张伟"), "冠心病", "药物治疗，生活方式干预", "病情稳定"),
        (patient_map.get("黄磊"), doctor_map.get("李娜"), "慢性阻塞性肺疾病", "支气管扩张剂，糖皮质激素", "肺功能改善"),
        (patient_map.get("周婷"), doctor_map.get("赵敏"), "宫颈炎", "抗生素治疗，局部用药", "炎症消退"),
        (patient_map.get("吴军"), doctor_map.get("王强"), "胆结石", "药物溶石，低脂饮食", "结石缩小"),
    ]
    cursor.executemany(
        """INSERT OR IGNORE INTO medical_records
        (patient_id, doctor_id, diagnosis, treatment, notes)
        VALUES (?, ?, ?, ?, ?)""",
        records
    )
    conn.commit()

    # 7. 用户数据（3个用户：系统管理员、医生、护士）
    users = [
        ("admin", hashlib.md5("admin".encode()).hexdigest(), "系统管理员", "13800138000", 1),
        ("doctor", hashlib.md5("123456".encode()).hexdigest(), "张伟", "13800138001", 3),
        ("nurse", hashlib.md5("123456".encode()).hexdigest(), "护士", "13900139000", 2),
    ]
    cursor.executemany(
        """INSERT OR IGNORE INTO users
        (username, password, name, phone, role_id)
        VALUES (?, ?, ?, ?, ?)""",
        users
    )
    conn.commit()

    # 8. 操作日志
    logs = [
        (1, "admin", "login", "auth", 0, "管理员登录系统", "127.0.0.1"),
        (1, "admin", "create", "department", 1, "创建科室: 内科", "127.0.0.1"),
        (1, "admin", "create", "doctor", 1, "创建医生: 张伟", "127.0.0.1"),
        (1, "admin", "create", "schedule", 1, "创建排班", "127.0.0.1"),
        (1, "admin", "create", "appointment", 1, "创建预约订单", "127.0.0.1"),
    ]
    cursor.executemany(
        """INSERT OR IGNORE INTO operation_logs
        (user_id, username, action, module, target_id, detail, ip_address)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        logs
    )
    conn.commit()

    conn.close()
    print("示例数据初始化完成！")
    print("=" * 50)
    print(f"科室数量: {len(departments)}")
    print(f"医生数量: {len(doctors)}")
    print(f"患者数量: {len(patients)}")
    print(f"排班数量: {len(schedules)}")
    print(f"预约数量: {len(appointments)}")
    print(f"病历数量: {len(records)}")
    print(f"用户数量: {len(users)}")
    print("=" * 50)
    print("默认账号:")
    print("  管理员: admin / admin")
    print("  医生: doctor1 / 123456")
    print("  护士: nurse1 / 123456")

if __name__ == "__main__":
    init_data()
