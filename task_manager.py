import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import functions as func
from database import TaskDatabase
from datetime import datetime

class TaskManagerApp:
    def __init__(self, root, db_file):
        self.root = root
        self.root.title("Task Manager")
        self.db = TaskDatabase(db_file)
        
        # Task status color mapping
        self.status_colors = {
            'Pending': '#FFFFFF',
            'In Progress': '#FFFFCC',
            'Blocked': '#FFCCCC',
            'Completed': '#CCFFCC',
            'Archived': '#CCCCCC',
            'Overdue': '#FF6666'
        }
        
        # Create view switcher
        self.view_frame = tk.Frame(self.root)
        self.view_frame.pack(pady=10)
        
        self.view_var = tk.StringVar(value='List')
        self.views = ['List', 'Kanban', 'Calendar']
        for view in self.views:
            rb = ttk.Radiobutton(self.view_frame, text=view, variable=self.view_var, value=view, command=self.switch_view)
            rb.pack(side=tk.LEFT, padx=10)
        
        # Create main content area
        self.content_frame = tk.Frame(self.root)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Initialize views
        self.init_list_view()
        self.init_kanban_view()
        self.init_calendar_view()
        
        # Create buttons for task operations
        self.buttons_frame = tk.Frame(self.root)
        self.buttons_frame.pack(pady=20)
        
        func.create_button(self.buttons_frame, "Add Task", self.add_task)
        func.create_button(self.buttons_frame, "Edit Task", self.edit_task)
        func.create_button(self.buttons_frame, "Change Status", self.change_status)
        func.create_button(self.buttons_frame, "Delete Task", self.delete_task)

        # Show initial view
        self.switch_view()
        
        # Drag and drop state
        self.drag_data = {'task_id': None, 'initial_x': 0, 'initial_y': 0, 'target_col': None}

    def switch_view(self):
        # Hide all views
        for view in [self.list_view, self.kanban_view, self.calendar_view]:
            view.pack_forget()
        
        # Show selected view
        selected_view = self.view_var.get()
        if selected_view == 'List':
            self.list_view.pack(fill=tk.BOTH, expand=True)
            self.refresh_list_view()
        elif selected_view == 'Kanban':
            self.kanban_view.pack(fill=tk.BOTH, expand=True)
            self.refresh_kanban_view()
        elif selected_view == 'Calendar':
            self.calendar_view.pack(fill=tk.BOTH, expand=True)
            self.refresh_calendar_view()

    def init_list_view(self):
        self.list_view = tk.Frame(self.content_frame)
        
        # Create treeview for list view
        columns = ('ID', 'Description', 'Status', 'Due Date', 'Created At', 'Updated At')
        self.list_tree = ttk.Treeview(self.list_view, columns=columns, show='headings')
        
        # Define column headings
        for col in columns:
            self.list_tree.heading(col, text=col)
            self.list_tree.column(col, width=100)
        
        self.list_tree.pack(fill=tk.BOTH, expand=True)

    def init_kanban_view(self):
        self.kanban_view = tk.Frame(self.content_frame)
        
        # Create kanban columns
        self.kanban_columns = {}
        statuses = ['Pending', 'In Progress', 'Blocked', 'Completed', 'Archived']
        
        for status in statuses:
            col_frame = tk.Frame(self.kanban_view, bd=1, relief=tk.SUNKEN)
            col_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            label = tk.Label(col_frame, text=status, font=('Arial', 12, 'bold'))
            label.pack(pady=5)
            
            task_frame = tk.Frame(col_frame)
            task_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            self.kanban_columns[status] = task_frame

    def init_calendar_view(self):
        self.calendar_view = tk.Frame(self.content_frame)
        
        # Create calendar widget (simplified version)
        self.calendar_label = tk.Label(self.calendar_view, text="Calendar View (Simplified)", font=('Arial', 12, 'bold'))
        self.calendar_label.pack(pady=20)
        
        # This is a placeholder for a full calendar implementation
        # In a real application, you would use a library like tkcalendar
        self.calendar_text = tk.Text(self.calendar_view, width=80, height=20)
        self.calendar_text.pack(fill=tk.BOTH, expand=True)

    def check_overdue_tasks(self):
        # Check all In Progress tasks for overdue
        cursor = self.db.connection.cursor()
        cursor.execute('''
            SELECT id, due_date FROM tasks WHERE status = 'In Progress' AND due_date IS NOT NULL
        ''')
        tasks = cursor.fetchall()
        
        for task in tasks:
            task_id, due_date = task
            try:
                due_date_obj = datetime.strptime(due_date, '%Y-%m-%d %H:%M:%S')
                if datetime.now() > due_date_obj:
                    # Update task status to Overdue
                    self.db.update_task_status(task_id, 'Overdue')
            except ValueError:
                pass
    
    def refresh_list_view(self):
        # Check for overdue tasks first
        self.check_overdue_tasks()
        
        # Clear existing items
        for item in self.list_tree.get_children():
            self.list_tree.delete(item)
        
        # Get all tasks from database
        tasks = self.db.get_all_tasks()
        
        # Add tasks to treeview
        for task in tasks:
            task_id, description, status, due_date, created_at, updated_at = task
            
            # Insert task into treeview
            self.list_tree.insert('', tk.END, values=(task_id, description, status, due_date, created_at, updated_at))
            
            # Set row color based on status
            item_id = self.list_tree.get_children()[-1]
            self.list_tree.item(item_id, tags=(status,))
            self.list_tree.tag_configure(status, background=self.status_colors.get(status, '#FFFFFF'))

    def refresh_kanban_view(self):
        # Check for overdue tasks first
        self.check_overdue_tasks()
        
        # Clear existing tasks from kanban columns
        for status, frame in self.kanban_columns.items():
            for widget in frame.winfo_children():
                widget.destroy()
        
        # Get all tasks from database
        tasks = self.db.get_all_tasks()
        
        # Add tasks to kanban columns
        for task in tasks:
            task_id, description, status, due_date, created_at, updated_at = task
            
            # Check if task is overdue (for display purposes)
            if status == 'In Progress' and due_date:
                try:
                    due_date_obj = datetime.strptime(due_date, '%Y-%m-%d %H:%M:%S')
                    if datetime.now() > due_date_obj:
                        status = 'Overdue'
                except ValueError:
                    pass
            
            # Create task card
            task_card = tk.Frame(self.kanban_columns[status], bd=1, relief=tk.RAISED, bg=self.status_colors.get(status, '#FFFFFF'))
            task_card.pack(fill=tk.X, padx=5, pady=5)
            
            # Add task information to card
            desc_label = tk.Label(task_card, text=description, font=('Arial', 10, 'bold'), bg=self.status_colors.get(status, '#FFFFFF'))
            desc_label.pack(padx=5, pady=2)
            
            status_label = tk.Label(task_card, text=status, font=('Arial', 8), bg=self.status_colors.get(status, '#FFFFFF'))
            status_label.pack(padx=5, pady=2)
            
            if due_date:
                due_date_label = tk.Label(task_card, text=f"Due: {due_date}", font=('Arial', 8), bg=self.status_colors.get(status, '#FFFFFF'))
                due_date_label.pack(padx=5, pady=2)
            
            # Add drag and drop functionality
            task_card.bind('<ButtonPress-1>', lambda e, t=task: self.on_drag_start(e, t))
            task_card.bind('<B1-Motion>', self.on_drag_motion)
            task_card.bind('<ButtonRelease-1>', self.on_drag_release)

    def refresh_calendar_view(self):
        # Check for overdue tasks first
        self.check_overdue_tasks()
        
        # Clear existing content
        self.calendar_text.delete(1.0, tk.END)
        
        # Get all tasks from database
        tasks = self.db.get_all_tasks()
        
        # Group tasks by due date
        tasks_by_date = {}
        for task in tasks:
            task_id, description, status, due_date, created_at, updated_at = task
            if due_date:
                if due_date not in tasks_by_date:
                    tasks_by_date[due_date] = []
                tasks_by_date[due_date].append(task)
        
        # Sort dates
        sorted_dates = sorted(tasks_by_date.keys())
        
        # Add tasks to calendar text
        for date in sorted_dates:
            self.calendar_text.insert(tk.END, f"{date}:\n")
            for task in tasks_by_date[date]:
                task_id, description, status, due_date, created_at, updated_at = task
                self.calendar_text.insert(tk.END, f"  - {description} ({status})\n")
            self.calendar_text.insert(tk.END, "\n")

    def on_drag_start(self, event, task):
        # Get the task card widget
        task_card = event.widget
        
        # Record the task being dragged and its initial position
        self.drag_data = {
            'task': task,
            'widget': task_card,
            'x': event.x,
            'y': event.y
        }
        
        # Create a temporary window for dragging
        self.drag_window = tk.Toplevel(self.root)
        self.drag_window.overrideredirect(True)
        
        # Make the temporary window transparent
        self.drag_window.attributes('-alpha', 0.8)
        
        # Copy the task card to the temporary window
        task_card.update_idletasks()
        x = event.x_root - self.drag_data['x']
        y = event.y_root - self.drag_data['y']
        self.drag_window.geometry(f"+{x}+{y}")
        
        # Create a label in the temporary window with the task description
        task_label = tk.Label(self.drag_window, text=task[1], 
                            bg=self.status_colors.get(task[2], '#FFFFFF'),
                            relief=tk.RAISED, bd=1)
        task_label.pack(padx=5, pady=5)

    def on_drag_motion(self, event):
        # Move the temporary window during drag
        if hasattr(self, 'drag_window'):
            x = event.x_root - self.drag_data['x']
            y = event.y_root - self.drag_data['y']
            self.drag_window.geometry(f"+{x}+{y}")

    def on_drag_release(self, event):
        # Destroy the temporary window
        if hasattr(self, 'drag_window'):
            self.drag_window.destroy()
            del self.drag_window
        
        # Determine which column the task was dropped into
        x, y = event.x_root, event.y_root
        new_status = None
        
        for status, frame in self.kanban_columns.items():
            frame_x = frame.winfo_rootx()
            frame_y = frame.winfo_rooty()
            frame_width = frame.winfo_width()
            frame_height = frame.winfo_height()
            
            if frame_x <= x <= frame_x + frame_width and frame_y <= y <= frame_y + frame_height:
                new_status = status
                break
        
        # Update task status if dropped into a different column
        if new_status and new_status != self.drag_data['task'][2]:
            task_id = self.drag_data['task'][0]
            self.db.update_task_status(task_id, new_status)
            self.refresh_kanban_view()
            self.refresh_list_view()
            self.refresh_calendar_view()

    def add_task(self):
        description = simpledialog.askstring("Add Task", "Enter task description:")
        if description:
            due_date = simpledialog.askstring("Add Task", "Enter due date (YYYY-MM-DD HH:MM:SS) or leave blank:")
            # Insert task into database
            cursor = self.db.connection.cursor()
            cursor.execute('''
                INSERT INTO tasks (description, due_date) VALUES (?, ?)
            ''', (description, due_date))
            self.db.connection.commit()
            # Refresh views
            self.refresh_list_view()
            self.refresh_kanban_view()
            self.refresh_calendar_view()

    def edit_task(self):
        # Get selected task ID
        selected_items = self.list_tree.selection()
        if not selected_items:
            messagebox.showwarning("Edit Task", "Please select a task to edit.")
            return
        
        item = selected_items[0]
        task_id = self.list_tree.item(item, 'values')[0]
        
        # Get current task details
        cursor = self.db.connection.cursor()
        cursor.execute('''
            SELECT description, status, due_date FROM tasks WHERE id = ?
        ''', (task_id,))
        task = cursor.fetchone()
        if not task:
            messagebox.showerror("Edit Task", "Task not found.")
            return
        
        description, status, due_date = task
        
        # Check if task is archived
        if status == 'Archived':
            messagebox.showwarning("Edit Task", "Archived tasks cannot be edited.")
            return
        
        # Ask user for new details
        new_description = simpledialog.askstring("Edit Task", "Enter new description:", initialvalue=description)
        if not new_description:
            return
        
        # Only allow editing due date if status is not Blocked
        new_due_date = due_date
        if status != 'Blocked':
            new_due_date = simpledialog.askstring("Edit Task", "Enter new due date (YYYY-MM-DD HH:MM:SS) or leave blank:", initialvalue=due_date)
        
        # Update task in database
        cursor.execute('''
            UPDATE tasks SET description = ?, due_date = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (new_description, new_due_date, task_id))
        self.db.connection.commit()
        
        # Refresh views
        self.refresh_list_view()
        self.refresh_kanban_view()
        self.refresh_calendar_view()

    def change_status(self):
        # Get selected task ID
        selected_items = self.list_tree.selection()
        if not selected_items:
            messagebox.showwarning("Change Status", "Please select a task to change status.")
            return
        
        item = selected_items[0]
        task_id = self.list_tree.item(item, 'values')[0]
        current_status = self.list_tree.item(item, 'values')[2]
        
        # Get current task details
        cursor = self.db.connection.cursor()
        cursor.execute('''
            SELECT due_date FROM tasks WHERE id = ?
        ''', (task_id,))
        task = cursor.fetchone()
        if not task:
            messagebox.showerror("Change Status", "Task not found.")
            return
        
        due_date = task[0]
        
        # Ask user for new status
        new_status = simpledialog.askstring("Change Status", "Enter new status (Pending, In Progress, Blocked, Completed, Archived):")
        if not new_status:
            return
        
        # Validate status change
        if new_status not in ['Pending', 'In Progress', 'Blocked', 'Completed', 'Archived']:
            messagebox.showerror("Change Status", "Invalid status. Please enter one of: Pending, In Progress, Blocked, Completed, Archived.")
            return
        
        # Check if Blocked status and due date exists
        if new_status == 'Blocked' and due_date:
            confirm = messagebox.askyesno("Change Status", "Blocked tasks cannot have due dates. Do you want to remove the due date?")
            if confirm:
                # Remove due date
                cursor.execute('''
                    UPDATE tasks SET due_date = NULL, updated_at = CURRENT_TIMESTAMP WHERE id = ?
                ''', (task_id,))
                self.db.connection.commit()
            else:
                return
        
        # Update task status in database
        self.db.update_task_status(task_id, new_status)
        
        # Refresh views
        self.refresh_list_view()
        self.refresh_kanban_view()
        self.refresh_calendar_view()

    def delete_task(self):
        # Get selected task ID
        selected_items = self.list_tree.selection()
        if not selected_items:
            messagebox.showwarning("Delete Task", "Please select a task to delete.")
            return
        
        item = selected_items[0]
        task_id = self.list_tree.item(item, 'values')[0]
        status = self.list_tree.item(item, 'values')[2]
        
        # Confirm deletion
        confirm = messagebox.askyesno("Delete Task", f"Are you sure you want to delete this {status} task?")
        if not confirm:
            return
        
        # Delete task from database
        self.db.delete_task(task_id)
        
        # Refresh views
        self.refresh_list_view()
        self.refresh_kanban_view()
        self.refresh_calendar_view()



    def on_drag_start(self, event, task):
        # Record the task being dragged and its initial position
        self.drag_data['task_id'] = task[0]
        self.drag_data['initial_x'] = event.x_root
        self.drag_data['initial_y'] = event.y_root
    
    def on_drag_motion(self, event):
        # Simple drag motion handling - update the target column based on mouse position
        if self.drag_data['task_id']:
            # Calculate the kanban column width
            kanban_width = self.kanban_view.winfo_width()
            col_width = kanban_width // 5
            # Determine which column the mouse is over
            mouse_x = event.x_root - self.kanban_view.winfo_rootx()
            col_index = min(4, max(0, mouse_x // col_width))
            # Update target column
            statuses = ['Pending', 'In Progress', 'Blocked', 'Completed', 'Archived']
            self.drag_data['target_col'] = statuses[col_index]
    
    def on_drag_release(self, event):
        # Handle the drag release - update task status if dropped on a different column
        if self.drag_data['task_id'] and self.drag_data['target_col']:
            task_id = self.drag_data['task_id']
            new_status = self.drag_data['target_col']
            
            # Get current task details to check status and due date
            cursor = self.db.connection.cursor()
            cursor.execute('''
                SELECT status, due_date FROM tasks WHERE id = ?
            ''', (task_id,))
            task = cursor.fetchone()
            if not task:
                return
            
            current_status, due_date = task
            
            # Check if status is changing
            if current_status != new_status:
                # Validate status change
                if new_status not in ['Pending', 'In Progress', 'Blocked', 'Completed', 'Archived']:
                    return
                
                # Check if Blocked status and due date exists
                if new_status == 'Blocked' and due_date:
                    confirm = messagebox.askyesno("Change Status", "Blocked tasks cannot have due dates. Do you want to remove the due date?")
                    if confirm:
                        # Remove due date
                        cursor.execute('''
                            UPDATE tasks SET due_date = NULL, updated_at = CURRENT_TIMESTAMP WHERE id = ?
                        ''', (task_id,))
                        self.db.connection.commit()
                    else:
                        return
                
                # Update task status in database
                self.db.update_task_status(task_id, new_status)
                
                # Refresh views
                self.refresh_list_view()
                self.refresh_kanban_view()
                self.refresh_calendar_view()
        
        # Reset drag data
        self.drag_data = {'task_id': None, 'initial_x': 0, 'initial_y': 0, 'target_col': None}
    
    def close(self):
        self.db.close()
