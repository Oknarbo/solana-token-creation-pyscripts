from solana.rpc.api import Client
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import Transaction
from solders.message import Message
from solders.system_program import TransferParams, transfer
from spl.token.client import Token
from spl.token.constants import TOKEN_PROGRAM_ID
from solana.rpc.types import TxOpts

client = Client("https://api.devnet.solana.com")
wallet = Keypair.from_base58_string("<INSERT_YOUR_PRIVATE_KEY_HERE>")
token_program = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")

# Generate new mint keypair
mint = Keypair()

# Fund mint account with rent-exempt lamports
blockhash_resp = client.get_latest_blockhash()
recent_blockhash = blockhash_resp.value.blockhash
fund_instruction = transfer(TransferParams(
    from_pubkey=wallet.pubkey(),
    to_pubkey=mint.pubkey(),
    lamports=client.get_minimum_balance_for_rent_exemption(82).value
))
message = Message([fund_instruction], wallet.pubkey())
tx = Transaction([wallet], message, recent_blockhash)
tx_id = client.send_transaction(tx, opts=TxOpts(skip_confirmation=False)).value
print(f"[INFO] Funded mint account: {mint.pubkey()}")
print(f"[INFO] Funding tx ID: {tx_id}")

# Create mint
token_client = Token.create_mint(
    conn=client,
    payer=wallet,
    mint_authority=wallet.pubkey(),
    decimals=6,
    program_id=token_program,
    freeze_authority=wallet.pubkey()
)
mint_pubkey = token_client.pubkey
print(f"[INFO] Mint created: {mint_pubkey}")
print(f"[INFO] Mint transaction ID: {client.get_signatures_for_address(mint_pubkey).value[0].signature}")

# Create ATA
token_client = Token(client, mint_pubkey, TOKEN_PROGRAM_ID, wallet)
ata = token_client.create_associated_token_account(wallet.pubkey())
print(f"[INFO] ATA created: {ata}")
print(f"[INFO] ATA transaction ID: {client.get_signatures_for_address(ata).value[0].signature}")