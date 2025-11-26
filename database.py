import sqlite3
from datetime import datetime

class TaskDatabase:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file)
        self.create_tables()

    def create_tasks_table(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                deadline TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.connection.commit()

    def create_tables(self):
        self.create_tasks_table()

    def insert_task(self, description, deadline=None):
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO tasks (description, deadline)
            VALUES (?, ?)
        ''', (description, deadline))
        self.connection.commit()
        return cursor.lastrowid

    def get_all_tasks(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, status, deadline, created_at, updated_at
            FROM tasks
            WHERE status NOT IN ('Completed', 'Archived')
            ORDER BY created_at DESC
        ''')
        return cursor.fetchall()

    def get_tasks_by_status(self, status):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, status, deadline, created_at, updated_at
            FROM tasks
            WHERE status = ?
            ORDER BY created_at DESC
        ''', (status,))
        return cursor.fetchall()

    def get_completed_tasks(self):
        return self.get_tasks_by_status('Completed')

    def get_archived_tasks(self):
        return self.get_tasks_by_status('Archived')

    def update_task_status(self, task_id, status):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (status, task_id))
        self.connection.commit()

    def update_task_deadline(self, task_id, deadline):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET deadline = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (deadline, task_id))
        self.connection.commit()

    def update_task_description(self, task_id, description):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET description = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (description, task_id))
        self.connection.commit()

    def delete_task(self, task_id):
        cursor = self.connection.cursor()
        cursor.execute('''
            DELETE FROM tasks WHERE id = ?
        ''', (task_id,))
        self.connection.commit()

    def get_task_by_id(self, task_id):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, status, deadline, created_at, updated_at
            FROM tasks WHERE id = ?
        ''', (task_id,))
        return cursor.fetchone()

    def get_overdue_tasks(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, status, deadline, created_at, updated_at
            FROM tasks
            WHERE status = 'In Progress' AND deadline < CURRENT_TIMESTAMP
            ORDER BY deadline ASC
        ''')
        return cursor.fetchall()

    def get_tasks_by_month(self, year, month):
        cursor = self.connection.cursor()
        # 格式化月份，确保两位数
        month_str = f"{month:02d}"
        cursor.execute('''
            SELECT id, description, status, deadline, created_at, updated_at
            FROM tasks
            WHERE status NOT IN ('Completed', 'Archived') AND deadline LIKE ?
            ORDER BY deadline ASC
        ''', (f"{year}-{month_str}%",))
        return cursor.fetchall()

    def close(self):
        self.connection.close()
