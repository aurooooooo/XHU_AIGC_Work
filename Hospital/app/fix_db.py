import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "hospital.db")

def fix_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 检查并添加缺失的列
    try:
        cursor.execute("ALTER TABLE doctors ADD COLUMN fee REAL DEFAULT 50")
        print("Added doctors.fee")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN session_type TEXT NOT NULL DEFAULT 'morning'")
        print("Added schedules.session_type")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN start_time TEXT NOT NULL DEFAULT '08:00'")
        print("Added schedules.start_time")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN end_time TEXT NOT NULL DEFAULT '12:00'")
        print("Added schedules.end_time")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN max_num INTEGER DEFAULT 20")
        print("Added schedules.max_num")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN current_num INTEGER DEFAULT 0")
        print("Added schedules.current_num")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN pre_hold_num INTEGER DEFAULT 0")
        print("Added schedules.pre_hold_num")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN room_number TEXT")
        print("Added schedules.room_number")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE schedules ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        print("Added schedules.updated_at")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()
    print("Database fix done.")

if __name__ == "__main__":
    fix_db()
