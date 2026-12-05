"""Generate a synthetic, reproducible cinema sales database (SQLite).

Everything here is fictional: outlets, movies, cashiers and numbers are invented.
A handful of data-quality problems are injected on purpose, with known counts,
so the reconciliation queries (sql/reconciliation.sql) and the tests have
something real to find.
"""
import random
import sqlite3
import datetime as dt
from pathlib import Path

SEED = 42
DB = Path(__file__).resolve().parent.parent / "data" / "cinema.db"
OUTLETS = ["Outlet A", "Outlet B", "Outlet C"]
STUDIOS = {"S1": 120, "S2": 90, "S3": 60}  # capacity per studio
SLOTS = ["10:30", "13:00", "15:30", "18:00", "20:30"]
SLOT_DEMAND = {"10:30": 0.28, "13:00": 0.38, "15:30": 0.42, "18:00": 0.62, "20:30": 0.74}
MOVIES = {  # title: popularity weight
    "Night Train to Bandung": 1.5, "The Last Monsoon": 1.3, "Pixel Pirates": 1.2, "Kopi & Cinta": 1.1,
    "Iron Orchid": 1.0, "Midnight Ledger": 0.9, "Garuda Run": 0.9, "Little Lantern": 0.8,
    "Salt Road": 0.7, "Echoes of Merapi": 0.6, "Backstage": 0.55, "Paper Moons": 0.5,
}
START = dt.date(2026, 1, 5)  # a Monday
DAYS = 42
INJECT = {"orphan_sales": 37, "negative_paid": 12, "reused_vouchers": 9, "oversold_shows": 5}


def build(path=DB, seed=SEED):
    rnd = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    db = sqlite3.connect(path)
    db.executescript(
        """
        CREATE TABLE shows(show_id INTEGER PRIMARY KEY, outlet TEXT, studio TEXT, movie TEXT, show_date TEXT, show_time TEXT, capacity INTEGER);
        CREATE TABLE sessions(session_id INTEGER PRIMARY KEY, outlet TEXT, cashier TEXT, session_date TEXT, shift TEXT);
        CREATE TABLE sales(sale_id INTEGER PRIMARY KEY, show_id INTEGER, session_id INTEGER, sold_at TEXT, seats INTEGER,
                           gross INTEGER, voucher_paid INTEGER, promo_paid INTEGER, paid_amount INTEGER, payment_method TEXT);
        CREATE TABLE sale_vouchers(sale_id INTEGER, code TEXT);
        """
    )
    sid = sale_id = show_id = 0
    sessions = {}
    sales, shows, vouchers = [], [], []
    voucher_n = 0
    for d in range(DAYS):
        day = START + dt.timedelta(days=d)
        weekend = day.weekday() >= 5
        price = 55000 if weekend else 45000
        for outlet in OUTLETS:
            for shift, cashier in (("morning", f"{outlet[-1]}-cashier-1"), ("evening", f"{outlet[-1]}-cashier-2")):
                sid += 1
                sessions[(outlet, day, shift)] = sid
                db.execute("INSERT INTO sessions VALUES (?,?,?,?,?)", (sid, outlet, cashier, day.isoformat(), shift))
            for studio, cap in STUDIOS.items():
                for slot in SLOTS:
                    show_id += 1
                    movie = rnd.choices(list(MOVIES), weights=list(MOVIES.values()))[0]
                    shows.append((show_id, outlet, studio, movie, day.isoformat(), slot, cap))
                    target = cap * SLOT_DEMAND[slot] * MOVIES[movie] * (1.35 if weekend else 1.0) * rnd.uniform(0.7, 1.25)
                    target = min(cap, int(target))
                    sold = 0
                    while sold < target:
                        seats = min(rnd.choice([1, 1, 2, 2, 2, 3, 4]), target - sold)
                        sold += seats
                        sale_id += 1
                        hh = int(slot[:2])
                        shift = "morning" if hh < 15 else "evening"
                        gross = seats * price
                        voucher = promo = 0
                        method = rnd.choices(["cash", "qris", "card"], weights=[30, 45, 25])[0]
                        if rnd.random() < 0.10:  # voucher split payment
                            value = rnd.choice([20000, 30000, 45000])
                            voucher = min(value, gross)
                            voucher_n += 1
                            vouchers.append((sale_id, f"V-{voucher_n:05d}"))
                        elif day.weekday() == 1 and rnd.random() < 0.35:  # Tuesday promo
                            promo = round(gross * 0.10)
                        paid = gross - voucher - promo
                        minutes = rnd.randint(0, 40)
                        sold_at = dt.datetime.combine(day, dt.time(max(hh - 1, 9), 0)) + dt.timedelta(minutes=minutes)
                        sales.append([sale_id, show_id, sessions[(outlet, day, shift)], sold_at.isoformat(sep=" "),
                                      seats, gross, voucher, promo, paid, method])
    # ---- inject known data-quality problems --------------------------------
    for i in rnd.sample(range(len(sales)), INJECT["orphan_sales"]):
        sales[i][2] = None  # a sale that is not tied to any cashier session
    pool = [i for i, s in enumerate(sales) if s[2] is not None and s[6] == 0 and s[7] == 0 and s[4] == 1]
    for i in rnd.sample(pool, INJECT["negative_paid"]):
        sales[i][6] = 80000  # an 80,000 voucher on one ticket: paid_amount goes negative
        sales[i][8] = sales[i][5] - 80000
        voucher_n += 1
        vouchers.append((sales[i][0], f"V-{voucher_n:05d}"))
    for code in rnd.sample([c for _, c in vouchers[:200]], INJECT["reused_vouchers"]):
        owner = next(sale for sale, c in vouchers if c == code)
        other = rnd.choice([s for s in sales if s[0] != owner])[0]
        vouchers.append((other, code))  # the same code on another sale
    extra = []
    with_sales = {s[1] for s in sales if s[2] is not None}
    for sh in rnd.sample([x for x in shows if x[0] in with_sales], INJECT["oversold_shows"]):
        sale_id += 1
        s = rnd.choice([s for s in sales if s[1] == sh[0] and s[2] is not None])
        extra.append([sale_id, sh[0], s[2], s[3], sh[6], sh[6] * 45000, 0, 0, sh[6] * 45000, "cash"])  # a full house on top
    sales += extra
    db.executemany("INSERT INTO shows VALUES (?,?,?,?,?,?,?)", shows)
    db.executemany("INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?,?)", sales)
    db.executemany("INSERT INTO sale_vouchers VALUES (?,?)", vouchers)
    db.commit()
    return db


if __name__ == "__main__":
    db = build()
    n = db.execute("SELECT COUNT(*), SUM(seats) FROM sales").fetchone()
    print(f"Built {DB.name}: {db.execute('SELECT COUNT(*) FROM shows').fetchone()[0]} shows, {n[0]} sales, {n[1]} tickets")
