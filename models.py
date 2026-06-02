"""
Models for the blockchain water tank monitoring system.

Classes:
- Transaction: represents a daily reading (a blockchain transaction).
- Block: groups transactions for a month and computes a SHA-256 hash.
- Blockchain: container of blocks, supports adding transactions, verification.

Comments explain basic blockchain concepts for beginners.
"""
import hashlib
import json
import time
from typing import List, Optional


class Transaction:
    """A daily reading treated as a blockchain transaction.

    Fields:
    - date: YYYY-MM-DD
    - water_level: float percentage
    - status: LOW/NORMAL/HIGH determined from water_level
    - reason: remark string
    """

    def __init__(self, date: str, water_level: float, reason: str, status: Optional[str] = None):
        self.date = date
        self.water_level = water_level
        self.reason = reason
        self.status = status or self._determine_status()

    def _determine_status(self) -> str:
        if self.water_level < 30:
            return 'LOW'
        if self.water_level > 70:
            return 'HIGH'
        return 'NORMAL'

    def to_dict(self) -> dict:
        return {
            'date': self.date,
            'water_level': self.water_level,
            'status': self.status,
            'reason': self.reason,
        }

    @staticmethod
    def from_dict(d: dict):
        return Transaction(date=d['date'], water_level=d['water_level'], reason=d.get('reason', ''), status=d.get('status'))


class Block:
    """A block represents one month's collection of transactions.

    Fields:
    - index: block number in the chain
    - month: YYYY-MM (human readable month label)
    - timestamp: creation time (epoch)
    - transactions: list of Transaction objects
    - previous_hash: hash of previous block
    - hash: this block's hash (SHA-256)

    The block hash is calculated from index, month, timestamp, transactions and previous_hash.
    """

    def __init__(self, index: int, month: str, transactions: List[Transaction], previous_hash: str = '0'):
        self.index = index
        self.month = month
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        # Convert transactions to dicts so serialization is deterministic
        txs = [tx.to_dict() for tx in self.transactions]
        block_string = json.dumps({
            'index': self.index,
            'month': self.month,
            'timestamp': self.timestamp,
            'transactions': txs,
            'previous_hash': self.previous_hash,
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode('utf-8')).hexdigest()

    def to_dict(self) -> dict:
        return {
            'index': self.index,
            'month': self.month,
            'timestamp': self.timestamp,
            'transactions': [t.to_dict() for t in self.transactions],
            'previous_hash': self.previous_hash,
            'hash': self.hash,
        }

    @staticmethod
    def from_dict(d: dict):
        txs = [Transaction.from_dict(t) for t in d.get('transactions', [])]
        b = Block(index=d['index'], month=d['month'], transactions=txs, previous_hash=d.get('previous_hash', '0'))
        # preserve original timestamp and hash
        b.timestamp = d.get('timestamp', b.timestamp)
        b.hash = d.get('hash', b.hash)
        return b


class Blockchain:
    """Simple blockchain container.

    - create_genesis_block: creates the first block.
    - add_block: appends a block ensuring previous_hash linkage.
    - add_transaction: puts a transaction into its month block (creates block if missing).
    - verify_chain: checks hash integrity and previous_hash linkage.
    """

    def __init__(self):
        self.chain: List[Block] = []

    def create_genesis_block(self) -> Block:
        genesis = Block(index=0, month='Genesis', transactions=[], previous_hash='0')
        self.chain = [genesis]
        return genesis

    def add_block(self, block: Block):
        if not self.chain:
            self.create_genesis_block()
        block.index = len(self.chain)
        block.previous_hash = self.chain[-1].hash
        block.hash = block.calculate_hash()
        self.chain.append(block)

    def has_transaction_on_date(self, date: str) -> bool:
        return self.search_by_date(date) is not None

    def add_transaction(self, tx: Transaction):
        if self.has_transaction_on_date(tx.date):
            raise ValueError(f'A reading for date {tx.date} already exists.')

        # Group transactions by month (YYYY-MM)
        month = tx.date[:7]
        # ensure genesis exists
        if not self.chain:
            self.create_genesis_block()

        # find block for month
        for idx, blk in enumerate(self.chain[1:], start=1):
            if blk.month == month:
                blk.transactions.append(tx)
                # Recalculate hashes from this block onward
                self._recalculate_hashes_from(idx)
                return

        # month block not found -> create new block
        new_block = Block(index=len(self.chain), month=month, transactions=[tx], previous_hash=self.chain[-1].hash)
        self.chain.append(new_block)

    def _recalculate_hashes_from(self, index: int):
        # Ensure indices and hashes are consistent after a modification
        for i in range(index, len(self.chain)):
            blk = self.chain[i]
            blk.index = i
            blk.hash = blk.calculate_hash()
            if i + 1 < len(self.chain):
                self.chain[i + 1].previous_hash = blk.hash

    def verify_chain(self) -> bool:
        # Backwards-compatible simple boolean verification
        ok, _issues = self.verify_chain_detailed()
        return ok

    def verify_chain_detailed(self):
        """Verify the chain and return (is_valid, issues).

        issues is a list of dicts with keys: index, problem (description).
        """
        issues = []
        if not self.chain:
            return True, issues
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i - 1]
            recalculated = current.calculate_hash()
            if current.hash != recalculated:
                issues.append({'index': i, 'problem': 'Hash mismatch', 'expected': recalculated, 'found': current.hash})
            if current.previous_hash != prev.hash:
                issues.append({'index': i, 'problem': 'Previous hash mismatch', 'expected': prev.hash, 'found': current.previous_hash})
        return (len(issues) == 0), issues

    def repair_chain(self):
        """Recalculate hashes and previous_hash fields for the entire chain.

        This simulates an honest re-computation that restores internal consistency
        by recalculating each block's hash from its current transactions and
        fixing subsequent blocks' previous_hash accordingly.
        """
        if not self.chain:
            return
        # Ensure genesis hash is correct
        self.chain[0].hash = self.chain[0].calculate_hash()
        for i in range(1, len(self.chain)):
            blk = self.chain[i]
            blk.previous_hash = self.chain[i - 1].hash
            blk.hash = blk.calculate_hash()

    def search_by_date(self, date: str):
        # Return (Transaction, Block) or None
        for blk in self.chain:
            for tx in blk.transactions:
                if tx.date == date:
                    return tx, blk
        return None

    def display_chain(self):
        print('\nBlockchain:')
        for blk in self.chain:
            print('-------------------------------')
            print(f'Block Number: {blk.index}')
            print(f'Month: {blk.month}')
            print(f'Hash: {blk.hash}')
            print(f'Previous Hash: {blk.previous_hash}')
            print(f'Number of Transactions: {len(blk.transactions)}')

    def to_dict(self) -> dict:
        return {'chain': [b.to_dict() for b in self.chain]}

    @staticmethod
    def from_dict(d: dict):
        bc = Blockchain()
        chain = d.get('chain', [])
        bc.chain = [Block.from_dict(b) for b in chain]
        return bc

    def tamper_first_non_genesis(self) -> bool:
        # Intentionally modify an old transaction without fixing hashes
        if len(self.chain) < 2:
            return False
        # pick first non-genesis block that has transactions
        for blk in self.chain[1:]:
            if blk.transactions:
                tx = blk.transactions[0]
                # change water level to an extreme value
                tx.water_level = (tx.water_level + 50) % 100
                tx.status = tx._determine_status()
                tx.reason = tx.reason + ' (tampered)'
                # DO NOT recalculate block.hash -> tamper detectable
                return True
        return False
