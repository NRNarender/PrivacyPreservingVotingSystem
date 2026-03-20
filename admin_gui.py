import tkinter as tk
from tkinter import messagebox, ttk, scrolledtext
from database import VotingDatabase
class AdminGUI:
    COLORS = {
        'primary': '#023E8A',
        'header': '#011F4B',
        'accent': '#0353A4',
        'light': '#E8F1FF',
        'white': '#FFFFFF',
        'text': '#1A1A1A',
        'border': '#B0C4DE',
        'success': '#4CAF50',
        'danger': '#E57373',
        'dark': '#011526',
        'secondary': '#0353A4',
    }
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Console - Voting System")
        self.root.geometry("1280x720")
        self.root.configure(bg=self.COLORS['light'])
        self.center_window()
        self.db = VotingDatabase()
        self.is_authenticated = False
        self.current_user = None
        self.show_login_screen()
    def center_window(self, window=None):
        win = window or self.root
        win.update_idletasks()
        width = win.winfo_width()
        height = win.winfo_height()
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
    def create_button(self, parent, text, command, bg_color=None, width=30, height=2):
        bg_color = bg_color or self.COLORS['primary']
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg=self.COLORS['white'],
            font=("Segoe UI", 11, "bold"),
            width=width,
            height=height,
            relief="flat",
            cursor="hand2",
            activebackground=self.COLORS['accent'],
            activeforeground=self.COLORS['white']
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=self.COLORS['accent']))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
        return btn
    def show_login_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        header = tk.Frame(self.root, bg=self.COLORS['header'], height=80)
        header.pack(fill=tk.X)
        tk.Label(header, text="Admin Console", font=("Segoe UI", 24, "bold"), fg="white", bg=self.COLORS['header']).pack(pady=20)
        tk.Label(header, text="Voting System Administration", font=("Segoe UI", 10), fg="#A0C4FF", bg=self.COLORS['header']).pack()
        content = tk.Frame(self.root, bg=self.COLORS['light'])
        content.pack(fill=tk.BOTH, expand=True, padx=50, pady=50)
        login_frame = tk.Frame(content, bg=self.COLORS['white'], relief="flat", borderwidth=2, highlightbackground=self.COLORS['border'], highlightthickness=2)
        login_frame.pack(fill=tk.X, pady=20)
        form = tk.Frame(login_frame, bg=self.COLORS['white'])
        form.pack(fill=tk.X, padx=40, pady=40)
        tk.Label(form, text="Admin Login", font=("Segoe UI", 14, "bold"), bg=self.COLORS['white'], fg=self.COLORS['text']).pack(pady=(0, 20))
        tk.Label(form, text="Username:", font=("Segoe UI", 10), bg=self.COLORS['white'], fg=self.COLORS['text']).pack(anchor='w', pady=(0, 5))
        username_entry = tk.Entry(form, font=("Segoe UI", 11), width=30)
        username_entry.pack(fill=tk.X, pady=(0, 15))
        username_entry.focus()
        tk.Label(form, text="Password:", font=("Segoe UI", 10), bg=self.COLORS['white'], fg=self.COLORS['text']).pack(anchor='w', pady=(0, 5))
        pass_frame = tk.Frame(form, bg=self.COLORS['white'])
        pass_frame.pack(fill=tk.X, pady=(0, 20))
        password_entry = tk.Entry(pass_frame, font=("Segoe UI", 11), show="*", width=27)
        password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        show_password = tk.BooleanVar(value=False)
        def toggle_password():
            show_password.set(not show_password.get())
            if show_password.get():
                password_entry.config(show="")
                eye_btn.config(text="Hide")
            else:
                password_entry.config(show="*")
                eye_btn.config(text="Show")
        eye_btn = tk.Button(pass_frame, text="Show", command=toggle_password, bg=self.COLORS['white'], fg="#5D6D7E", relief="flat", width=6, font=("Segoe UI", 9))
        eye_btn.pack(side=tk.LEFT, padx=5)
        def login():
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            if not username or not password:
                messagebox.showerror("Error", "Please enter both username and password")
                return
            try:
                print(f"[admin_login] attempting login for username={username!r}")
            except Exception:
                pass
            result = self.db.authenticate_admin(username, password)
            try:
                print(f"[admin_login] auth result for {username!r}: {result}")
            except Exception:
                pass
            if result.get('status') == 'ok':
                self.is_authenticated = True
                self.current_user = username
                self.show_admin_dashboard()
            else:
                message = result.get('message', 'Invalid credentials')
                messagebox.showerror("Error", message)
        self.create_button(form, "Login", login, width=30).pack(pady=10)
        password_entry.bind('<Return>', lambda e: login())
        username_entry.bind('<Return>', lambda e: password_entry.focus())
    def show_admin_dashboard(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        header = tk.Frame(self.root, bg=self.COLORS['header'], height=80)
        header.pack(fill=tk.X)
        tk.Label(header, text="Admin Dashboard", font=("Segoe UI", 20, "bold"), fg="white", bg=self.COLORS['header']).pack(pady=15)
        tk.Label(header, text=f"Logged in as: {self.current_user}", font=("Segoe UI", 10), fg="#A0C4FF", bg=self.COLORS['header']).pack()
        content = tk.Frame(self.root, bg=self.COLORS['light'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        tk.Label(content, text="Administrative Actions", font=("Segoe UI", 14, "bold"), bg=self.COLORS['light'], fg=self.COLORS['text']).pack(pady=(0, 20))
        buttons = [
            ("Manage Tokens", self.manage_tokens),
            ("Manage Candidates", self.manage_candidates),
            ("Reset Votes", self.reset_votes),
            ("Clear All Data", self.clear_all_data),
            ("Manage Admins", self.manage_admins),
            ("Logout", self.logout),
        ]
        for text, command in buttons:
            bg_color = self.COLORS['primary']
            if "Clear All Data" in text:
                bg_color = self.COLORS['danger']
            elif "Reset Votes" in text:
                bg_color = self.COLORS['accent']
            elif "Logout" in text:
                bg_color = "#6C757D"
            btn = self.create_button(content, text, command, bg_color=bg_color, width=40)
            btn.pack(pady=8)
    def manage_tokens(self):
        window = tk.Toplevel(self.root)
        window.title("Manage Tokens")
        window.geometry("1280x720")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        header = tk.Frame(window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        tk.Label(header, text="Manage Tokens", font=("Segoe UI", 18, "bold"), fg="white", bg=self.COLORS['header']).pack(pady=15)
        content_frame = tk.Frame(window, bg=self.COLORS['white'], relief="flat", borderwidth=1, highlightbackground=self.COLORS['border'], highlightthickness=2)
        content_frame.pack(fill=tk.BOTH, expand=True, pady=20, padx=20)
        canvas = tk.Canvas(content_frame, bg=self.COLORS['white'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=self.COLORS['white'])
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def refresh():
            for widget in content.winfo_children():
                widget.destroy()
            voters = self.db.get_all_voters()
            if voters:
                tk.Label(content, text="Registered Voters:", font=("Segoe UI", 12, "bold"), bg=self.COLORS['white'], fg=self.COLORS['text']).pack(anchor='w', pady=(20, 15), padx=30)
                for idx, voter in enumerate(voters, 1):
                    frame = tk.Frame(content, bg="#F8FAFF", relief="flat", borderwidth=1, highlightbackground="#E0E7FF")
                    frame.pack(fill=tk.X, pady=8, padx=30)
                    inner = tk.Frame(frame, bg="#F8FAFF")
                    inner.pack(fill=tk.X, padx=15, pady=12)
                    status = "Voted" if voter['has_voted'] else "Not Voted"
                    status_color = self.COLORS['success'] if voter['has_voted'] else "#95A5A6"
                    tk.Label(inner, text=f"#{idx} - {voter['name']} ({voter['voter_id']})", font=("Segoe UI", 10, "bold"), bg="#F8FAFF", fg=self.COLORS['text']).pack(anchor='w')
                    tk.Label(inner, text=f"Status: {status}", font=("Segoe UI", 9), bg="#F8FAFF", fg=status_color).pack(anchor='w')
                    if voter['token']:
                        token_row = tk.Frame(inner, bg="#F8FAFF")
                        token_row.pack(fill=tk.X, pady=3)
                        tk.Label(token_row, text=f"Token: {voter['token']}", font=("Consolas", 9), bg="#F8FAFF", fg="#5D6D7E").pack(side=tk.LEFT)
                        def copy_token(t=voter['token']):
                            window.clipboard_clear()
                            window.clipboard_append(t)
                            window.update()
                            messagebox.showinfo("Copied", "Token copied!")
                        tk.Button(token_row, text="Copy", command=copy_token, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 8), relief="flat").pack(side=tk.LEFT, padx=5)
                    tk.Label(inner, text=f"Registered: {voter['registration_date'][:10] if voter.get('registration_date') else 'N/A'}", font=("Segoe UI", 8), bg="#F8FAFF", fg="#95A5A6").pack(anchor='w')
                    def delete_voter(vid=voter['voter_id']):
                        if messagebox.askyesno("Confirm", f"Delete voter {voter['name']} ({vid})?"):
                            result = self.db.delete_voter(vid)
                            if result.get('status') == 'ok':
                                messagebox.showinfo("Success", result.get('message'))
                                refresh()
                            else:
                                messagebox.showerror("Error", result.get('message'))
                    tk.Button(inner, text="Delete", command=delete_voter, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 9)).pack(anchor='e')
            else:
                tk.Label(content, text="No registered voters yet.", font=("Segoe UI", 11), bg=self.COLORS['white'], fg="#95A5A6").pack(expand=True, pady=50)
            content.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))

        refresh()
        btn_frame = tk.Frame(window, bg=self.COLORS['light'])
        btn_frame.pack(pady=10)
        self.create_button(btn_frame, "Refresh", refresh, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=window.destroy, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
    def manage_candidates(self):
        window = tk.Toplevel(self.root)
        window.title("Manage Candidates")
        window.geometry("1280x720")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        header = tk.Frame(window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        tk.Label(header, text="Manage Candidates", font=("Segoe UI", 18, "bold"), fg="white", bg=self.COLORS['header']).pack(pady=15)
        content = tk.Frame(window, bg=self.COLORS['white'], relief="flat", borderwidth=1, highlightbackground=self.COLORS['border'], highlightthickness=2)
        content.pack(fill=tk.BOTH, expand=True, pady=20, padx=20)
        add_frame = tk.LabelFrame(content, text=" Add New Candidate ", font=("Segoe UI", 10, "bold"), bg=self.COLORS['white'], fg=self.COLORS['text'])
        add_frame.pack(fill=tk.X, pady=(20, 10), padx=20)
        entry = tk.Entry(add_frame, font=("Segoe UI", 11), width=40)
        entry.pack(pady=10, padx=20, side=tk.LEFT, expand=True, fill=tk.X)

        def add():
            name = entry.get().strip()
            if not name:
                messagebox.showerror("Error", "Enter candidate name")
                return
            result = self.db.add_candidate(name)
            if result.get('status') == 'ok':
                messagebox.showinfo("Success", f"Candidate '{name}' added.")
                entry.delete(0, tk.END)
                refresh_list()
            else:
                messagebox.showerror("Error", result.get('message'))

        tk.Button(add_frame, text="Add", command=add, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 10), width=10, relief="flat").pack(side=tk.RIGHT, padx=20, pady=10)
        list_frame = tk.Frame(content, bg=self.COLORS['white'])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        canvas = tk.Canvas(list_frame, bg=self.COLORS['white'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=self.COLORS['white'])
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def refresh_list():
            for widget in scrollable.winfo_children():
                widget.destroy()
            candidates = self.db.get_candidates()
            if not candidates:
                tk.Label(scrollable, text="No candidates yet.", font=("Segoe UI", 11), fg="#95A5A6", bg=self.COLORS['white']).pack(pady=20)
                return
            for cand in candidates:
                row = tk.Frame(scrollable, bg=self.COLORS['white'])
                row.pack(fill=tk.X, pady=2, padx=10)
                tk.Label(row, text=f"• {cand['name']}", font=("Segoe UI", 11), bg=self.COLORS['white'], fg=self.COLORS['text'], anchor='w').pack(side=tk.LEFT, fill=tk.X, expand=True)

                def remove(cname=cand['name']):
                    if messagebox.askyesno("Confirm", f"Remove candidate '{cname}'?"):
                        result = self.db.remove_candidate(cname)
                        if result.get('status') == 'ok':
                            messagebox.showinfo("Success", result.get('message'))
                            refresh_list()
                        else:
                            messagebox.showerror("Error", result.get('message'))

                tk.Button(row, text="Remove", command=remove, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 9), relief="flat").pack(side=tk.RIGHT)

        refresh_list()
        tk.Button(window, text="Close", command=window.destroy, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(pady=10)
    def reset_votes(self):
        if messagebox.askyesno("Confirm", "Reset all votes? (Keeps voters & candidates)"):
            result = self.db.reset_results()
            messagebox.showinfo("Success", result.get('message'))
    def clear_all_data(self):
        if messagebox.askyesno("Confirm", "Delete ALL data including voters and candidates?"):
            if messagebox.askyesno("Double Confirm", "Are you ABSOLUTELY sure?"):
                result = self.db.clear_all_data()
                messagebox.showinfo("Success", result.get('message'))
    def manage_admins(self):
        window = tk.Toplevel(self.root)
        window.title("Manage Admins")
        window.geometry("1280x780")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        header = tk.Frame(window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        tk.Label(header, text="Manage Admins", font=("Segoe UI", 18, "bold"), fg="white", bg=self.COLORS['header']).pack(pady=15)
        content = tk.Frame(window, bg=self.COLORS['light'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        tk.Label(content, text="Add New Admin", font=("Segoe UI", 12, "bold"), bg=self.COLORS['light']).pack(pady=(0, 10))
        form = tk.Frame(content, bg=self.COLORS['white'], relief="flat", borderwidth=1, highlightbackground=self.COLORS['border'], highlightthickness=2)
        form.pack(fill=tk.X, pady=10)
        inner = tk.Frame(form, bg=self.COLORS['white'])
        inner.pack(fill=tk.X, padx=20, pady=20)
        tk.Label(inner, text="Username:", font=("Segoe UI", 10), bg=self.COLORS['white']).pack(anchor='w', pady=(0, 5))
        new_username = tk.Entry(inner, font=("Segoe UI", 11), width=40)
        new_username.pack(fill=tk.X, pady=(0, 10))
        tk.Label(inner, text="Password:", font=("Segoe UI", 10), bg=self.COLORS['white']).pack(anchor='w', pady=(0, 5))
        pass_frame3 = tk.Frame(inner, bg=self.COLORS['white'])
        pass_frame3.pack(fill=tk.X, pady=(0, 10))
        new_password = tk.Entry(pass_frame3, font=("Segoe UI", 11), show="*", width=37)
        new_password.pack(side=tk.LEFT, fill=tk.X, expand=True)
        show_password3 = tk.BooleanVar(value=False)

        def toggle_password3():
            show_password3.set(not show_password3.get())
            if show_password3.get():
                new_password.config(show="")
                eye_btn3.config(text="Hide")
            else:
                new_password.config(show="*")
                eye_btn3.config(text="Show")

        eye_btn3 = tk.Button(pass_frame3, text="Show", command=toggle_password3, bg=self.COLORS['white'], fg="#5D6D7E", relief="flat", width=6, font=("Segoe UI", 9))
        eye_btn3.pack(side=tk.LEFT, padx=5)

        def add_admin():
            username = new_username.get().strip()
            password = new_password.get().strip()
            if not username or not password:
                messagebox.showerror("Error", "Please fill all fields")
                return
            result = self.db.create_admin(username, password)
            if result.get('status') == 'ok':
                messagebox.showinfo("Success", f"Admin '{username}' created successfully!")
                new_username.delete(0, tk.END)
                new_password.delete(0, tk.END)
            else:
                messagebox.showerror("Error", result.get('message'))

        self.create_button(inner, "Create Admin", add_admin, bg_color=self.COLORS['primary'], width=20).pack(pady=10)
        tk.Label(content, text="Change Password", font=("Segoe UI", 12, "bold"), bg=self.COLORS['light']).pack(pady=(20, 10))
        form2 = tk.Frame(content, bg=self.COLORS['white'], relief="flat", borderwidth=1, highlightbackground=self.COLORS['border'], highlightthickness=2)
        form2.pack(fill=tk.X, pady=10)
        inner2 = tk.Frame(form2, bg=self.COLORS['white'])
        inner2.pack(fill=tk.X, padx=20, pady=20)
        tk.Label(inner2, text="New Password:", font=("Segoe UI", 10), bg=self.COLORS['white']).pack(anchor='w', pady=(0, 5))
        pass_frame2 = tk.Frame(inner2, bg=self.COLORS['white'])
        pass_frame2.pack(fill=tk.X, pady=(0, 10))
        new_pass = tk.Entry(pass_frame2, font=("Segoe UI", 11), show="*", width=37)
        new_pass.pack(side=tk.LEFT, fill=tk.X, expand=True)
        show_password2 = tk.BooleanVar(value=False)

        def toggle_password2():
            show_password2.set(not show_password2.get())
            if show_password2.get():
                new_pass.config(show="")
                eye_btn2.config(text="Hide")
            else:
                new_pass.config(show="*")
                eye_btn2.config(text="Show")

        eye_btn2 = tk.Button(pass_frame2, text="Show", command=toggle_password2, bg=self.COLORS['white'], fg="#5D6D7E", relief="flat", width=6, font=("Segoe UI", 9))
        eye_btn2.pack(side=tk.LEFT, padx=5)

        def change_password():
            password = new_pass.get().strip()
            if not password:
                messagebox.showerror("Error", "Please enter a password")
                return
            result = self.db.update_admin_password(self.current_user, password)
            if result.get('status') == 'ok':
                messagebox.showinfo("Success", "Password updated successfully!")
                new_pass.delete(0, tk.END)
            else:
                messagebox.showerror("Error", result.get('message'))

        self.create_button(inner2, "Update Password", change_password, bg_color=self.COLORS['primary'], width=20).pack(pady=10)
        tk.Button(content, text="Close", command=window.destroy, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(pady=10)
    def logout(self):
        if messagebox.askyesno("Confirm", "Do you want to logout?"):
            self.is_authenticated = False
            self.current_user = None
            self.show_login_screen()
if __name__ == '__main__':
    root = tk.Tk()
    app = AdminGUI(root)
    root.mainloop()