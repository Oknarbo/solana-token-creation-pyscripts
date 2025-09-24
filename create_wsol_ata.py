from solana.rpc.api import Client
from solders.pubkey import Pubkey
from solders.keypair import Keypair
from solders.transaction import VersionedTransaction
from solders.message import MessageV0
from solders.system_program import TransferParams, transfer
from spl.token.instructions import create_associated_token_account, get_associated_token_address
from spl.token.constants import TOKEN_PROGRAM_ID
import base58
from solders.instruction import Instruction, AccountMeta

# Initialize client
client = Client("https://api.devnet.solana.com")

# Load wallet
private_key = base58.b58decode("<INSERT_YOUR_PRIVATE_KEY_HERE>")
if len(private_key) != 64:
    raise Exception(f"Invalid key length: {len(private_key)} bytes, expected 64")
payer = Keypair.from_bytes(private_key)
print(f"[INFO] Wallet address: {payer.pubkey()}")

# WSOL mint
wsol_mint = Pubkey.from_string("So11111111111111111111111111111111111111112")

# Get WSOL ATA
wsol_ata = get_associated_token_address(payer.pubkey(), wsol_mint)
print(f"[INFO] WSOL ATA: {wsol_ata}")

# Check if ATA exists
try:
    account_info = client.get_account_info(wsol_ata).value
    if account_info:
        print("[INFO] WSOL ATA already exists")
        # Check WSOL balance
        balance = client.get_token_account_balance(wsol_ata).value
        print(f"[INFO] Current WSOL balance: {balance.ui_amount_string} WSOL")
        if balance.ui_amount >= 0.01:
            print("[INFO] WSOL ATA already funded with sufficient balance")
            exit(0)
    else:
        # Get recent blockhash
        blockhash = client.get_latest_blockhash().value.blockhash

        # Create WSOL ATA
        ata_instruction = create_associated_token_account(payer.pubkey(), payer.pubkey(), wsol_mint)
        message = MessageV0.try_compile(
            payer.pubkey(),
            [ata_instruction],
            [],
            blockhash
        )
        tx = VersionedTransaction(message, [payer])
        tx_id = client.send_transaction(tx).value
        print(f"[INFO] WSOL ATA creation tx: {tx_id}")
        client.confirm_transaction(tx_id)
        print("[INFO] WSOL ATA created")

    # Wrap 0.01 SOL into WSOL
    amount = int(0.01 * 1_000_000_000)  # 0.01 SOL in lamports
    blockhash = client.get_latest_blockhash().value.blockhash

    # Transfer SOL to WSOL ATA
    transfer_instruction = transfer(TransferParams(
        from_pubkey=payer.pubkey(),
        to_pubkey=wsol_ata,
        lamports=amount
    ))

    # Manual SyncNative instruction
    sync_native_instruction = Instruction(
        program_id=TOKEN_PROGRAM_ID,
        accounts=[AccountMeta(pubkey=wsol_ata, is_signer=False, is_writable=True)],
        data=bytes([17])  # SyncNative instruction is opcode 17
    )

    # Combine instructions
    message = MessageV0.try_compile(
        payer.pubkey(),
        [transfer_instruction, sync_native_instruction],
        [],
        blockhash
    )
    tx = VersionedTransaction(message, [payer])
    tx_id = client.send_transaction(tx).value
    print(f"[INFO] Wrapped 0.01 SOL to WSOL, tx: {tx_id}")
    client.confirm_transaction(tx_id)
    balance = client.get_token_account_balance(wsol_ata).value
    print(f"[INFO] WSOL ATA funded with {balance.ui_amount_string} WSOL")
except Exception as e:
    print(f"[ERROR] Failed to create or fund WSOL ATA: {e}")