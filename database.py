import sqlite3

class TaskDatabase:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file)
        self.create_tables()

    def create_tables(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                description TEXT NOT NULL,
                completed INTEGER DEFAULT 0,
                priority INTEGER DEFAULT 2,  -- 0: 非常紧急, 1: 较为紧急, 2: 不紧急
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.connection.commit()

    def insert_task(self, description, priority=2):
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO tasks (description, priority) VALUES (?, ?)
        ''', (description, priority))
        self.connection.commit()

    def get_all_tasks(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, priority, created_at FROM tasks WHERE completed = 0
            ORDER BY priority, created_at
        ''')
        return cursor.fetchall()

    def get_completed_tasks(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT id, description, priority, created_at FROM tasks WHERE completed = 1
            ORDER BY completed_at DESC
        ''')
        return cursor.fetchall()

    def update_task_priority(self, task_id, priority):
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE tasks SET priority = ? WHERE id = ?
        ''', (priority, task_id))
        self.connection.commit()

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

    def close(self):
        self.connection.close()
