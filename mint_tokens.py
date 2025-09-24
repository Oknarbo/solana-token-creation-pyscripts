from solana.rpc.api import Client
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from spl.token.client import Token
from spl.token.constants import TOKEN_PROGRAM_ID
from solana.rpc.types import TxOpts

client = Client("https://api.devnet.solana.com")
wallet = Keypair.from_base58_string("<INSERT_YOUR_PRIVATE_KEY_HERE>")
mint = Pubkey.from_string("88iutCadLiCm2NSEJBj8xXszwyA97AyrD5frdznNdoWN")
token_client = Token(client, mint, TOKEN_PROGRAM_ID, wallet)
ata = Pubkey.from_string("Fiz5jFrD3QcKWQSUMwitraFzp1QvnP3otScamCmYexLB")
tx_id = token_client.mint_to(
    dest=ata,
    mint_authority=wallet.pubkey(),
    amount=1000000000000000,
    opts=TxOpts(skip_confirmation=False)
).value
print(f"[INFO] Minted tokens to ATA: {ata}")
print(f"[INFO] Mint tx: {tx_id}")