import socket
import json
import threading
from typing import List, Tuple, Dict
from shamir_secret_sharing import ShamirSecretSharing
class TallyServer:
    def __init__(self, server_id: int, port: int = 8000):
        self.server_id = server_id
        self.port = port + server_id
        self.shares: List[Tuple[int, int]] = [] 
        self.sss = ShamirSecretSharing(k=2, n=3)
        self.running = False
        self.server_socket = None
    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('localhost', self.port))
        self.server_socket.listen(5)
        self.running = True
        print(f"Tally Server {self.server_id} listening on port {self.port}")
        while self.running:
            try:
                client_socket, address = self.server_socket.accept()
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_socket, address)
                )
                client_thread.start()
            except Exception as e:
                if self.running:
                    print(f"Error accepting connection: {e}")
    def stop(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()
    def _handle_client(self, client_socket: socket.socket, address):
        try:
            data = client_socket.recv(4096).decode('utf-8')
            request = json.loads(data)
            response = self._process_request(request)
            client_socket.sendall(json.dumps(response).encode('utf-8'))
        except Exception as e:
            print(f"Error handling client: {e}")
            error_response = {"status": "error", "message": str(e)}
            client_socket.sendall(json.dumps(error_response).encode('utf-8'))
        finally:
            client_socket.close()
    def _process_request(self, request: Dict) -> Dict:
        action = request.get('action')
        if action == 'store_share':
            return self._store_share(request)
        elif action == 'get_share':
            return self._get_share(request)
        elif action == 'get_all_shares':
            return self._get_all_shares()
        elif action == 'aggregate_shares':
            return self._aggregate_shares(request)
        elif action == 'ping':
            return {"status": "ok", "server_id": self.server_id}
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    def _store_share(self, request: Dict) -> Dict:
        vote_id = request.get('vote_id')
        share_value = request.get('share_value')
        if vote_id is None or share_value is None:
            return {"status": "error", "message": "Missing vote_id or share_value"}
        self.shares.append((vote_id, share_value))
        print(f"Server {self.server_id}: Stored share for vote {vote_id}")
        return {"status": "ok", "server_id": self.server_id}
    def _get_share(self, request: Dict) -> Dict:
        vote_id = request.get('vote_id')
        if vote_id is None:
            return {"status": "error", "message": "Missing vote_id"}
        for vid, share_val in self.shares:
            if vid == vote_id:
                return {"status": "ok", "vote_id": vote_id, "share_value": share_val}
        return {"status": "error", "message": f"Share not found for vote_id {vote_id}"}
    def _get_all_shares(self) -> Dict:
        return {
            "status": "ok",
            "server_id": self.server_id,
            "shares": self.shares,
            "count": len(self.shares)
        }
    def _aggregate_shares(self, request: Dict) -> Dict:
        vote_ids = request.get('vote_ids', [])
        if not vote_ids:
            return {"status": "error", "message": "No vote_ids provided"}
        relevant_shares = [(vid, val) for vid, val in self.shares if vid in vote_ids]
        if not relevant_shares:
            return {"status": "error", "message": "No relevant shares found"}
        aggregated_value = 0
        for vid, val in relevant_shares:
            aggregated_value = (aggregated_value + val) % self.sss.prime
        return {
            "status": "ok",
            "server_id": self.server_id,
            "aggregated_share": (self.server_id, aggregated_value),
            "count": len(relevant_shares)
        }
if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: python tally_server.py <server_id>")
        sys.exit(1)
    server_id = int(sys.argv[1])
    server = TallyServer(server_id)
    try:
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down tally server...")
        server.stop()