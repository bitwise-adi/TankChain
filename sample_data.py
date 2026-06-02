"""
Generate a sample 12-month blockchain dataset for demonstration.
"""
from models import Blockchain, Transaction, Block
from storage import save_blockchain


REASONS = [
    'Low rainfall',
    'Heavy rainfall',
    'Motor failure',
    'Excess consumption',
    'Water supply interruption',
    'Tank overflow',
]


def generate_sample_blockchain_if_missing(filename: str) -> Blockchain:
    bc = Blockchain()
    bc.create_genesis_block()

    # Create 12 monthly blocks (2025-01 .. 2025-12) with 28 sample daily readings each
    for m in range(1, 13):
        month_label = f'2025-{m:02d}'
        transactions = []
        for day in range(1, 29):
            date = f'2025-{m:02d}-{day:02d}'
            # deterministic pseudo-random-ish level for demo purposes
            water_level = float((m * 7 + day * 3) % 101)
            reason = REASONS[(day + m) % len(REASONS)]
            tx = Transaction(date=date, water_level=water_level, reason=reason)
            transactions.append(tx)
        # create block and append
        blk = Block(index=len(bc.chain), month=month_label, transactions=transactions, previous_hash=bc.chain[-1].hash)
        bc.chain.append(blk)

    save_blockchain(bc, filename)
    return bc
