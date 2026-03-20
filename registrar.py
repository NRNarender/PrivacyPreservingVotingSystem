import socket
import json
import threading
from typing import Dict, Set
class Registrar:
    def __init__(self, port: int = 9000):
        self.port = port
        self.registered_voters: Dict[str, Dict] = {}
        self.voting_tokens: Dict[str, str] = {}
        self.used_tokens: Set[str] = set()
        self.running = False
        self.server_socket = None
    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('localhost', self.port))
        self.server_socket.listen(5)
        self.running = True
        print(f"Registrar listening on port {self.port}")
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
        if action == 'register':
            return self._register_voter(request)
        elif action == 'get_token':
            return self._get_token(request)
        elif action == 'validate_token':
            return self._validate_token(request)
        elif action == 'mark_token_used':
            return self._mark_token_used(request)
        elif action == 'ping':
            return {"status": "ok", "service": "registrar"}
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    def _register_voter(self, request: Dict) -> Dict:
        voter_id = request.get('voter_id')
        name = request.get('name', '')
        if not voter_id:
            return {"status": "error", "message": "Missing voter_id"}
        if voter_id in self.registered_voters:
            return {"status": "error", "message": "Voter already registered"}
        self.registered_voters[voter_id] = {
            "voter_id": voter_id,
            "name": name,
            "registered": True
        }
        print(f"Registered voter: {voter_id} ({name})")
        return {"status": "ok", "message": f"Voter {voter_id} registered successfully"}
    def _get_token(self, request: Dict) -> Dict:
        voter_id = request.get('voter_id')
        if not voter_id:
            return {"status": "error", "message": "Missing voter_id"}
        if voter_id not in self.registered_voters:
            return {"status": "error", "message": "Voter not registered"}
        existing_tokens = [token for token, vid in self.voting_tokens.items() if vid == voter_id]
        if existing_tokens:
            token = existing_tokens[0]
            return {
                "status": "ok",
                "token": token,
                "message": "Token retrieved"
            }
        import secrets
        token = secrets.token_urlsafe(16)
        self.voting_tokens[token] = voter_id
        print(f"Issued token to voter: {voter_id}")
        return {
            "status": "ok",
            "token": token,
            "message": "Token issued"
        }
    def _validate_token(self, request: Dict) -> Dict:
        token = request.get('token')
        if not token:
            return {"status": "error", "message": "Missing token"}
        if token in self.used_tokens:
            return {"status": "error", "message": "Token already used"}
        if token not in self.voting_tokens:
            return {"status": "error", "message": "Invalid token"}
        voter_id = self.voting_tokens[token]
        return {
            "status": "ok",
            "valid": True,
            "voter_id": voter_id
        }
    def _mark_token_used(self, request: Dict) -> Dict:
        token = request.get('token')
        if not token:
            return {"status": "error", "message": "Missing token"}
        self.used_tokens.add(token)
        print(f"Marked token as used: {token}")
        return {"status": "ok", "message": "Token marked as used"}
if __name__ == '__main__':
    registrar = Registrar()
    try:
        registrar.start()
    except KeyboardInterrupt:
        print("\nShutting down registrar...")
        registrar.stop()