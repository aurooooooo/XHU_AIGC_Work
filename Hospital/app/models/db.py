import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "hospital.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            phone TEXT,
            role_id INTEGER DEFAULT 2,
            patient_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menus (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            path TEXT,
            parent_id INTEGER DEFAULT 0,
            icon TEXT,
            sort INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS permissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            location TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department_id INTEGER,
            title TEXT,
            phone TEXT,
            specialty TEXT,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (department_id) REFERENCES departments(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            id_card TEXT UNIQUE NOT NULL,
            phone TEXT,
            gender TEXT,
            birthday TEXT,
            address TEXT,
            balance REAL DEFAULT 0.0,
            encrypted_info TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id INTEGER,
            work_date TEXT NOT NULL,
            session_type TEXT NOT NULL DEFAULT 'morning',
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            max_num INTEGER DEFAULT 20,
            current_num INTEGER DEFAULT 0,
            pre_hold_num INTEGER DEFAULT 0,
            status TEXT DEFAULT 'available',
            room_number TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            schedule_id INTEGER,
            appt_date TEXT NOT NULL,
            status TEXT DEFAULT 'pending_payment',
            payment_status TEXT DEFAULT 'unpaid',
            order_no TEXT UNIQUE,
            amount REAL DEFAULT 0.0,
            pre_hold_expire_time TEXT,
            notes TEXT,
            checked_in INTEGER DEFAULT 0,
            queue_number INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id),
            FOREIGN KEY (schedule_id) REFERENCES schedules(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_no TEXT UNIQUE NOT NULL,
            appointment_id INTEGER,
            amount REAL NOT NULL,
            pay_type TEXT,
            pay_status TEXT DEFAULT 'pending',
            transaction_id TEXT,
            refund_status TEXT DEFAULT 'none',
            refund_amount REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (appointment_id) REFERENCES appointments(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medical_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            diagnosis TEXT,
            treatment TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operation_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            action TEXT,
            module TEXT,
            target_id INTEGER,
            detail TEXT,
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_configs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT UNIQUE NOT NULL,
            value TEXT,
            description TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM roles")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO roles (name, description) VALUES ('admin', '管理员'), ('user', '普通用户'), ('doctor', '医生')")
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (username, password, name, role_id) VALUES ('admin', '21232f297a57a5a743894a0e4a801fc3', '系统管理员', 1)")
    
    # 兼容升级：为已有数据库添加 fee 字段
    try:
        cursor.execute("ALTER TABLE doctors ADD COLUMN fee REAL DEFAULT 50")
    except sqlite3.OperationalError:
        pass  # 字段已存在
    
    try:
        cursor.execute("ALTER TABLE patients ADD COLUMN balance REAL DEFAULT 0.0")
    except sqlite3.OperationalError:
        pass  # 字段已存在

    try:
        cursor.execute("ALTER TABLE users ADD COLUMN patient_id INTEGER REFERENCES patients(id)")
    except sqlite3.OperationalError:
        pass  # 字段已存在

    migrate_user_patient_links(cursor)
    migrate_payments_schema(cursor)
    backfill_payments_from_appointments(cursor)
    
    # 医生测试账号姓名与医生档案对齐，便于数据隔离
    cursor.execute("UPDATE users SET name = '张伟' WHERE username = 'doctor' AND role_id = 3")
    
    conn.commit()
    conn.close()


def migrate_user_patient_links(cursor=None):
    """为普通用户建立独立的患者档案关联，避免手机号重复导致账号共用患者"""
    close_conn = False
    if cursor is None:
        conn = get_db()
        cursor = conn.cursor()
        close_conn = True

    cursor.execute("SELECT id, name, phone, patient_id FROM users WHERE role_id = 2")
    users = cursor.fetchall()
    for user in users:
        if user["patient_id"]:
            continue
        id_card = f"U{user['id']:08d}"
        cursor.execute("SELECT id FROM patients WHERE id_card = ?", (id_card,))
        row = cursor.fetchone()
        if row:
            patient_id = row["id"]
        else:
            cursor.execute(
                "INSERT INTO patients (name, id_card, phone) VALUES (?, ?, ?)",
                (user["name"], id_card, user["phone"]),
            )
            patient_id = cursor.lastrowid
        cursor.execute("UPDATE users SET patient_id = ? WHERE id = ?", (patient_id, user["id"]))

    if close_conn:
        conn.commit()
        conn.close()


def migrate_payments_schema(cursor=None):
    """升级 payments 表结构，兼容支付结算模块所需字段"""
    close_conn = False
    if cursor is None:
        conn = get_db()
        cursor = conn.cursor()
        close_conn = True

    for col, defn in (
        ("patient_id", "INTEGER"),
        ("total_amount", "REAL DEFAULT 0"),
        ("personal_amount", "REAL DEFAULT 0"),
        ("insurance_amount", "REAL DEFAULT 0"),
        ("pay_method", "TEXT"),
        ("status", "TEXT DEFAULT 'completed'"),
    ):
        try:
            cursor.execute(f"ALTER TABLE payments ADD COLUMN {col} {defn}")
        except sqlite3.OperationalError:
            pass

    if close_conn:
        conn.commit()
        conn.close()


def backfill_payments_from_appointments(cursor=None):
    """将已确认预约补录为支付记录，修复历史数据无法筛选查看的问题"""
    close_conn = False
    if cursor is None:
        conn = get_db()
        cursor = conn.cursor()
        close_conn = True

    cursor.execute("""
        SELECT a.id, a.order_no, a.patient_id, a.amount, a.created_at
        FROM appointments a
        WHERE a.status = 'confirmed'
          AND a.order_no IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM payments p WHERE p.order_no = a.order_no)
    """)
    rows = cursor.fetchall()
    for row in rows:
        amount = float(row["amount"] or 0)
        transaction_id = f"BF{row['id']}"
        cursor.execute("""
            INSERT INTO payments (
                order_no, appointment_id, patient_id, amount, total_amount,
                personal_amount, insurance_amount, pay_method, pay_type,
                transaction_id, status, pay_status
            ) VALUES (?, ?, ?, ?, ?, ?, 0, 'unknown', 'unknown', ?, 'completed', 'paid')
        """, (
            row["order_no"], row["id"], row["patient_id"],
            amount, amount, amount, transaction_id,
        ))

    if close_conn:
        conn.commit()
        conn.close()
