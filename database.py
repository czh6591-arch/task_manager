import sqlite3
from datetime import datetime

class TaskDatabase:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file)
        self.create_tables()
        self.migrate_database()

    def create_tables(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                description TEXT NOT NULL,
                completed INTEGER DEFAULT 0,
                priority INTEGER DEFAULT 1,
                created_at TEXT
            )
        ''')
        self.connection.commit()

    def migrate_database(self):
        cursor = self.connection.cursor()
        try:
            cursor.execute('ALTER TABLE tasks ADD COLUMN priority INTEGER DEFAULT 1')
            self.connection.commit()
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute('ALTER TABLE tasks ADD COLUMN created_at TEXT')
            self.connection.commit()
            # 为已有任务设置默认时间
            cursor.execute('UPDATE tasks SET created_at = ? WHERE created_at IS NULL', (datetime.now().isoformat(),))
            self.connection.commit()
        except sqlite3.OperationalError:
            pass

    def insert_task(self, description, priority=1):
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO tasks (description, priority, created_at) VALUES (?, ?, ?)
        ''', (description, priority, datetime.now().isoformat()))
        self.connection.commit()

    def get_all_tasks(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, priority, created_at FROM tasks WHERE completed = 0 ORDER BY priority DESC, created_at ASC
        ''')
        return cursor.fetchall()

    def get_completed_tasks(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, priority, created_at FROM tasks WHERE completed = 1 ORDER BY priority DESC, created_at ASC
        ''')
        return cursor.fetchall()

    def mark_task_complete(self, task_id):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET completed = 1 WHERE id = ?
        ''', (task_id,))
        self.connection.commit()

    def delete_task(self, task_id):
        cursor = self.connection.cursor()
        cursor.execute('''
            DELETE FROM tasks WHERE id = ?
        ''', (task_id,))
        self.connection.commit()

    def update_task_priority(self, task_id, priority):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET priority = ? WHERE id = ?
        ''', (priority, task_id))
        self.connection.commit()

    def close(self):
        self.connection.close()
