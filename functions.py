import tkinter as tk
from tkinter import simpledialog

def populate_listbox(listbox, data):
    for item in data:
        listbox.insert(tk.END, item)

def create_button(parent, text, command):
    button = tk.Button(parent, text=text, command=command)
    button.pack(side=tk.LEFT, padx=20)

def get_selected_tab(notebook):
    return notebook.tab(notebook.select(), "text")

def handle_tab_change(selected_tab, buttons_frame):
    if selected_tab == "Completed Tasks":
        hide_buttons(buttons_frame, ["Add Task", "Mark Complete", "Set Priority", "Delete Task"])
        show_button(buttons_frame, "Delete Completed Task")
    else:
        show_buttons(buttons_frame, ["Add Task", "Mark Complete", "Set Priority", "Delete Task"])
        hide_button(buttons_frame, "Delete Completed Task")

def get_user_input(root, title, prompt):
    return simpledialog.askstring(title, prompt)

def get_priority_from_user(root):
    priority_window = tk.Toplevel(root)
    priority_window.title("选择优先级")
    priority_window.geometry("300x150")
    priority_window.transient(root)
    priority_window.grab_set()
    
    result = [None]
    
    def set_priority(p):
        result[0] = p
        priority_window.destroy()
    
    tk.Label(priority_window, text="请选择任务优先级:", font=("Arial", 12)).pack(pady=10)
    
    button_frame = tk.Frame(priority_window)
    button_frame.pack(pady=10)
    
    tk.Button(button_frame, text="非常紧急", command=lambda: set_priority(3), bg="red", fg="white", width=12).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="较为紧急", command=lambda: set_priority(2), bg="orange", fg="white", width=12).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="不紧急", command=lambda: set_priority(1), bg="green", fg="white", width=12).pack(side=tk.LEFT, padx=5)
    
    root.wait_window(priority_window)
    return result[0]

def add_task_to_listbox(listbox, data_list, new_task):
    data_list.append(new_task)
    listbox.insert(tk.END, new_task)

def get_selected_task(listbox):
    selected_index = listbox.curselection()
    if selected_index:
        return listbox.get(selected_index)

def move_task(source_listbox, source_data, task, dest_listbox, dest_data):
    source_index = source_listbox.curselection()
    if source_index:
        source_listbox.delete(source_index)
        source_data.remove(task)
        dest_data.append(task)
        dest_listbox.insert(tk.END, task)

def delete_task_from_listbox(listbox, data_list, task):
    selected_index = listbox.curselection()
    if selected_index:
        listbox.delete(selected_index)
        del data_list[selected_index[0]]

def hide_button(parent, button_text):
    button = get_button_by_text(parent, button_text)
    if button:
        button.pack_forget()

def show_button(parent, button_text):
    button = get_button_by_text(parent, button_text)
    if button:
        button.pack()

def hide_buttons(parent, button_texts):
    for button_text in button_texts:
        hide_button(parent, button_text)

def show_buttons(parent, button_texts):
    for button_text in button_texts:
        show_button(parent, button_text)

def get_button_by_text(parent, button_text):
    for child in parent.winfo_children():
        if isinstance(child, tk.Button) and child.cget("text") == button_text:
            return child
