import socket
import json
import time
from typing import Dict, List
from shamir_secret_sharing import ShamirSecretSharing, hash_vote
from database import VotingDatabase
class VotingCoordinator:
    def __init__(self):
        self.sss = ShamirSecretSharing(k=2, n=3)
        self.tally_server_ports = [8001, 8002, 8003]
        self.registrar_port = 9000
        self.db = VotingDatabase()
    def _send_request(self, port: int, request: Dict) -> Dict:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect(('localhost', port))
            sock.sendall(json.dumps(request).encode('utf-8'))
            response = json.loads(sock.recv(4096).decode('utf-8'))
            sock.close()
            return response
        except Exception as e:
            return {"status": "error", "message": str(e)}
    def register_voter(self, voter_id: str, name: str) -> Dict:
        return self.db.register_voter(voter_id, name)
    def get_token(self, voter_id: str) -> Dict:
        voters = self.db.get_all_voters()
        for voter in voters:
            if voter['voter_id'] == voter_id and voter.get('token'):
                return {"status": "ok", "token": voter['token'], "message": "Token retrieved"}
        import secrets
        token = secrets.token_urlsafe(16)
        result = self.db.issue_token(voter_id, token)
        if result.get('status') == 'ok':
            return {"status": "ok", "token": result.get('token', token), "message": "Token issued"}
        else:
            return result
    def submit_vote(self, token: str, candidate: str) -> Dict:
        voter_info = self.db.get_voter_by_token(token)
        if not voter_info:
            return {"status": "error", "message": "Invalid voting token"}
        if self.db.has_voted(token):
            return {"status": "error", "message": "Token already used"}
        voter_id = voter_info["voter_id"]
        timestamp = time.time()
        vote_id = f"{voter_id}_{timestamp}_{hash(abs(time.time()))}"
        vote_value = 1 
        shares = self.sss.create_shares(vote_value)
        success_count = 0
        for i, (x, y) in enumerate(shares):
            share_request = {
                "action": "store_share",
                "vote_id": vote_id,
                "share_value": y
            }
            response = self._send_request(self.tally_server_ports[i], share_request)
            if response.get('status') == 'ok':
                success_count += 1
        if success_count < 2:
            return {
                "status": "error",
                "message": "Failed to store enough shares"
            }
        self.db.record_vote(vote_id, voter_id, token, candidate)
        self.db.mark_token_used(token)
        return {
            "status": "ok",
            "message": "Vote submitted successfully",
            "vote_id": vote_id
        }
    def get_tally(self) -> Dict:
        try:
            all_shares_by_server = {}
            vote_ids = set()
            for server_id, port in enumerate(self.tally_server_ports, start=1):
                request = {"action": "get_all_shares"}
                response = self._send_request(port, request)
                if response.get('status') == 'ok':
                    shares_list = response.get('shares', [])
                    all_shares_by_server[server_id] = shares_list
                    for vote_id, _ in shares_list:
                        vote_ids.add(vote_id)
            if not vote_ids:
                return {
                    "status": "ok",
                    "total_votes": 0,
                    "message": "No votes recorded",
                    "candidate_counts": {}
                }
            vote_count = 0
            reconstructed_votes = []
            for vote_id in vote_ids:
                shares_for_vote = []
                for server_id in range(1, 4):
                    if server_id in all_shares_by_server:
                        for vid, val in all_shares_by_server[server_id]:
                            if vid == vote_id:
                                shares_for_vote.append((server_id, val))
                                break
                if len(shares_for_vote) >= 2:
                    try:
                        reconstructed_value = self.sss.reconstruct_secret(shares_for_vote)
                        if reconstructed_value == 1:
                            vote_count += 1
                        reconstructed_votes.append({
                            "vote_id": vote_id,
                            "value": reconstructed_value
                        })
                    except Exception as e:
                        print(f"Error reconstructing vote {vote_id}: {e}")
            candidate_counts = self.db.get_candidate_counts()
            return {
                "status": "ok",
                "total_votes": vote_count,
                "total_shares_recorded": len(vote_ids),
                "votes": reconstructed_votes,
                "candidate_counts": candidate_counts
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    def check_servers(self) -> Dict:
        servers_status = {}
        request = {"action": "ping"}
        response = self._send_request(self.registrar_port, request)
        servers_status['registrar'] = response.get('status') == 'ok'
        for i, port in enumerate(self.tally_server_ports, start=1):
            request = {"action": "ping"}
            response = self._send_request(port, request)
            servers_status[f'tally_server_{i}'] = response.get('status') == 'ok'
        return {
            "status": "ok",
            "servers": servers_status,
            "all_online": all(servers_status.values())
        }
def hash(data):
    import hashlib
    return int(hashlib.md5(str(data).encode()).hexdigest(), 16) % 1000000