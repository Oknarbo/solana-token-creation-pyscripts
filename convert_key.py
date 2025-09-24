from solders.keypair import Keypair
import base58

# Paste your Solflare Devnet private key here
solflare_key = [109,46,73,143,166,176,201,97,247,19,79,206,98,72,87,19,77,123,38,171,96,19,194,193,52,199,17,242,61,31,44,116,214,37,156,228,246,159,59,225,166,143,183,189,130,217,107,76,202,27,151,28,232,53,125,187,47,100,249,2,152,25,178,200]

# Verify array length
if len(solflare_key) != 64:
    print(f"[ERROR] Key array length is {len(solflare_key)}, expected 64 numbers.")
    exit(1)

# Convert the full 64 bytes to bytes
key_bytes = bytes(solflare_key)
# Encode to Base58
base58_key = base58.b58encode(key_bytes).decode('utf-8')
print(f"Base58 Keypair: {base58_key}")
print(f"Base58 Keypair Length: {len(base58_key)}")

# Verify the keypair
try:
    keypair = Keypair.from_bytes(bytes(solflare_key))
    print(f"Public Key: {keypair.pubkey()}")
    # Verify private key portion
    private_key_bytes = bytes(solflare_key[:32])
    private_keypair = Keypair.from_seed(private_key_bytes)
    print(f"Public Key from private key: {private_keypair.pubkey()}")
    if str(keypair.pubkey()) == str(private_keypair.pubkey()):
        print("Keypair is valid! Use this Base58 Keypair in raydium_create_pool.ts and sniper.py.")
    else:
        print("[WARNING] Public keys do not match! Keypair may be incorrect.")
except Exception as e:
    print(f"[ERROR] Invalid key: {e}")