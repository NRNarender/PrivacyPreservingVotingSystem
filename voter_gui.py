import tkinter as tk
from tkinter import messagebox, ttk, scrolledtext
from voting_coordinator import VotingCoordinator
class VoterGUI:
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
        self.root.title("Privacy-Preserving Voting System")
        self.root.geometry("1280x720")
        self.root.configure(bg=self.COLORS['light'])
        self.center_window()
        self.coordinator = VotingCoordinator()
        self.token = None
        self.current_frame = None
        self.create_main_menu()
    def center_window(self, window=None):
        win = window or self.root
        win.update_idletasks()
        width = win.winfo_width()
        height = win.winfo_height()
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
    def create_modern_button(self, parent, text, command, bg_color=None, width=35, height=2):
        bg_color = bg_color or self.COLORS['primary']
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            width=width,
            height=height,
            font=("Segoe UI", 11, "bold"),
            bg=bg_color,
            fg=self.COLORS['white'],
            relief="flat",
            borderwidth=0,
            cursor="hand2",
            activebackground=self.COLORS['accent'],
            activeforeground=self.COLORS['white'],
            highlightthickness=0,
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=self.COLORS['accent']))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
        return btn
    def create_main_menu(self):
        if self.current_frame:
            self.current_frame.destroy()
        header = tk.Frame(self.root, bg=self.COLORS['header'], height=100)
        header.pack(fill=tk.X)
        title = tk.Label(
            header,
            text="Privacy-Preserving Voting System",
            font=("Segoe UI", 24, "bold"),
            fg=self.COLORS['white'],
            bg=self.COLORS['header']
        )
        title.pack(pady=20)
        subtitle = tk.Label(
            header,
            text="Secure Voting with 2-of-3 Shamir Secret Sharing",
            font=("Segoe UI", 10),
            fg="#A0C4FF",
            bg=self.COLORS['header']
        )
        subtitle.pack()
        self.current_frame = tk.Frame(self.root, bg=self.COLORS['light'])
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        info_frame = tk.Frame(
            self.current_frame,
            bg=self.COLORS['white'],
            relief="flat",
            borderwidth=1,
            highlightbackground=self.COLORS['border'],
            highlightthickness=2
        )
        info_frame.pack(fill=tk.X, pady=(0, 20))
        info_label = tk.Label(
            info_frame,
            text="Welcome! This system ensures your votes remain private using advanced cryptography.",
            font=("Segoe UI", 10),
            fg="#5D6D7E",
            bg=self.COLORS['white'],
            wraplength=600,
            justify="center"
        )
        info_label.pack(pady=15)
        buttons = [
            ("Register Voter", self.show_register_window),
            ("Cast Vote", self.show_vote_window),
            ("View Results", self.show_results_window),
            ("Server Status", self.show_status_window),
            ("Admin Tools", self.open_admin_console),
        ]
        for text, command in buttons:
            btn = self.create_modern_button(
                self.current_frame,
                text,
                command,
                bg_color=self.COLORS['primary'],
                width=40,
                height=2
            )
            btn.pack(pady=8)
        footer = tk.Frame(self.root, bg=self.COLORS['dark'], height=40)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        footer_text = tk.Label(
            footer,
            text="© 2025 Narender's Privacy-Preserving Voting System | Built with Secure Multi-Party Computation",
            font=("Segoe UI", 8),
            fg="#B0C4DE",
            bg=self.COLORS['dark']
        )
        footer_text.pack(pady=12)
    def show_register_window(self):
        window = tk.Toplevel(self.root)
        window.title("Register Voter")
        window.geometry("1280x720")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        header = tk.Frame(window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        title = tk.Label(
            header,
            text="Voter Registration",
            font=("Segoe UI", 18, "bold"),
            fg=self.COLORS['white'],
            bg=self.COLORS['header']
        )
        title.pack(pady=15)
        form_frame = tk.Frame(window, bg=self.COLORS['white'], relief="flat", borderwidth=1, highlightbackground=self.COLORS['border'], highlightthickness=2)
        form_frame.pack(fill=tk.X, pady=20, padx=20)
        form_content = tk.Frame(form_frame, bg=self.COLORS['white'])
        form_content.pack(fill=tk.X, padx=40, pady=30)
        tk.Label(form_content, text="Voter ID *", font=("Segoe UI", 10, "bold"), fg=self.COLORS['text'], bg=self.COLORS['white']).pack(anchor='w', pady=(0, 5))
        voter_id_entry = tk.Entry(form_content, font=("Segoe UI", 11), relief="flat", borderwidth=2, highlightthickness=2, highlightbackground=self.COLORS['border'], highlightcolor=self.COLORS['primary'], width=40)
        voter_id_entry.pack(fill=tk.X, pady=(0, 15))
        tk.Label(form_content, text="Full Name *", font=("Segoe UI", 10, "bold"), fg=self.COLORS['text'], bg=self.COLORS['white']).pack(anchor='w', pady=(0, 5))
        name_entry = tk.Entry(form_content, font=("Segoe UI", 11), relief="flat", borderwidth=2, highlightthickness=2, highlightbackground=self.COLORS['border'], highlightcolor=self.COLORS['primary'], width=40)
        name_entry.pack(fill=tk.X)
        btn_frame = tk.Frame(window, bg=self.COLORS['light'])
        btn_frame.pack(pady=20)
        def register():
            voter_id = voter_id_entry.get().strip()
            name = name_entry.get().strip()
            if not voter_id or not name:
                messagebox.showerror("Error", "Please fill all fields")
                return
            result = self.coordinator.db.register_voter(voter_id, name)
            if result.get('status') == 'ok':
                token_result = self.coordinator.get_token(voter_id)
                if token_result.get('status') == 'ok':
                    token = token_result.get('token')
                    self.show_token_with_copy(window, name, voter_id, token)
                else:
                    messagebox.showerror("Error", f"Failed to get token: {token_result.get('message')}")
            else:
                messagebox.showerror("Error", f"Registration failed: {result.get('message')}")
        tk.Button(btn_frame, text="Register", command=register, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 11), width=15, height=2, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", command=window.destroy, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 11), width=15, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
    def show_token_with_copy(self, parent, name, voter_id, token):
        dialog = tk.Toplevel(parent)
        dialog.title("Registration Successful")
        dialog.geometry("1280x720")
        dialog.configure(bg=self.COLORS['light'])
        self.center_window(dialog)
        dialog.transient(parent)
        dialog.grab_set()
        content = tk.Frame(dialog, bg=self.COLORS['light'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        tk.Label(content, text="Registration Successful!", font=("Segoe UI", 14, "bold"), bg=self.COLORS['light'], fg=self.COLORS['success']).pack(pady=10)
        tk.Label(content, text=f"Voter: {name} ({voter_id})", font=("Segoe UI", 11), bg=self.COLORS['light'], fg=self.COLORS['text']).pack(pady=5)
        tk.Label(content, text="Your Voting Token:", font=("Segoe UI", 10, "bold"), bg=self.COLORS['light'], fg=self.COLORS['text']).pack(pady=(15, 5))
        token_frame = tk.Frame(content, bg=self.COLORS['white'], relief="flat", borderwidth=1, highlightbackground=self.COLORS['border'], highlightthickness=2)
        token_frame.pack(fill=tk.X, pady=10)
        inner = tk.Frame(token_frame, bg=self.COLORS['white'])
        inner.pack(fill=tk.X, padx=15, pady=15)
        token_label = tk.Label(inner, text=token, font=("Consolas", 10), bg=self.COLORS['white'], fg="#5D6D7E", anchor='w')
        token_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        def copy_token():
            dialog.clipboard_clear()
            dialog.clipboard_append(token)
            dialog.update()
            messagebox.showinfo("Copied", "Token copied to clipboard!")
        tk.Button(inner, text="Copy", command=copy_token, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 9), relief="flat").pack(side=tk.RIGHT, padx=(5, 0))
        tk.Label(content, text="Keep this token safe - you'll need it to vote!", font=("Segoe UI", 9), bg=self.COLORS['light'], fg="#7F8C8D").pack(pady=10)
        tk.Button(content, text="OK", command=dialog.destroy, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 11), width=15, relief="flat", cursor="hand2").pack(pady=10)
    def show_vote_window(self):
        window = tk.Toplevel(self.root)
        window.title("Cast Vote")
        window.geometry("1280x720")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        header = tk.Frame(window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        title = tk.Label(header, text="Cast Your Vote", font=("Segoe UI", 18, "bold"),
                         fg=self.COLORS['white'], bg=self.COLORS['header'])
        title.pack(pady=15)
        form_frame = tk.Frame(window, bg=self.COLORS['white'],
                              relief="flat", borderwidth=1,
                              highlightbackground=self.COLORS['border'],
                              highlightthickness=2)
        form_frame.pack(fill=tk.BOTH, expand=True, pady=20, padx=20)
        form_content = tk.Frame(form_frame, bg=self.COLORS['white'])
        form_content.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        tk.Label(form_content, text="Voting Token *",
                 font=("Segoe UI", 10, "bold"), fg=self.COLORS['text'],
                 bg=self.COLORS['white']).pack(anchor='w', pady=(0, 5))
        token_frame = tk.Frame(form_content, bg=self.COLORS['white'])
        token_frame.pack(fill=tk.X, pady=(0, 20))
        token_entry = tk.Entry(token_frame, font=("Segoe UI", 11),
                                relief="flat", borderwidth=2,
                                highlightthickness=2,
                                highlightbackground=self.COLORS['border'],
                                highlightcolor=self.COLORS['primary'], width=40)
        token_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        def get_token():
            voters = self.coordinator.db.get_all_voters()
            if voters and voters[0].get('token'):
                token_entry.delete(0, tk.END)
                token_entry.insert(0, voters[0]['token'])
        tk.Button(token_frame, text="Get Token", command=get_token,
                  font=("Segoe UI", 9), bg="#E3EEFF",
                  fg=self.COLORS['primary'], relief="flat").pack(side=tk.LEFT, padx=5)
        tk.Label(form_content, text="Select Candidate *",
                 font=("Segoe UI", 10, "bold"), fg=self.COLORS['text'],
                 bg=self.COLORS['white']).pack(anchor='w', pady=(0, 10))
        candidate_var = tk.StringVar(value="")
        candidates = self.coordinator.db.get_candidates()
        if not candidates:
            tk.Label(form_content, text="No candidates available. Contact admin.",
                     font=("Segoe UI", 10), fg=self.COLORS['danger'],
                     bg=self.COLORS['white']).pack(pady=20)
            candidate_var.set("")
        else:
            for cand in candidates:
                candidate = cand['name']
                rb = tk.Radiobutton(
                    form_content,
                    text=candidate,
                    variable=candidate_var,
                    value=candidate,
                    font=("Segoe UI", 11),
                    bg=self.COLORS['white'],
                    fg=self.COLORS['text'],
                    selectcolor=self.COLORS['border'],
                    activebackground=self.COLORS['light'],
                    relief="flat",
                    highlightthickness=0,
                    indicatoron=0,
                    padx=12, pady=8,
                    width=20,
                    anchor='w'
                )
                rb.pack(anchor='w', pady=2)
                def hover_enter(e, b=rb, candidate=candidate):
                    if candidate_var.get() != candidate:
                        b.config(bg=self.COLORS['accent'], fg="white")
                def hover_leave(e, b=rb, candidate=candidate):
                    if candidate_var.get() != candidate:
                        b.config(bg=self.COLORS['white'], fg=self.COLORS['text'])
                rb.bind("<Enter>", hover_enter)
                rb.bind("<Leave>", hover_leave)
        btn_frame = tk.Frame(window, bg=self.COLORS['light'])
        btn_frame.pack(pady=20)
        def cast_vote():
            token = token_entry.get().strip()
            candidate = candidate_var.get()
            if not token:
                messagebox.showerror("Error", "Please enter a voting token")
                return
            if not candidate:
                messagebox.showerror("Error", "Please select a candidate")
                return
            result = self.coordinator.submit_vote(token, candidate)
            if result.get('status') == 'ok':
                messagebox.showinfo("Success",
                                    f"Vote submitted successfully!\nCandidate: {candidate}")
                window.destroy()
            else:
                messagebox.showerror("Error", f"Vote failed: {result.get('message')}")
        tk.Button(btn_frame, text="Submit Vote", command=cast_vote,
                  bg=self.COLORS['primary'], fg="white",
                  font=("Segoe UI", 11), width=15, height=2,
                  relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", command=window.destroy,
                  bg=self.COLORS['danger'], fg="white",
                  font=("Segoe UI", 11), width=15,
                  relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
    def show_results_window(self):
        window = tk.Toplevel(self.root)
        window.title("Voting Results")
        window.geometry("1280x720")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        header = tk.Frame(window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        title = tk.Label(header, text="Voting Results", font=("Segoe UI", 18, "bold"), fg=self.COLORS['white'], bg=self.COLORS['header'])
        title.pack(pady=15)
        results_frame = tk.Frame(window, bg=self.COLORS['white'], relief="flat", borderwidth=1, highlightbackground=self.COLORS['border'], highlightthickness=2)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=20, padx=20)
        text_area = scrolledtext.ScrolledText(results_frame, font=("Consolas", 10), bg=self.COLORS['white'], fg=self.COLORS['text'], relief="flat", borderwidth=0, wrap=tk.WORD)
        text_area.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        def refresh():
            text_area.config(state=tk.NORMAL)
            text_area.delete(1.0, tk.END)
            result = self.coordinator.get_tally()
            if result.get('status') == 'ok':
                total_votes = result.get('total_votes', 0)
                candidate_counts = result.get('candidate_counts', {})
                text_area.insert(tk.END, "════════════════════════════════════\n")
                text_area.insert(tk.END, " VOTING RESULTS\n")
                text_area.insert(tk.END, "════════════════════════════════════\n\n")
                text_area.insert(tk.END, f"Total Votes: {total_votes}\n\n")
                if candidate_counts:
                    text_area.insert(tk.END, "Candidate Breakdown:\n")
                    for candidate, count in candidate_counts.items():
                        text_area.insert(tk.END, f" {candidate}: {count} vote(s)\n")
                    text_area.insert(tk.END, "\n")
                from datetime import datetime
                text_area.insert(tk.END, f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            else:
                text_area.insert(tk.END, f"Error: {result.get('message')}")
            text_area.config(state=tk.DISABLED)
        refresh()
        btn_frame = tk.Frame(window, bg=self.COLORS['light'])
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Refresh", command=refresh, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=window.destroy, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
    def show_tokens_window_admin(self, parent_window):
        window = tk.Toplevel(parent_window)
        window.title("Manage Tokens (Admin)")
        window.geometry("1280x720")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        header = tk.Frame(window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        title = tk.Label(header, text="Manage Tokens (Admin)", font=("Segoe UI", 18, "bold"), fg=self.COLORS['white'], bg=self.COLORS['header'])
        title.pack(pady=15)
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
            voters = self.coordinator.db.get_all_voters()
            if voters:
                tk.Label(content, text="Registered Voters:", font=("Segoe UI", 12, "bold"), bg=self.COLORS['white'], fg=self.COLORS['text']).pack(anchor='w', pady=(20, 15), padx=30)
                for idx, voter in enumerate(voters, 1):
                    frame = tk.Frame(content, bg="#F8FAFF", relief="flat", borderwidth=1, highlightbackground="#E0E7FF")
                    frame.pack(fill=tk.X, pady=8, padx=30)
                    inner = tk.Frame(frame, bg="#F8FAFF")
                    inner.pack(fill=tk.X, padx=15, pady=12)
                    voter_display = f"#{idx} - {voter['name']} ({voter['voter_id']})"
                    if voter['has_voted']:
                        voter_display += " Voted"
                    tk.Label(inner, text=voter_display, font=("Segoe UI", 10, "bold"), bg="#F8FAFF", fg=self.COLORS['text']).pack(anchor='w')
                    if voter['token']:
                        token_row = tk.Frame(inner, bg="#F8FAFF")
                        token_row.pack(fill=tk.X, pady=3)
                        tk.Label(token_row, text=f"Token: {voter['token']}", font=("Consolas", 9), bg="#F8FAFF", fg="#5D6D7E").pack(side=tk.LEFT)
                        def copy_token(token=voter['token']):
                            window.clipboard_clear()
                            window.clipboard_append(token)
                            window.update()
                            messagebox.showinfo("Copied", "Token copied to clipboard!")
                        tk.Button(token_row, text="Copy", command=copy_token, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 8), relief="flat", padx=5).pack(side=tk.LEFT, padx=5)
                    tk.Label(inner, text=f"Registered: {voter['registration_date'][:10] if voter.get('registration_date') else 'N/A'}", font=("Segoe UI", 8), bg="#F8FAFF", fg="#95A5A6").pack(anchor='w')
                    def delete_voter(vid=voter['voter_id'], vname=voter['name']):
                        if messagebox.askyesno("Confirm", f"Delete voter {vname} ({vid})?"):
                            result = self.coordinator.db.delete_voter(vid)
                            if result.get('status') == 'ok':
                                messagebox.showinfo("Success", result.get('message'))
                                refresh()
                            else:
                                messagebox.showerror("Error", result.get('message'))
                    tk.Button(inner, text="Delete", command=delete_voter, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 9)).pack(anchor='e')
            else:
                tk.Label(content, text="No registered voters yet.", font=("Segoe UI", 11), bg=self.COLORS['white'], fg="#95A5A6", justify="center").pack(expand=True, pady=50)
            content.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
        refresh()
        btn_frame = tk.Frame(window, bg=self.COLORS['light'])
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Refresh", command=refresh, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=window.destroy, bg=self.COLORS['danger'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=5)
    def show_status_window(self):
        window = tk.Toplevel(self.root)
        window.title("Server Status")
        window.geometry("1280x720")
        window.configure(bg=self.COLORS['light'])
        self.center_window(window)
        result = self.coordinator.check_servers()
        servers = result.get('servers', {})
        all_online = result.get('all_online')
        header = tk.Frame(window, bg=self.COLORS['header'], height=50)
        header.pack(fill=tk.X)
        tk.Label(header, text="Server Status", font=("Segoe UI", 14, "bold"), fg=self.COLORS['white'], bg=self.COLORS['header']).pack(pady=12)
        content = tk.Frame(window, bg=self.COLORS['light'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        for server, online in servers.items():
            frame = tk.Frame(content, bg=self.COLORS['white'])
            frame.pack(fill=tk.X, pady=5)
            status_text = "Online" if online else "Offline"
            status_color = self.COLORS['success'] if online else self.COLORS['danger']
            tk.Label(frame, text=f"{server}: {status_text}", font=("Segoe UI", 10), bg=self.COLORS['white'], fg=status_color).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Label(content, text=f"\nOverall: {'All Systems Online' if all_online else 'Some Systems Offline'}", font=("Segoe UI", 10, "bold"), bg=self.COLORS['light'], fg=self.COLORS['success'] if all_online else self.COLORS['danger']).pack(pady=10)
        tk.Button(content, text="Close", command=window.destroy, bg=self.COLORS['primary'], fg="white", font=("Segoe UI", 10), width=15, relief="flat", cursor="hand2").pack(pady=10)
    def open_admin_console(self):
        try:
            import subprocess
            import sys
            subprocess.Popen([sys.executable, 'admin_gui.py'])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open admin console:\n{str(e)}")
if __name__ == '__main__':
    root = tk.Tk()
    app = VoterGUI(root)
    root.mainloop()