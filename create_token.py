import asyncio
import os
import struct
import base58
from dotenv import load_dotenv
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction
from solders.message import MessageV0
from solders.instruction import Instruction, AccountMeta
from solders.system_program import create_account, CreateAccountParams

# Load configuration from .env
load_dotenv()
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
RPC_ENDPOINT = os.getenv("RPC_ENDPOINT")

# Validate .env values
if not all([PRIVATE_KEY, RPC_ENDPOINT]):
    print("[ERROR] Missing required .env values")
    exit(1)

# Validate private key
try:
    private_key_bytes = base58.b58decode(PRIVATE_KEY)
    keypair = Keypair.from_seed(private_key_bytes[:32])
    print(f"[INFO] Wallet address: {keypair.pubkey()}")
except Exception as e:
    print(f"[ERROR] Invalid private key: {e}")
    exit(1)

# SPL Token Program ID
TOKEN_PROGRAM_ID = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
SYSTEM_PROGRAM_ID = Pubkey.from_string("11111111111111111111111111111111")
RENT_SYSVAR = Pubkey.from_string("11111111111111111111111111111111")

# Connect to Solana RPC
async def connect_rpc():
    client = AsyncClient(RPC_ENDPOINT)
    if await client.is_connected():
        balance = await client.get_balance(keypair.pubkey())
        print(f"[INFO] Connected to RPC. Wallet balance: {balance.value / 1_000_000_000} SOL")
        return client
    print("[ERROR] Failed to connect to RPC")
    exit(1)

