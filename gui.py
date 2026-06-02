"""
Basic Tkinter GUI for the blockchain water tank monitoring system.

Provides:
- View blocks and transactions
- Add reading
- Search by date
- Verify chain
- Demonstrate tampering
"""
import os
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from storage import load_blockchain, save_blockchain
from sample_data import generate_sample_blockchain_if_missing
from models import Transaction

DATA_FILE = os.path.join('data', 'blockchain.json')


class BlockchainGUI:
    def __init__(self, root):
        self.root = root
        root.title('Water Tank Blockchain')

        # Load or create blockchain
        self.bc = load_blockchain(DATA_FILE)
        if self.bc is None:
            self.bc = generate_sample_blockchain_if_missing(DATA_FILE)

        # Left: blocks list
        left = ttk.Frame(root)
        left.pack(side='left', fill='y', padx=8, pady=8)

        ttk.Label(left, text='Blocks').pack()
        self.blocks_list = tk.Listbox(left, width=30, height=20)
        self.blocks_list.pack(side='left', fill='y')
        self.blocks_list.bind('<<ListboxSelect>>', self.on_block_select)

        scrollbar = ttk.Scrollbar(left, orient='vertical', command=self.blocks_list.yview)
        scrollbar.pack(side='left', fill='y')
        self.blocks_list.config(yscrollcommand=scrollbar.set)

        # Right: block details and transactions
        right = ttk.Frame(root)
        right.pack(side='right', fill='both', expand=True, padx=8, pady=8)

        self.details = tk.Text(right, width=80, height=10)
        self.details.pack(fill='x')

        ttk.Label(right, text='Transactions').pack()
        self.txs_text = tk.Text(right, width=80, height=15)
        self.txs_text.pack(fill='both', expand=True)

        # Buttons
        btn_frame = ttk.Frame(root)
        btn_frame.pack(side='bottom', fill='x', padx=8, pady=8)

        ttk.Button(btn_frame, text='Add Reading', command=self.add_reading).pack(side='left')
        ttk.Button(btn_frame, text='Search By Date', command=self.search_by_date).pack(side='left')
        ttk.Button(btn_frame, text='Verify Chain', command=self.verify_chain).pack(side='left')
        ttk.Button(btn_frame, text='Tamper (demo)', command=self.tamper).pack(side='left')
        ttk.Button(btn_frame, text='Repair Chain', command=self.repair_chain).pack(side='left')
        ttk.Button(btn_frame, text='Save', command=self.save).pack(side='left')
        ttk.Button(btn_frame, text='Refresh', command=self.refresh).pack(side='left')
        ttk.Button(btn_frame, text='Exit', command=root.destroy).pack(side='right')

        self.refresh()

    def refresh(self):
        self.blocks_list.delete(0, 'end')
        for blk in self.bc.chain:
            display = f'{blk.index}: {blk.month} ({len(blk.transactions)} tx)'
            self.blocks_list.insert('end', display)
        self.details.delete('1.0', 'end')
        self.txs_text.delete('1.0', 'end')

    def on_block_select(self, _evt=None):
        sel = self.blocks_list.curselection()
        if not sel:
            return
        idx = sel[0]
        blk = self.bc.chain[idx]
        self.show_block(blk)

    def show_block(self, blk):
        self.details.delete('1.0', 'end')
        self.details.insert('end', f'Block Number: {blk.index}\n')
        self.details.insert('end', f'Month: {blk.month}\n')
        self.details.insert('end', f'Hash: {blk.hash}\n')
        self.details.insert('end', f'Previous Hash: {blk.previous_hash}\n')
        self.details.insert('end', f'Number of Transactions: {len(blk.transactions)}\n')

        self.txs_text.delete('1.0', 'end')
        for tx in blk.transactions:
            line = f"{tx.date} | {tx.water_level}% | {tx.status} | {tx.reason}\n"
            self.txs_text.insert('end', line)

    def add_reading(self):
        date = simpledialog.askstring('Date', 'Enter date (YYYY-MM-DD):', parent=self.root)
        if not date:
            return
        lvl = simpledialog.askstring('Water Level', 'Enter water level (0-100):', parent=self.root)
        if not lvl:
            return
        try:
            water_level = float(lvl)
        except ValueError:
            messagebox.showerror('Error', 'Invalid water level')
            return
        reason = simpledialog.askstring('Reason', 'Enter reason/remark:', parent=self.root) or ''
        tx = Transaction(date=date, water_level=water_level, reason=reason)
        try:
            self.bc.add_transaction(tx)
        except ValueError as exc:
            messagebox.showerror('Error', str(exc))
            return
        save_blockchain(self.bc, DATA_FILE)
        messagebox.showinfo('Saved', 'Reading added and blockchain saved.')
        self.refresh()

    def search_by_date(self):
        date = simpledialog.askstring('Search', 'Enter date (YYYY-MM-DD):', parent=self.root)
        if not date:
            return
        res = self.bc.search_by_date(date)
        if res:
            tx, blk = res
            msg = f"Date: {tx.date}\nWater Level: {tx.water_level}%\nStatus: {tx.status}\nReason: {tx.reason}\nBlock Month: {blk.month}\nBlock Hash: {blk.hash}"
            messagebox.showinfo('Record found', msg)
        else:
            messagebox.showinfo('Not found', 'Record not found')

    def verify_chain(self):
        valid, issues = self.bc.verify_chain_detailed()
        if valid:
            messagebox.showinfo('Verify', 'Blockchain Valid')
            return
        # highlight problematic blocks by selecting the first one
        indices = sorted({iss['index'] for iss in issues})
        msg_lines = [f"Block {i}: {', '.join([iss['problem'] for iss in issues if iss['index']==i])}" for i in indices]
        messagebox.showwarning('Verify', 'Blockchain Tampered:\n' + '\n'.join(msg_lines))
        # select first bad block
        first = indices[0]
        self.blocks_list.selection_clear(0, 'end')
        self.blocks_list.selection_set(first)
        self.blocks_list.see(first)
        self.show_block(self.bc.chain[first])

    def tamper(self):
        ok = self.bc.tamper_first_non_genesis()
        if ok:
            save_blockchain(self.bc, DATA_FILE)
            messagebox.showinfo('Tamper', 'Tampering done and saved. Run Verify to detect.')
            self.refresh()
        else:
            messagebox.showinfo('Tamper', 'No suitable block to tamper with.')

    def repair_chain(self):
        # Recalculate hashes and previous_hash to restore consistency
        self.bc.repair_chain()
        save_blockchain(self.bc, DATA_FILE)
        messagebox.showinfo('Repair', 'Chain repaired (hashes recalculated) and saved.')
        self.refresh()

    def save(self):
        save_blockchain(self.bc, DATA_FILE)
        messagebox.showinfo('Saved', 'Blockchain saved')


def main():
    root = tk.Tk()
    app = BlockchainGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
