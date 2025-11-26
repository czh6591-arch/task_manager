import tkinter as tk
from tkinter import ttk, messagebox
import functions as func
from database import TaskDatabase
from datetime import datetime, timedelta

class TaskManagerApp:
    def __init__(self, root, db_file):
        self.root = root
        self.root.title("任务管理系统")
        self.root.geometry("1200x800")  # 增大窗口尺寸以适应多视图
        
        self.db = TaskDatabase(db_file)
        self.current_view = "列表视图"
        self.tasks_cache = {}  # 缓存任务数据以提高性能
        
        # 创建主框架
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建顶部工具栏
        self.create_toolbar()
        
        # 创建视图切换器
        self.create_view_switcher()
        
        # 创建内容区域
        self.create_content_area()
        
        # 创建底部状态栏
        self.create_status_bar()
        
        # 初始化数据
        self.refresh_all_data()
        
        # 启动过期任务检查定时器
        self.start_overdue_check_timer()
    
    def create_toolbar(self):
        """创建顶部工具栏"""
        self.toolbar = tk.Frame(self.main_frame, bg='#f0f0f0', relief=tk.RAISED, bd=2)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # 添加任务按钮
        self.add_task_btn = func.create_button(self.toolbar, "添加任务", self.add_task, 
                                             bg_color='#4CAF50', fg_color='white')
        
        # 刷新按钮
        self.refresh_btn = func.create_button(self.toolbar, "刷新", self.refresh_all_data, 
                                             bg_color='#2196F3', fg_color='white')
        
        # 搜索框
        self.search_label = tk.Label(self.toolbar, text="搜索:", bg='#f0f0f0')
        self.search_label.pack(side=tk.RIGHT, padx=5, pady=5)
        
        self.search_entry = tk.Entry(self.toolbar, width=30)
        self.search_entry.pack(side=tk.RIGHT, padx=5, pady=5)
        self.search_entry.bind('<KeyRelease>', self.on_search)
    
    def create_view_switcher(self):
        """创建视图切换器"""
        self.view_frame = tk.Frame(self.main_frame, bg='#e0e0e0')
        self.view_frame.pack(side=tk.TOP, fill=tk.X)
        
        # 视图选项
        views = ["列表视图", "看板视图", "日历视图", "已完成", "已归档"]
        
        self.view_var = tk.StringVar(value="列表视图")
        
        for view in views:
            rb = tk.Radiobutton(self.view_frame, text=view, variable=self.view_var, 
                               value=view, command=self.switch_view, bg='#e0e0e0')
            rb.pack(side=tk.LEFT, padx=10, pady=5)
    
    def create_content_area(self):
        """创建内容区域"""
        self.content_frame = tk.Frame(self.main_frame, bg='white')
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 列表视图
        self.create_list_view()
        
        # 看板视图
        self.create_kanban_view()
        
        # 日历视图
        self.create_calendar_view()
        
        # 已完成任务视图
        self.create_completed_view()
        
        # 已归档任务视图
        self.create_archived_view()
        
        # 默认显示列表视图
        self.show_view("列表视图")
    
    def create_list_view(self):
        """创建列表视图"""
        self.list_view_frame = tk.Frame(self.content_frame, bg='white')
        
        # 创建列表框
        self.task_listbox = tk.Listbox(self.list_view_frame, width=100, height=30, 
                                     selectmode=tk.SINGLE, activestyle='none')
        self.task_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 创建滚动条
        scrollbar = tk.Scrollbar(self.list_view_frame, orient=tk.VERTICAL, 
                               command=self.task_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.task_listbox.config(yscrollcommand=scrollbar.set)
        
        # 绑定双击事件
        self.task_listbox.bind('<Double-1>', self.edit_task)
        
        # 创建列表视图操作按钮
        self.list_buttons_frame = tk.Frame(self.list_view_frame, bg='white')
        self.list_buttons_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        
        func.create_button(self.list_buttons_frame, "编辑任务", self.edit_task, 
                         bg_color='#2196F3', fg_color='white')
        func.create_button(self.list_buttons_frame, "更改状态", self.change_task_status, 
                         bg_color='#FF9800', fg_color='white')
        func.create_button(self.list_buttons_frame, "删除任务", self.delete_task, 
                         bg_color='#f44336', fg_color='white')
    
    def create_kanban_view(self):
        """创建看板视图"""
        self.kanban_view_frame = tk.Frame(self.content_frame, bg='white')
        
        # 看板列
        columns = [
            ("待处理", "Pending"),
            ("进行中", "In Progress"),
            ("阻塞", "Blocked"),
            ("已完成", "Completed")
        ]
        
        self.kanban_columns = {}  # 存储看板列的引用
        
        for column_name, status in columns:
            column_frame = tk.Frame(self.kanban_view_frame, bg='#f5f5f5', 
                                  relief=tk.SUNKEN, bd=2)
            column_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # 列标题
            title_label = tk.Label(column_frame, text=column_name, bg='#e0e0e0', 
                                 font=('Arial', 12, 'bold'), pady=5)
            title_label.pack(fill=tk.X)
            
            # 任务列表框
            listbox = tk.Listbox(column_frame, height=25, selectmode=tk.SINGLE, 
                               activestyle='none', bg=func.STATUS_COLORS.get(status, 'white'))
            listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # 绑定拖拽事件
            listbox.bind('<Button-1>', self.start_drag)
            listbox.bind('<B1-Motion>', self.drag)
            listbox.bind('<ButtonRelease-1>', self.end_drag)
            
            self.kanban_columns[status] = listbox
    
    def create_calendar_view(self):
        """创建日历视图"""
        self.calendar_view_frame = tk.Frame(self.content_frame, bg='white')
        
        # 创建日历控件
        self.calendar = ttk.Treeview(self.calendar_view_frame, columns=('日', '一', '二', '三', '四', '五', '六'), 
                                    show='headings', height=8)
        
        # 设置列标题
        for col in ('日', '一', '二', '三', '四', '五', '六'):
            self.calendar.heading(col, text=col)
            self.calendar.column(col, width=150, anchor='center')
        
        self.calendar.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建月份导航按钮
        nav_frame = tk.Frame(self.calendar_view_frame, bg='white')
        nav_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.prev_month_btn = func.create_button(nav_frame, "上个月", self.show_prev_month, 
                                               bg_color='#2196F3', fg_color='white')
        self.current_month_label = tk.Label(nav_frame, text="", font=('Arial', 12, 'bold'))
        self.current_month_label.pack(side=tk.LEFT, expand=True)
        self.next_month_btn = func.create_button(nav_frame, "下个月", self.show_next_month, 
                                               bg_color='#2196F3', fg_color='white')
        
        # 初始化当前月份
        self.current_date = datetime.now()
        self.show_current_month()
    
    def create_completed_view(self):
        """创建已完成任务视图"""
        self.completed_view_frame = tk.Frame(self.content_frame, bg='white')
        
        self.completed_listbox = tk.Listbox(self.completed_view_frame, width=100, height=30, 
                                          selectmode=tk.SINGLE, activestyle='none')
        self.completed_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(self.completed_view_frame, orient=tk.VERTICAL, 
                               command=self.completed_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.completed_listbox.config(yscrollcommand=scrollbar.set)
        
        # 操作按钮
        self.completed_buttons_frame = tk.Frame(self.completed_view_frame, bg='white')
        self.completed_buttons_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        
        func.create_button(self.completed_buttons_frame, "恢复任务", self.restore_task, 
                         bg_color='#2196F3', fg_color='white')
        func.create_button(self.completed_buttons_frame, "归档任务", self.archive_task, 
                         bg_color='#FF9800', fg_color='white')
        func.create_button(self.completed_buttons_frame, "删除任务", self.delete_task, 
                         bg_color='#f44336', fg_color='white')
    
    def create_archived_view(self):
        """创建已归档任务视图"""
        self.archived_view_frame = tk.Frame(self.content_frame, bg='white')
        
        self.archived_listbox = tk.Listbox(self.archived_view_frame, width=100, height=30, 
                                          selectmode=tk.SINGLE, activestyle='none')
        self.archived_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(self.archived_view_frame, orient=tk.VERTICAL, 
                               command=self.archived_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.archived_listbox.config(yscrollcommand=scrollbar.set)
        
        # 操作按钮
        self.archived_buttons_frame = tk.Frame(self.archived_view_frame, bg='white')
        self.archived_buttons_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        
        func.create_button(self.archived_buttons_frame, "恢复任务", self.restore_task, 
                         bg_color='#2196F3', fg_color='white')
        func.create_button(self.archived_buttons_frame, "删除任务", self.delete_task, 
                         bg_color='#f44336', fg_color='white')
    
    def create_status_bar(self):
        """创建底部状态栏"""
        self.status_bar = tk.Label(self.main_frame, text="就绪", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def switch_view(self):
        """切换视图"""
        new_view = self.view_var.get()
        self.show_view(new_view)
        self.update_status_bar(f"已切换到{new_view}")
    
    def show_view(self, view_name):
        """显示指定视图"""
        # 隐藏所有视图
        for frame in [self.list_view_frame, self.kanban_view_frame, self.calendar_view_frame,
                     self.completed_view_frame, self.archived_view_frame]:
            frame.pack_forget()
        
        # 显示选中的视图
        if view_name == "列表视图":
            self.list_view_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_list_view()
        elif view_name == "看板视图":
            self.kanban_view_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_kanban_view()
        elif view_name == "日历视图":
            self.calendar_view_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_calendar_view()
        elif view_name == "已完成":
            self.completed_view_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_completed_view()
        elif view_name == "已归档":
            self.archived_view_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_archived_view()
        
        self.current_view = view_name
    
    def add_task(self):
        """添加新任务"""
        description, deadline = func.get_user_input_with_deadline(self.root)
        if description:
            # 对于新任务，默认状态是Pending
            task_id = self.db.insert_task(description, deadline)
            if task_id:
                self.refresh_all_data()
                self.update_status_bar(f"已添加任务: {description}")
    
    def edit_task(self, event=None):
        """编辑选中的任务"""
        if self.current_view == "列表视图":
            selected_task, index = func.get_selected_task(self.task_listbox)
        elif self.current_view == "已完成":
            selected_task, index = func.get_selected_task(self.completed_listbox)
        else:
            func.show_message("提示", "此视图不支持编辑任务", type='warning')
            return
        
        if selected_task:
            # 提取任务ID
            task_id = self.get_task_id_from_list(selected_task, index)
            if task_id:
                task = self.db.get_task_by_id(task_id)
                if task:
                    task_id, description, status, deadline, created_at, updated_at = task
                    
                    # 获取新的描述
                    new_description = func.get_user_input(self.root, "编辑任务", 
                                                         "输入新的任务描述:", initialvalue=description)
                    if new_description:
                        # 获取新的截止时间
                        new_deadline = func.get_user_input(self.root, "编辑任务", 
                                                         "输入新的截止时间 (YYYY-MM-DD HH:MM) 或留空:", 
                                                         initialvalue=deadline or "")
                        
                        if new_deadline:
                            try:
                                datetime.strptime(new_deadline, '%Y-%m-%d %H:%M')
                            except ValueError:
                                func.show_message("错误", "日期格式不正确", type='error')
                                return
                        
                        # 验证截止时间是否符合状态要求
                        if not func.validate_deadline_for_status(status, new_deadline):
                            return
                        
                        # 更新任务
                        self.db.update_task_description(task_id, new_description)
                        if new_deadline != deadline:
                            self.db.update_task_deadline(task_id, new_deadline)
                        
                        self.refresh_all_data()
                        self.update_status_bar(f"已更新任务: {new_description}")
    
    def change_task_status(self):
        """更改任务状态"""
        selected_task, index = func.get_selected_task(self.task_listbox)
        if selected_task:
            task_id = self.get_task_id_from_list(selected_task, index)
            if task_id:
                task = self.db.get_task_by_id(task_id)
                if task:
                    task_id, description, current_status, deadline, created_at, updated_at = task
                    
                    # 获取新状态
                    statuses = func.show_status_options(current_status)
                    if not statuses:
                        func.show_message("提示", "此任务状态无法更改", type='warning')
                        return
                    
                    new_status = func.get_user_input(self.root, "更改状态", 
                                                   f"选择新状态:\n{', '.join(statuses)}")
                    
                    if new_status and new_status in statuses:
                        # 验证截止时间是否符合新状态要求
                        if new_status == 'Blocked' and deadline:
                            # 如果切换到Blocked状态，需要清除截止时间
                            response = func.show_message("确认", 
                                                        "Blocked状态的任务不能有截止时间，是否清除当前截止时间?", 
                                                        type='question')
                            if response == 'yes':
                                self.db.update_task_deadline(task_id, None)
                            else:
                                return
                        
                        # 更新状态
                        self.db.update_task_status(task_id, new_status)
                        self.refresh_all_data()
                        self.update_status_bar(f"任务状态已更改为: {new_status}")
    
    def delete_task(self):
        """删除选中的任务"""
        if self.current_view == "列表视图":
            selected_task, index = func.get_selected_task(self.task_listbox)
            listbox = self.task_listbox
        elif self.current_view == "已完成":
            selected_task, index = func.get_selected_task(self.completed_listbox)
            listbox = self.completed_listbox
        elif self.current_view == "已归档":
            selected_task, index = func.get_selected_task(self.archived_listbox)
            listbox = self.archived_listbox
        else:
            func.show_message("提示", "此视图不支持删除任务", type='warning')
            return
        
        if selected_task:
            response = func.show_message("确认删除", f"确定要删除任务 '{selected_task}' 吗?", type='question')
            if response == 'yes':
                task_id = self.get_task_id_from_list(selected_task, index)
                if task_id:
                    self.db.delete_task(task_id)
                    self.refresh_all_data()
                    self.update_status_bar(f"已删除任务: {selected_task}")
    
    def restore_task(self):
        """恢复任务到进行中状态"""
        if self.current_view == "已完成":
            selected_task, index = func.get_selected_task(self.completed_listbox)
        elif self.current_view == "已归档":
            selected_task, index = func.get_selected_task(self.archived_listbox)
        else:
            func.show_message("提示", "此视图不支持恢复任务", type='warning')
            return
        
        if selected_task:
            task_id = self.get_task_id_from_list(selected_task, index)
            if task_id:
                self.db.update_task_status(task_id, "In Progress")
                self.refresh_all_data()
                self.update_status_bar(f"已恢复任务: {selected_task}")
    
    def archive_task(self):
        """归档任务"""
        if self.current_view == "已完成":
            selected_task, index = func.get_selected_task(self.completed_listbox)
        else:
            func.show_message("提示", "只有已完成的任务才能归档", type='warning')
            return
        
        if selected_task:
            task_id = self.get_task_id_from_list(selected_task, index)
            if task_id:
                self.db.update_task_status(task_id, "Archived")
                self.refresh_all_data()
                self.update_status_bar(f"已归档任务: {selected_task}")
    
    def start_drag(self, event):
        """开始拖拽任务"""
        listbox = event.widget
        index = listbox.nearest(event.y)
        if index != -1:
            self.dragged_task = listbox.get(index)
            self.drag_source = listbox
            listbox.selection_set(index)
    
    def drag(self, event):
        """拖拽任务"""
        # 简单的拖拽视觉反馈
        pass
    
    def end_drag(self, event):
        """结束拖拽任务"""
        if hasattr(self, 'dragged_task'):
            target_listbox = event.widget
            
            # 只有当拖拽到不同的列时才处理
            if target_listbox != self.drag_source:
                # 获取目标列的状态
                target_status = None
                for status, listbox in self.kanban_columns.items():
                    if listbox == target_listbox:
                        target_status = status
                        break
                
                if target_status:
                    # 获取任务ID
                    task_id = self.get_task_id_from_list(self.dragged_task, 
                                                       self.drag_source.curselection()[0])
                    if task_id:
                        task = self.db.get_task_by_id(task_id)
                        if task:
                            current_status = task[2]
                            
                            # 验证状态转换
                            if func.validate_status_transition(current_status, target_status):
                                # 处理截止时间要求
                                if target_status == 'Blocked':
                                    # 清除截止时间
                                    self.db.update_task_deadline(task_id, None)
                                
                                # 更新状态
                                self.db.update_task_status(task_id, target_status)
                                self.refresh_all_data()
                                self.update_status_bar(f"任务已移动到 {target_status} 状态")
                            else:
                                func.show_message("错误", "不允许的状态转换", type='error')
            
            # 清理拖拽状态
            delattr(self, 'dragged_task')
            delattr(self, 'drag_source')
    
    def show_current_month(self):
        """显示当前月份"""
        year = self.current_date.year
        month = self.current_date.month
        
        # 更新月份标签
        self.current_month_label.config(text=f"{year}年{month}月")
        
        # 刷新日历视图
        self.refresh_calendar_view()
    
    def show_prev_month(self):
        """显示上个月"""
        if self.current_date.month == 1:
            self.current_date = datetime(self.current_date.year - 1, 12, 1)
        else:
            self.current_date = datetime(self.current_date.year, self.current_date.month - 1, 1)
        self.show_current_month()
    
    def show_next_month(self):
        """显示下个月"""
        if self.current_date.month == 12:
            self.current_date = datetime(self.current_date.year + 1, 1, 1)
        else:
            self.current_date = datetime(self.current_date.year, self.current_date.month + 1, 1)
        self.show_current_month()
    
    def on_search(self, event):
        """搜索任务"""
        search_term = self.search_entry.get().lower()
        if not search_term:
            self.refresh_all_data()
            return
        
        # 根据当前视图进行搜索
        if self.current_view == "列表视图":
            tasks = self.db.get_all_tasks()
            filtered_tasks = [task for task in tasks if search_term in task[1].lower()]
            func.populate_listbox(self.task_listbox, filtered_tasks)
        elif self.current_view == "已完成":
            tasks = self.db.get_completed_tasks()
            filtered_tasks = [task for task in tasks if search_term in task[1].lower()]
            func.populate_listbox(self.completed_listbox, filtered_tasks)
        elif self.current_view == "已归档":
            tasks = self.db.get_archived_tasks()
            filtered_tasks = [task for task in tasks if search_term in task[1].lower()]
            func.populate_listbox(self.archived_listbox, filtered_tasks)
    
    def refresh_all_data(self):
        """刷新所有视图的数据"""
        self.refresh_list_view()
        self.refresh_kanban_view()
        self.refresh_completed_view()
        self.refresh_archived_view()
        self.refresh_calendar_view()
    
    def refresh_list_view(self):
        """刷新列表视图"""
        tasks = self.db.get_all_tasks()
        func.populate_listbox(self.task_listbox, tasks)
    
    def refresh_kanban_view(self):
        """刷新看板视图"""
        for status, listbox in self.kanban_columns.items():
            tasks = self.db.get_tasks_by_status(status)
            listbox.delete(0, tk.END)
            for task in tasks:
                display_text = func.format_task_for_display(task)
                listbox.insert(tk.END, display_text)
    
    def refresh_completed_view(self):
        """刷新已完成任务视图"""
        tasks = self.db.get_completed_tasks()
        func.populate_listbox(self.completed_listbox, tasks)
    
    def refresh_archived_view(self):
        """刷新已归档任务视图"""
        tasks = self.db.get_archived_tasks()
        func.populate_listbox(self.archived_listbox, tasks)
    
    def refresh_calendar_view(self):
        """刷新日历视图"""
        # 获取当前月份的所有任务
        year = self.current_date.year
        month = self.current_date.month
        tasks = self.db.get_tasks_by_month(year, month)
        
        # 清空日历
        for item in self.calendar.get_children():
            self.calendar.delete(item)
        
        # 获取月份第一天
        first_day = datetime(year, month, 1)
        
        # 计算月份的天数
        if month == 12:
            next_month = 1
            next_year = year + 1
        else:
            next_month = month + 1
            next_year = year
        
        # 获取下个月的第一天，然后减去一天得到当月的最后一天
        last_day = datetime(next_year, next_month, 1) - timedelta(days=1)
        num_days = last_day.day
        
        # 计算第一天是星期几 (0=周一, 6=周日)
        first_weekday = first_day.weekday()
        
        # 生成日期行
        week = []
        day = 1
        
        # 添加上个月的日期占位符
        for _ in range(first_weekday):
            week.append("")
        
        # 添加当月日期和任务
        while day <= num_days:
            if len(week) == 7:
                self.calendar.insert('', 'end', values=week)
                week = []
            
            # 获取当天的任务
            day_tasks = [task for task in tasks if datetime.strptime(task[3], '%Y-%m-%d %H:%M').day == day]
            
            # 格式化日期和任务
            day_text = f"{day}"
            if day_tasks:
                task_text = "\n".join([task[1] for task in day_tasks])
                day_text += f"\n{task_text}"
            
            week.append(day_text)
            day += 1
        
        # 添加下个月的日期占位符
        while len(week) < 7:
            week.append("")
        
        # 添加最后一周
        self.calendar.insert('', 'end', values=week)
    
    def start_overdue_check_timer(self):
        """启动过期任务检查定时器"""
        self.check_overdue_tasks()
        # 每5分钟检查一次
        self.root.after(300000, self.start_overdue_check_timer)
    
    def check_overdue_tasks(self):
        """检查过期任务"""
        overdue_tasks = self.db.get_overdue_tasks()
        if overdue_tasks:
            task_list = "\n".join([f"- {task[1]}" for task in overdue_tasks])
            func.show_message("过期任务提醒", f"以下任务已过期:\n{task_list}", type='warning')
            self.refresh_all_data()
    
    def get_task_id_from_list(self, display_text, index):
        """从列表中获取任务ID"""
        # 获取当前视图的所有任务数据
        if self.current_view == "列表视图":
            tasks = self.db.get_all_tasks()
        elif self.current_view == "已完成":
            tasks = self.db.get_completed_tasks()
        elif self.current_view == "已归档":
            tasks = self.db.get_archived_tasks()
        elif self.current_view == "看板视图":
            # 对于看板视图，需要根据拖拽源确定状态
            if hasattr(self, 'drag_source'):
                # 找到拖拽源对应的状态
                for status, listbox in self.kanban_columns.items():
                    if listbox == self.drag_source:
                        tasks = self.db.get_tasks_by_status(status)
                        break
                else:
                    return None
            else:
                return None
        else:
            return None
        
        # 根据索引获取任务ID
        if 0 <= index < len(tasks):
            return tasks[index][0]  # 任务ID是第一个元素
        return None
    
    def update_status_bar(self, message):
        """更新状态栏消息"""
        self.status_bar.config(text=message)
        # 3秒后恢复为就绪状态
        self.root.after(3000, lambda: self.status_bar.config(text="就绪"))
    
    def close(self):
        """关闭数据库连接"""
        self.db.close()
