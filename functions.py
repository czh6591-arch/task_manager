import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
from datetime import datetime

# 任务状态颜色映射
STATUS_COLORS = {
    'Pending': '#FFE4B5',      # 浅橙色
    'In Progress': '#98D8C8',  # 浅绿色
    'Blocked': '#F7DC6F',      # 黄色
    'Completed': '#AED6F1',    # 浅蓝色
    'Archived': '#D7BDE2',     # 淡紫色
    'Overdue': '#F1948A'       # 红色（过期）
}

# 任务状态流转规则
STATUS_TRANSITIONS = {
    'Pending': ['In Progress', 'Blocked', 'Archived'],
    'In Progress': ['Pending', 'Blocked', 'Completed', 'Archived'],
    'Blocked': ['Pending', 'In Progress', 'Archived'],
    'Completed': ['In Progress', 'Archived'],
    'Archived': ['In Progress']  # 只能恢复到进行中
}

def populate_listbox(listbox, data):
    """填充列表框"""
    listbox.delete(0, tk.END)
    for item in data:
        task_id, description, status, deadline, created_at, updated_at = item
        display_text = f"[{status}] {description}"
        if deadline:
            display_text += f" (截止: {deadline})"
        listbox.insert(tk.END, display_text)
        # 设置行颜色
        index = listbox.size() - 1
        listbox.itemconfig(index, bg=STATUS_COLORS.get(status, 'white'))

def create_button(parent, text, command, bg_color='#4CAF50', fg_color='white'):
    """创建按钮"""
    button = tk.Button(parent, text=text, command=command, 
                      bg=bg_color, fg=fg_color, padx=10, pady=5)
    button.pack(side=tk.LEFT, padx=5, pady=5)
    return button

def get_selected_tab(notebook):
    """获取当前选中的标签页"""
    return notebook.tab(notebook.select(), "text")

def handle_tab_change(selected_tab, buttons_frame):
    """处理标签页切换"""
    # 隐藏所有按钮
    for child in buttons_frame.winfo_children():
        child.pack_forget()
    
    # 根据不同标签页显示不同按钮
    if selected_tab == "列表视图":
        show_list_view_buttons(buttons_frame)
    elif selected_tab == "看板视图":
        show_kanban_view_buttons(buttons_frame)
    elif selected_tab == "日历视图":
        show_calendar_view_buttons(buttons_frame)
    elif selected_tab == "已完成":
        show_completed_view_buttons(buttons_frame)
    elif selected_tab == "已归档":
        show_archived_view_buttons(buttons_frame)

def show_list_view_buttons(parent):
    """显示列表视图按钮"""
    create_button(parent, "添加任务", None, bg_color='#4CAF50')
    create_button(parent, "编辑任务", None, bg_color='#2196F3')
    create_button(parent, "更改状态", None, bg_color='#FF9800')
    create_button(parent, "删除任务", None, bg_color='#f44336')
    create_button(parent, "标记过期", None, bg_color='#E91E63')

def show_kanban_view_buttons(parent):
    """显示看板视图按钮"""
    create_button(parent, "添加任务", None, bg_color='#4CAF50')
    create_button(parent, "刷新视图", None, bg_color='#2196F3')

def show_calendar_view_buttons(parent):
    """显示日历视图按钮"""
    create_button(parent, "添加任务", None, bg_color='#4CAF50')
    create_button(parent, "查看详情", None, bg_color='#2196F3')

def show_completed_view_buttons(parent):
    """显示已完成视图按钮"""
    create_button(parent, "恢复任务", None, bg_color='#2196F3')
    create_button(parent, "归档任务", None, bg_color='#FF9800')
    create_button(parent, "删除任务", None, bg_color='#f44336')

def show_archived_view_buttons(parent):
    """显示已归档视图按钮"""
    create_button(parent, "恢复任务", None, bg_color='#2196F3')
    create_button(parent, "删除任务", None, bg_color='#f44336')

def get_user_input(root, title, prompt, initialvalue=None):
    """获取用户输入"""
    return simpledialog.askstring(title, prompt, initialvalue=initialvalue)

def get_user_input_with_deadline(root):
    """获取用户输入的任务描述和截止时间"""
    description = simpledialog.askstring("添加任务", "输入任务描述:")
    if not description:
        return None, None
    
    deadline = simpledialog.askstring("添加任务", "输入截止时间 (YYYY-MM-DD HH:MM) 或留空:")
    if deadline:
        try:
            # 验证日期格式
            datetime.strptime(deadline, '%Y-%m-%d %H:%M')
        except ValueError:
            messagebox.showerror("错误", "日期格式不正确。请使用 YYYY-MM-DD HH:MM 格式")
            return None, None
    
    return description, deadline

def get_selected_task(listbox):
    """获取当前选中的任务"""
    selected_index = listbox.curselection()
    if selected_index:
        return listbox.get(selected_index), selected_index[0]
    return None, None

def get_task_id_from_display_text(display_text):
    """从显示文本中提取任务ID"""
    # 假设显示文本格式为: [状态] 描述 (截止: ...)
    # 这里需要根据实际情况调整
    return None

def validate_status_transition(current_status, new_status):
    """验证任务状态转换是否合法"""
    return new_status in STATUS_TRANSITIONS.get(current_status, [])

def validate_deadline_for_status(status, deadline):
    """验证截止时间是否符合状态要求"""
    if status == 'Blocked' and deadline:
        messagebox.showerror("错误", "Blocked状态的任务不能设置截止时间")
        return False
    return True

def show_status_options(current_status):
    """显示可用的状态选项"""
    return STATUS_TRANSITIONS.get(current_status, [])

def create_status_dropdown(parent, current_status, command):
    """创建状态下拉菜单"""
    statuses = show_status_options(current_status)
    if not statuses:
        return None
    
    status_var = tk.StringVar(parent)
    status_var.set(current_status)
    
    dropdown = ttk.Combobox(parent, textvariable=status_var, values=statuses, state="readonly")
    dropdown.pack(pady=5)
    dropdown.bind("<<ComboboxSelected>>", command)
    
    return status_var

def format_task_for_display(task):
    """格式化任务显示文本"""
    task_id, description, status, deadline, created_at, updated_at = task
    display_text = f"[{status}] {description}"
    if deadline:
        display_text += f" (截止: {deadline})"
    return display_text

def check_overdue_tasks(tasks):
    """检查是否有过期任务"""
    overdue_tasks = []
    now = datetime.now()
    
    for task in tasks:
        task_id, description, status, deadline, created_at, updated_at = task
        if status == 'In Progress' and deadline:
            try:
                deadline_date = datetime.strptime(deadline, '%Y-%m-%d %H:%M')
                if deadline_date < now:
                    overdue_tasks.append(task)
            except ValueError:
                pass  # 日期格式不正确，忽略
    
    return overdue_tasks

def show_message(title, message, type='info'):
    """显示消息框"""
    if type == 'info':
        messagebox.showinfo(title, message)
    elif type == 'warning':
        messagebox.showwarning(title, message)
    elif type == 'error':
        messagebox.showerror(title, message)
    elif type == 'question':
        return messagebox.askquestion(title, message)
    return None

def get_button_by_text(parent, button_text):
    """根据文本查找按钮"""
    for child in parent.winfo_children():
        if isinstance(child, tk.Button) and child.cget("text") == button_text:
            return child
    return None

def hide_button(parent, button_text):
    """隐藏按钮"""
    button = get_button_by_text(parent, button_text)
    if button:
        button.pack_forget()

def show_button(parent, button_text):
    """显示按钮"""
    button = get_button_by_text(parent, button_text)
    if button:
        button.pack()

