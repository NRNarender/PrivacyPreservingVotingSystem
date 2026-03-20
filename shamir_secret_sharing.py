import random
import hashlib
from typing import List, Tuple
class ShamirSecretSharing:
    PRIME = 2**256 - 189 
    def __init__(self, k: int = 2, n: int = 3, prime: int = None):
        self.k = k
        self.n = n
        self.prime = prime if prime else ShamirSecretSharing.PRIME
    def _eval_poly(self, coeffs: List[int], x: int) -> int:
        result = 0
        for i, coeff in enumerate(coeffs):
            result = (result + coeff * pow(x, i, self.prime)) % self.prime
        return result
    def create_shares(self, secret: int) -> List[Tuple[int, int]]:
        if not (0 <= secret < self.prime):
            raise ValueError(f"Secret must be in range [0, {self.prime})")
        coeffs = [secret]
        for _ in range(1, self.k):
            coeffs.append(random.randint(1, self.prime - 1))
        shares = []
        for x in range(1, self.n + 1):
            y = self._eval_poly(coeffs, x)
            shares.append((x, y))
        return shares
    def reconstruct_secret(self, shares: List[Tuple[int, int]]) -> int:
        if len(shares) < self.k:
            raise ValueError(f"Need at least {self.k} shares to reconstruct")
        secret = 0
        for i in range(self.k):
            x_i, y_i = shares[i]
            numerator = 1
            denominator = 1
            for j in range(self.k):
                if i == j:
                    continue
                x_j, _ = shares[j]
                numerator = (numerator * (-x_j)) % self.prime
                denominator = (denominator * (x_i - x_j)) % self.prime
            inv = pow(denominator, self.prime - 2, self.prime)
            lagrange_basis = (numerator * inv) % self.prime
            secret = (secret + y_i * lagrange_basis) % self.prime
        return secret
    def add_shares(self, share1: Tuple[int, int], share2: Tuple[int, int]) -> Tuple[int, int]:
        if share1[0] != share2[0]:
            raise ValueError("Shares must have the same x coordinate for addition")
        x = share1[0]
        y_sum = (share1[1] + share2[1]) % self.prime
        return (x, y_sum)
def int_to_bytes(value: int) -> bytes:
    return value.to_bytes((value.bit_length() + 7) // 8, 'big')
def bytes_to_int(data: bytes) -> int:
    return int.from_bytes(data, 'big')
def hash_vote(voter_id: str, candidate: str, timestamp: float) -> int:
    data = f"{voter_id}:{candidate}:{timestamp}".encode()
    hash_bytes = hashlib.sha256(data).digest()
    return bytes_to_int(hash_bytes) % ShamirSecretSharing.PRIME