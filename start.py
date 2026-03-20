import threading
import time
import sys
from voter_gui import VoterGUI
import tkinter as tk
from registrar import Registrar
from tally_server import TallyServer
class ThreadedVotingSystem:
    def __init__(self):
        self.gui_root = None
        self.servers = []
        self.server_threads = []
    def start_servers(self):
        print("Starting voting system servers...")
        registrar = Registrar()
        registrar_thread = threading.Thread(target=registrar.start, daemon=True)
        registrar_thread.start()
        self.servers.append(registrar)
        self.server_threads.append(registrar_thread)
        print("Registrar started")
        time.sleep(0.5)
        for i in range(1, 4):
            tally = TallyServer(i)
            tally_thread = threading.Thread(target=tally.start, daemon=True)
            tally_thread.start()
            self.servers.append(tally)
            self.server_threads.append(tally_thread)
            print(f"Tally Server {i} started")
        time.sleep(1)
        print("\nAll servers started successfully!")
    def start_gui(self):
        print("\nStarting voter GUI...")
        self.gui_root = tk.Tk()
        app = VoterGUI(self.gui_root)
        self.gui_root.protocol("WM_DELETE_WINDOW", self.shutdown)
        self.gui_root.mainloop()
    def shutdown(self):
        print("\nShutting down servers...")
        for server in self.servers:
            try:
                server.stop()
            except:
                pass
        if self.gui_root:
            self.gui_root.destroy()
        print("Shutdown complete.")
        sys.exit(0)
    def run(self):
        try:
            self.start_servers()
            self.start_gui()
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            print(f"Error: {e}")
            self.shutdown()
if __name__ == '__main__':
    system = ThreadedVotingSystem()
    system.run()