import subprocess
import sys
import time
import os
from voter_gui import VoterGUI
import tkinter as tk
try:
    import signal
    signal_available = True
except ImportError:
    signal_available = False
class VotingSystem:
    def __init__(self):
        self.processes = []
        self.gui_root = None
    def start_servers(self):
        print("Starting voting system servers...")
        is_windows = os.name == 'nt'
        if is_windows:
            registrar = subprocess.Popen(
                [sys.executable, 'registrar.py'],
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            registrar = subprocess.Popen(
                [sys.executable, 'registrar.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
        self.processes.append(registrar)
        print("Registrar started")
        for i in range(1, 4):
            if is_windows:
                tally = subprocess.Popen(
                    [sys.executable, 'tally_server.py', str(i)],
                    creationflags=subprocess.CREATE_NEW_CONSOLE
                )
            else:
                tally = subprocess.Popen(
                    [sys.executable, 'tally_server.py', str(i)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
            self.processes.append(tally)
            print(f"Tally Server {i} started")
        time.sleep(2)
        print("\nAll servers started successfully!")
    def start_gui(self):
        print("\nStarting voter GUI...")
        self.gui_root = tk.Tk()
        app = VoterGUI(self.gui_root)
        self.gui_root.protocol("WM_DELETE_WINDOW", self.shutdown)
        self.gui_root.mainloop()
    def shutdown(self):
        print("\nShutting down servers...")
        for process in self.processes:
            try:
                process.terminate()
                if os.name == 'nt':
                    import subprocess
                    subprocess.run(['taskkill', '/F', '/T', '/PID', str(process.pid)], 
                                    capture_output=True)
            except:
                pass
        if self.gui_root:
            self.gui_root.destroy()
        print("Shutdown complete.")
        sys.exit(0)
    def run(self):
        if signal_available:
            try:
                signal.signal(signal.SIGINT, lambda s, f: self.shutdown())
                signal.signal(signal.SIGTERM, lambda s, f: self.shutdown())
            except:
                pass
        try:
            self.start_servers()
            self.start_gui()
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            print(f"Error: {e}")
            self.shutdown()
if __name__ == '__main__':
    system = VotingSystem()
    system.run()