# Create SPL token
async def create_token(client, keypair):
    try:
        # Generate a new keypair for the token mint
        mint_keypair = Keypair()
        mint_pubkey = mint_keypair.pubkey()
        lamports = await client.get_minimum_balance_for_rent_exemption(82)  # Mint account size
        print(f"[INFO] Creating token mint: {mint_pubkey}")

        # Create account instruction for mint
        create_account_instruction = create_account(
            CreateAccountParams(
                from_pubkey=keypair.pubkey(),
                to_pubkey=mint_pubkey,
                lamports=lamports.value,
                space=82,  # Mint account size
                owner=TOKEN_PROGRAM_ID
            )
        )

        # Send create account transaction
        blockhash_resp = await client.get_latest_blockhash()
        blockhash = blockhash_resp.value.blockhash
        create_message = MessageV0.try_compile(
            payer=keypair.pubkey(),
            instructions=[create_account_instruction],
            address_lookup_table_accounts=[],
            recent_blockhash=blockhash
        )
        create_tx = VersionedTransaction(create_message, [keypair, mint_keypair])
        create_txid = await client.send_transaction(create_tx, opts=TxOpts(skip_preflight=True))
        print(f"[INFO] Mint account created: {create_txid.value}")

        # Initialize mint instruction (SPL Token: InitializeMint)
        initialize_mint_data = struct.pack("<B", 0) + struct.pack("<B", 9) + bytes(keypair.pubkey()) + struct.pack("<B", 0) + bytes(32)
        print(f"[DEBUG] Initialize mint data length: {len(initialize_mint_data)} bytes")
        print(f"[DEBUG] Initialize mint data (hex): {initialize_mint_data.hex()}")
        initialize_mint_instruction = Instruction(
            program_id=TOKEN_PROGRAM_ID,
            accounts=[
                AccountMeta(pubkey=mint_pubkey, is_signer=False, is_writable=True),
                AccountMeta(pubkey=RENT_SYSVAR, is_signer=False, is_writable=False),
                AccountMeta(pubkey=keypair.pubkey(), is_signer=True, is_writable=False),  # Mint authority
            ],
            data=initialize_mint_data
        )

        # Simulate the initialize mint transaction
        blockhash_resp = await client.get_latest_blockhash()
        blockhash = blockhash_resp.value.blockhash
        sim_message = MessageV0.try_compile(
            payer=keypair.pubkey(),
            instructions=[initialize_mint_instruction],
            address_lookup_table_accounts=[],
            recent_blockhash=blockhash
        )
        sim_tx = VersionedTransaction(sim_message, [keypair])
        sim_response = await client.simulate_transaction(sim_tx)
        print(f"[DEBUG] Initialize mint simulation: {sim_response.value}")

        # Create associated token account (simplified, using program-derived address)
        associated_token_address = Pubkey.from_string(
            str(Pubkey.find_program_address(
                [bytes(keypair.pubkey()), bytes(TOKEN_PROGRAM_ID), bytes(mint_pubkey)],
                TOKEN_PROGRAM_ID
            )[0])
        )
        create_ata_data = bytes([3])  # SPL Token: CreateAssociatedTokenAccount
        create_ata_instruction = Instruction(
            program_id=TOKEN_PROGRAM_ID,
            accounts=[
                AccountMeta(pubkey=keypair.pubkey(), is_signer=True, is_writable=True),
                AccountMeta(pubkey=associated_token_address, is_signer=False, is_writable=True),
                AccountMeta(pubkey=keypair.pubkey(), is_signer=False, is_writable=False),
                AccountMeta(pubkey=mint_pubkey, is_signer=False, is_writable=False),
                AccountMeta(pubkey=SYSTEM_PROGRAM_ID, is_signer=False, is_writable=False),
                AccountMeta(pubkey=TOKEN_PROGRAM_ID, is_signer=False, is_writable=False),
                AccountMeta(pubkey=RENT_SYSVAR, is_signer=False, is_writable=False),
            ],
            data=create_ata_data
        )

        # Mint tokens instruction (SPL Token: MintTo)
        total_supply = 1_000_000_000 * 10**9  # 1B with 9 decimals
        mint_to_data = bytes([7]) + total_supply.to_bytes(8, "little") + bytes([0])  # MintTo instruction
        mint_to_instruction = Instruction(
            program_id=TOKEN_PROGRAM_ID,
            accounts=[
                AccountMeta(pubkey=mint_pubkey, is_signer=False, is_writable=True),
                AccountMeta(pubkey=associated_token_address, is_signer=False, is_writable=True),
                AccountMeta(pubkey=keypair.pubkey(), is_signer=True, is_writable=False),
            ],
            data=mint_to_data
        )

        # Disable mint authority (SPL Token: SetAuthority)
        disable_mint_data = bytes([4]) + bytes([0]) + bytes([0])  # SetAuthority, MintTokens, None
        disable_mint_instruction = Instruction(
            program_id=TOKEN_PROGRAM_ID,
            accounts=[
                AccountMeta(pubkey=mint_pubkey, is_signer=False, is_writable=True),
                AccountMeta(pubkey=keypair.pubkey(), is_signer=True, is_writable=False),
            ],
            data=disable_mint_data
        )

        # Disable freeze authority (SPL Token: SetAuthority)
        disable_freeze_data = bytes([4]) + bytes([1]) + bytes([0])  # SetAuthority, FreezeAccount, None
        disable_freeze_instruction = Instruction(
            program_id=TOKEN_PROGRAM_ID,
            accounts=[
                AccountMeta(pubkey=mint_pubkey, is_signer=False, is_writable=True),
                AccountMeta(pubkey=keypair.pubkey(), is_signer=True, is_writable=False),
            ],
            data=disable_freeze_data
        )

        # Build second transaction for initialization and minting
        blockhash_resp = await client.get_latest_blockhash()
        blockhash = blockhash_resp.value.blockhash
        init_message = MessageV0.try_compile(
            payer=keypair.pubkey(),
            instructions=[
                initialize_mint_instruction,
                create_ata_instruction,
                mint_to_instruction,
                disable_mint_instruction,
                disable_freeze_instruction
            ],
            address_lookup_table_accounts=[],
            recent_blockhash=blockhash
        )
        init_tx = VersionedTransaction(init_message, [keypair])
        init_txid = await client.send_transaction(init_tx, opts=TxOpts(skip_preflight=True))
        print(f"[INFO] Token created: {init_txid.value}")
        print(f"[INFO] Token mint address: {mint_pubkey}")
        return mint_pubkey
    except Exception as e:
        print(f"[ERROR] Token creation error: {e}")
        return None

# Main function
async def main():
    client = await connect_rpc()
    try:
        mint_pubkey = await create_token(client, keypair)
        if mint_pubkey:
            print(f"[INFO] Success! DebtCrusher token created. Mint: {mint_pubkey}")
            # Save mint address to a file
            with open("token_mint.txt", "w") as f:
                f.write(f"Token Name: DebtCrusher\nTicker: DCRSH\nMint Address: {mint_pubkey}")
    except Exception as e:
        print(f"[ERROR] Main error: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())