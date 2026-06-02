# Water Tank Monitoring — Blockchain Demo

This project simulates a blockchain-based water tank monitoring system. Each daily water-level reading is treated as a blockchain transaction; daily transactions are grouped into monthly blocks.

Run the application:

```
python main.py
```

Features:
- Add daily reading (date, water level, reason). Status (LOW/NORMAL/HIGH) computed automatically.
- Monthly block creation: readings are grouped by month into blocks.
- Display blockchain summary (block number, month, hash, previous hash, number of transactions).
- Verify blockchain integrity (checks hashes and previous_hash linkage).
- Search by date to retrieve the reading and its block metadata.
- Demonstrate tampering: intentionally modifies an old transaction to show verification failure.

Concepts explained:

- What is a blockchain?
  A blockchain is a linked list of blocks where each block contains data (transactions) and a cryptographic hash computed from its contents and the previous block's hash. This linking makes it hard to tamper with past data because changing a block would change its hash, which would then break the chain unless all subsequent blocks are recomputed.

- How transactions are stored:
  Each daily reading is stored as a `Transaction` object with `date`, `water_level`, `status`, and `reason`. Transactions are serialized into blocks and persisted in JSON.

- How blocks are linked:
  Each `Block` has a `previous_hash` field pointing to the previous block's `hash`. The block's own `hash` is a SHA-256 digest of its index, month, timestamp, transactions and `previous_hash`.

- How hash-based integrity works:
  When verifying the chain the program recalculates each block's hash and compares it to the stored hash, and also ensures that each block's `previous_hash` matches the prior block's stored `hash`. Any modification of a transaction will change the recalculated hash and cause verification to fail.

Files of interest:
- `models.py` — `Transaction`, `Block`, `Blockchain` classes.
- `storage.py` — load/save JSON persistence.
- `sample_data.py` — generates a 12-month sample dataset the first time the app runs.
- `main.py` — menu-driven CLI.

This project is intended for learning and demonstration of blockchain integrity concepts in a simple, readable Python implementation.
