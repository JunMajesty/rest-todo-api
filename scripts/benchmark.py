"""Benchmark: upstream O(n) list scan vs fork O(1)-ish primary-key lookup.

Upstream found a task by scanning a Python list linearly. This fork uses a
SQLite primary-key lookup. Both are timed here on the same real data.

Run: python scripts/benchmark.py
"""
import os, statistics, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sqlalchemy import text

from app import create_app
from app.models import db as _db, Task

_tmp = tempfile.mkdtemp(prefix="rest-todo-bench-")
app = create_app(f"sqlite:///{os.path.join(_tmp, 'bench.db')}")
N, ROUNDS = 50000, 50

with app.app_context():
    with _db.engine.begin() as conn:
        for start in range(1, N + 1, 1000):
            conn.execute(
                Task.__table__.insert(),
                [
                    {"id": i, "title": f"task {i}", "description": "d", "done": False}
                    for i in range(start, min(start + 1000, N + 1))
                ],
            )

    def time_scan(target_id):
        # Emulate upstream: load all rows and filter in Python (O(n)).
        samples = []
        for _ in range(ROUNDS):
            t0 = time.perf_counter()
            rows = _db.session.query(Task).all()
            [r for r in rows if r.id == target_id]
            samples.append((time.perf_counter() - t0) * 1000)
        return statistics.median(samples)

    def time_pk(target_id):
        samples = []
        with _db.engine.connect() as conn:
            conn.execute(text(f"SELECT * FROM tasks WHERE id = {target_id}")).fetchone()
            for _ in range(ROUNDS):
                t0 = time.perf_counter()
                conn.execute(text(f"SELECT * FROM tasks WHERE id = {target_id}")).fetchone()
                samples.append((time.perf_counter() - t0) * 1000)
        return statistics.median(samples)

    scan = time_scan(N)
    pk = time_pk(N)

    print(f"rows in table: {N}")
    print(f"rounds per query: {ROUNDS} (median reported)")
    print(f"upstream O(n) list scan + filter : {scan:.3f} ms")
    print(f"fork primary-key SELECT           : {pk:.3f} ms")
    print(f"speedup                           : {scan / pk:.2f}x")
    print("note: local SQLite disk file; numbers are from this run only.")
