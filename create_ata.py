from solana.rpc.api import Client
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import Transaction
from solders.message import Message
from spl.token.instructions import create_associated_token_account

client = Client("https://api.devnet.solana.com")
wallet = Keypair.from_base58_string("<INSERT_YOUR_PRIVATE_KEY_HERE>")
mint = Pubkey.from_string("HJ5GD32SLKnDyQEShAEGn2Y4yrta5ZPuEkzpUhAX7DNT")
token_program = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
ata = Pubkey.find_program_address(
    [bytes(wallet.pubkey()), bytes(token_program), bytes(mint)],
    token_program
)[0]
# Fetch recent blockhash
blockhash_resp = client.get_latest_blockhash()
recent_blockhash = blockhash_resp.value.blockhash
# Create transaction
instruction = create_associated_token_account(wallet.pubkey(), wallet.pubkey(), mint)
message = Message([instruction], wallet.pubkey())
tx = Transaction([wallet], message, recent_blockhash)
tx_id = client.send_transaction(tx).value
print(f"[INFO] ATA created: {ata}")
print(f"[INFO] Transaction ID: {tx_id}")