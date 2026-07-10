import cProfile
import pstats
import hashlib

def encrypt_password(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 100000
    ).hex()

def run_all():
    for i in range(100):
        encrypt_password(f"password_{i}", b'\x00' * 8)

profiler = cProfile.Profile()
profiler.enable()
run_all()
profiler.disable()

stats = pstats.Stats(profiler)
stats.sort_stats('cumtime')
stats.print_stats(10)
