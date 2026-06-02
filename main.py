from models import Blockchain, Transaction
from storage import load_blockchain, save_blockchain
from sample_data import generate_sample_blockchain_if_missing
import os

DATA_FILE = os.path.join('data', 'blockchain.json')


def print_menu():
    print('\nWater Tank Monitoring - Blockchain')
    print('1. Add Reading')
    print('2. Display Blockchain')
    print('3. Search By Date')
    print('4. Verify Blockchain')
    print('5. Demonstrate Tampering')
    print('6. Exit')
    print('7. Launch GUI')


def add_reading_menu(bc: Blockchain):
    date = input('Enter date (YYYY-MM-DD): ').strip()
    lvl = input('Enter water level percentage (0-100): ').strip()
    reason = input('Enter reason/remark: ').strip()
    try:
        water_level = float(lvl)
    except ValueError:
        print('Invalid water level')
        return
    tx = Transaction(date=date, water_level=water_level, reason=reason)
    try:
        bc.add_transaction(tx)
    except ValueError as exc:
        print(exc)
        return
    save_blockchain(bc, DATA_FILE)
    print('Reading added and blockchain saved.')


def display_chain_menu(bc: Blockchain):
    bc.display_chain()


def search_menu(bc: Blockchain):
    date = input('Enter date to search (YYYY-MM-DD): ').strip()
    res = bc.search_by_date(date)
    if res:
        tx, block = res
        print('\nRecord found:')
        print(f'Date: {tx.date}')
        print(f'Water Level: {tx.water_level}%')
        print(f'Status: {tx.status}')
        print(f'Reason: {tx.reason}')
        print(f'Block Month: {block.month}')
        print(f'Block Hash: {block.hash}')
    else:
        print('Record not found')


def verify_menu(bc: Blockchain):
    valid = bc.verify_chain()
    print('Blockchain Valid' if valid else 'Blockchain Tampered')


def tamper_menu(bc: Blockchain):
    print('Tampering: modifying an old transaction (if present).')
    success = bc.tamper_first_non_genesis()
    if success:
        save_blockchain(bc, DATA_FILE)
        print('Tampering done. Run Verify to see detection.')
    else:
        print('No suitable block to tamper with.')


def main():
    os.makedirs('data', exist_ok=True)
    # Load or create sample blockchain
    if not os.path.exists(DATA_FILE):
        print('No existing blockchain found. Generating sample 12-month dataset...')
        bc = generate_sample_blockchain_if_missing(DATA_FILE)
    else:
        bc = load_blockchain(DATA_FILE)
        if bc is None:
            print('Failed to load blockchain. Generating sample dataset...')
            bc = generate_sample_blockchain_if_missing(DATA_FILE)

    while True:
        print_menu()
        choice = input('Choose an option: ').strip()
        if choice == '1':
            add_reading_menu(bc)
        elif choice == '2':
            display_chain_menu(bc)
        elif choice == '3':
            search_menu(bc)
        elif choice == '4':
            verify_menu(bc)
        elif choice == '5':
            tamper_menu(bc)
        elif choice == '6':
            print('Exiting.')
            break
        elif choice == '7':
            try:
                from gui import main as run_gui
                print('Launching GUI...')
                run_gui()
            except Exception as e:
                print('Failed to launch GUI:', e)
        else:
            print('Invalid choice')


if __name__ == '__main__':
    main()
