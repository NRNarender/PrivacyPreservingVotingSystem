import sqlite3
import os
from typing import Dict, List, Optional
import hashlib
import os
import binascii
from datetime import datetime
class VotingDatabase:
    def __init__(self, db_path: str = "voting_system.db"):
        self.db_path = db_path
        self.init_database()
        self.init_admin_user()
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS voters (
                voter_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK(length(name) <= 16),
                registration_date TEXT NOT NULL,
                token TEXT UNIQUE CHECK(length(token) <= 16),
                token_issued_date TEXT,
                has_voted INTEGER DEFAULT 0
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS votes (
                vote_id TEXT PRIMARY KEY,
                voter_id TEXT NOT NULL,
                token TEXT NOT NULL,
                candidate TEXT NOT NULL,
                vote_date TEXT NOT NULL,
                FOREIGN KEY (voter_id) REFERENCES voters(voter_id)
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL CHECK(length(name) <= 16)
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_users (
                username TEXT PRIMARY KEY CHECK(length(username) <= 16),
                password TEXT NOT NULL,
                created_date TEXT NOT NULL
            )
        ''')
        cursor.execute("SELECT COUNT(*) FROM candidates")
        if cursor.fetchone()[0] == 0:
            default_candidates = ["Candidate A", "Candidate B", "Candidate C"]
            cursor.executemany("INSERT INTO candidates (name) VALUES (?)", [(c,) for c in default_candidates])
        conn.commit()
        conn.close()
    def init_admin_user(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM admin_users")
            count = cursor.fetchone()[0]
            def _hash_password(password: str, iterations: int = 100_000) -> str:
                salt = os.urandom(16)
                dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)
                return f"pbkdf2_sha256${iterations}${binascii.hexlify(salt).decode()}${binascii.hexlify(dk).decode()}"
            def _is_hashed(pw: str) -> bool:
                return isinstance(pw, str) and pw.startswith('pbkdf2_sha256$')
            def _verify_and_migrate(username: str, stored_pw: str):
                if stored_pw and not _is_hashed(stored_pw):
                    hashed = _hash_password(stored_pw)
                    cursor.execute('''
                        UPDATE admin_users SET password = ? WHERE username = ?
                    ''', (hashed, username))
            if count == 0:
                hashed_default = _hash_password("admin123")
                cursor.execute('''
                    INSERT INTO admin_users (username, password, created_date)
                    VALUES (?, ?, ?)
                ''', ("admin", hashed_default, datetime.now().isoformat()))
                conn.commit()
                print("Default admin user created: username='admin', password='admin123' (stored hashed)")
            else:
                cursor.execute("SELECT username, password FROM admin_users")
                rows = cursor.fetchall()
                for uname, stored in rows:
                    if stored and not _is_hashed(stored):
                        _verify_and_migrate(uname, stored)
                conn.commit()
        except Exception as e:
            print(f"Error initializing admin: {e}")
        finally:
            conn.close()
    def register_voter(self, voter_id: str, name: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            try:
                voter_id = int(voter_id)
            except ValueError:
                return {"status": "error", "message": "Voter ID must be a number"}
            if len(name) > 16:
                return {"status": "error", "message": "Name cannot exceed 16 characters"}
            cursor.execute("SELECT voter_id FROM voters WHERE voter_id = ?", (voter_id,))
            if cursor.fetchone():
                conn.close()
                return {"status": "error", "message": "Voter already registered"}
            registration_date = datetime.now().isoformat()
            cursor.execute('''
                INSERT INTO voters (voter_id, name, registration_date)
                VALUES (?, ?, ?)
            ''', (voter_id, name, registration_date))
            conn.commit()
            conn.close()
            return {"status": "ok", "message": f"Voter {voter_id} registered successfully"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def issue_token(self, voter_id: str, token: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT voter_id FROM voters WHERE voter_id = ?", (voter_id,))
            if not cursor.fetchone():
                conn.close()
                return {"status": "error", "message": "Voter not registered"}
            cursor.execute("SELECT token FROM voters WHERE token = ?", (token,))
            if cursor.fetchone():
                conn.close()
                return {"status": "error", "message": "Token already in use"}
            cursor.execute("SELECT token FROM voters WHERE voter_id = ?", (voter_id,))
            existing_token = cursor.fetchone()
            if existing_token and existing_token[0]:
                conn.close()
                return {"status": "ok", "token": existing_token[0], "message": "Token retrieved"}
            token_date = datetime.now().isoformat()
            cursor.execute('''
                UPDATE voters 
                SET token = ?, token_issued_date = ?
                WHERE voter_id = ?
            ''', (token, token_date, voter_id))
            conn.commit()
            conn.close()
            return {"status": "ok", "token": token, "message": "Token issued"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def get_voter_by_token(self, token: str) -> Optional[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT voter_id, name, has_voted 
                FROM voters 
                WHERE token = ?
            ''', (token,))
            result = cursor.fetchone()
            conn.close()
            if result:
                return {
                    "voter_id": result[0],
                    "name": result[1],
                    "has_voted": bool(result[2])
                }
            return None
        except sqlite3.Error as e:
            conn.close()
            return None
    def mark_token_used(self, token: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT voter_id FROM voters WHERE token = ?", (token,))
            result = cursor.fetchone()
            if not result:
                conn.close()
                return {"status": "error", "message": "Token not found"}
            voter_id = result[0]
            cursor.execute('''
                UPDATE voters 
                SET has_voted = 1 
                WHERE voter_id = ?
            ''', (voter_id,))
            conn.commit()
            conn.close()
            return {"status": "ok"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def record_vote(self, vote_id: str, voter_id: str, token: str, candidate: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            vote_date = datetime.now().isoformat()
            cursor.execute('''
                INSERT INTO votes (vote_id, voter_id, token, candidate, vote_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (vote_id, voter_id, token, candidate, vote_date))
            conn.commit()
            conn.close()
            return {"status": "ok"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def get_all_voters(self) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT voter_id, name, token, registration_date, has_voted
                FROM voters
                ORDER BY registration_date DESC
            ''')
            rows = cursor.fetchall()
            conn.close()
            voters = []
            for row in rows:
                voters.append({
                    "voter_id": row[0],
                    "name": row[1],
                    "token": row[2],
                    "registration_date": row[3],
                    "has_voted": bool(row[4])
                })
            return voters
        except sqlite3.Error as e:
            conn.close()
            return []
    def has_voted(self, token: str) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT has_voted FROM voters WHERE token = ?", (token,))
            result = cursor.fetchone()
            conn.close()
            if result:
                return bool(result[0])
            return False
        except sqlite3.Error as e:
            conn.close()
            return False
    def get_vote_count(self) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM votes")
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except sqlite3.Error as e:
            conn.close()
            return 0
    def get_candidate_counts(self) -> Dict[str, int]:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT candidate, COUNT(*) as count
                FROM votes
                GROUP BY candidate
            ''')
            results = cursor.fetchall()
            conn.close()
            counts = {}
            for row in results:
                counts[row[0]] = row[1]
            return counts
        except sqlite3.Error as e:
            conn.close()
            return {}
    def delete_voter(self, voter_id: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT voter_id FROM voters WHERE voter_id = ?", (voter_id,))
            if not cursor.fetchone():
                conn.close()
                return {"status": "error", "message": "Voter not found"}
            cursor.execute("DELETE FROM votes WHERE voter_id = ?", (voter_id,))
            cursor.execute("DELETE FROM voters WHERE voter_id = ?", (voter_id,))
            conn.commit()
            conn.close()
            return {"status": "ok", "message": f"Voter {voter_id} deleted successfully"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def reset_results(self) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM votes")
            cursor.execute("UPDATE voters SET has_voted = 0")
            conn.commit()
            conn.close()
            return {"status": "ok", "message": "All votes have been reset"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def clear_all_data(self) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM votes")
            cursor.execute("DELETE FROM voters")
            cursor.execute("DELETE FROM candidates")
            default_candidates = ["Candidate A", "Candidate B", "Candidate C"]
            cursor.executemany("INSERT INTO candidates (name) VALUES (?)", [(c,) for c in default_candidates])
            conn.commit()
            conn.close()
            return {"status": "ok", "message": "All data has been cleared"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def authenticate_admin(self, username: str, password: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT password FROM admin_users
                WHERE username = ?
            ''', (username,))
            row = cursor.fetchone()
            conn.close()
            if not row:
                return {"status": "error", "message": "Invalid credentials"}
            stored_pw = row[0]
            try:
                if not stored_pw or not isinstance(stored_pw, str):
                    return {"status": "error", "message": "Invalid credentials"}
                parts = stored_pw.split('$')
                if len(parts) != 4 or parts[0] != 'pbkdf2_sha256':
                    return {"status": "error", "message": "Invalid credentials"}
                iterations = int(parts[1])
                salt = binascii.unhexlify(parts[2].encode())
                expected = parts[3]
                dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)
                if binascii.hexlify(dk).decode() == expected:
                    return {"status": "ok", "username": username}
                else:
                    return {"status": "error", "message": "Invalid credentials"}
            except Exception:
                return {"status": "error", "message": "Invalid credentials"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def create_admin(self, username: str, password: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT username FROM admin_users WHERE username = ?", (username,))
            if cursor.fetchone():
                conn.close()
                return {"status": "error", "message": "Admin username already exists"}
            salt = os.urandom(16)
            iterations = 100_000
            dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)
            password_hash = f"pbkdf2_sha256${iterations}${binascii.hexlify(salt).decode()}${binascii.hexlify(dk).decode()}"
            created_date = datetime.now().isoformat()
            cursor.execute('''
                INSERT INTO admin_users (username, password, created_date)
                VALUES (?, ?, ?)
            ''', (username, password_hash, created_date))
            conn.commit()
            conn.close()
            return {"status": "ok", "message": f"Admin '{username}' created successfully"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def update_admin_password(self, username: str, new_password: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            salt = os.urandom(16)
            iterations = 100_000
            dk = hashlib.pbkdf2_hmac('sha256', new_password.encode('utf-8'), salt, iterations)
            password_hash = f"pbkdf2_sha256${iterations}${binascii.hexlify(salt).decode()}${binascii.hexlify(dk).decode()}"
            cursor.execute('''
                UPDATE admin_users
                SET password = ?
                WHERE username = ?
            ''', (password_hash, username))
            if cursor.rowcount > 0:
                conn.commit()
                conn.close()
                return {"status": "ok", "message": "Password updated successfully"}
            else:
                conn.close()
                return {"status": "error", "message": "Admin not found"}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def add_candidate(self, name: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            name = name.strip()
            if not name:
                return {"status": "error", "message": "Candidate name cannot be empty"}
            cursor.execute("INSERT INTO candidates (name) VALUES (?)", (name,))
            conn.commit()
            conn.close()
            return {"status": "ok", "message": f"Candidate '{name}' added."}
        except sqlite3.IntegrityError:
            conn.close()
            return {"status": "error", "message": "Candidate already exists."}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def remove_candidate(self, name: str) -> Dict:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM candidates WHERE name = ?", (name.strip(),))
            if cursor.rowcount == 0:
                conn.close()
                return {"status": "error", "message": "Candidate not found."}
            conn.commit()
            conn.close()
            return {"status": "ok", "message": f"Candidate '{name}' removed."}
        except sqlite3.Error as e:
            conn.close()
            return {"status": "error", "message": str(e)}
    def get_candidates(self) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT name FROM candidates ORDER BY name")
            rows = cursor.fetchall()
            conn.close()
            return [{"name": row[0]} for row in rows]
        except sqlite3.Error as e:
            conn.close()
            return []