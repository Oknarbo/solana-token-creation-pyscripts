# Solana Token Creator

A simple Python script for creating SPL tokens on the Solana blockchain.

## Features

- 🪙 **Create SPL tokens** on Solana blockchain
- 🔧 **Configurable parameters** (name, symbol, supply, decimals)
- 🌐 **Multi-network support** (devnet, testnet, mainnet)
- 🔒 **Secure keypair handling**
- 📝 **Transaction logging**

## Prerequisites

- Python 3.8+
- Solana CLI tools
- RPC endpoint access
- SOL for transaction fees

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create .env file:**
   ```bash
   cp .env.example .env
   ```

3. **Configure .env:**
   ```env
   PRIVATE_KEY=your_private_key_here
   RPC_ENDPOINT=https://api.mainnet-beta.solana.com
   ```

4. **Configure Python scripts:**
   - Replace `<INSERT_YOUR_PRIVATE_KEY_HERE>` with your actual private key in all Python files
   - **NEVER commit your private key to version control!**

## Usage

### Basic Token Creation

```bash
python create_token.py
```

The script will:
1. Connect to Solana RPC
2. Create a new token mint
3. Initialize the mint with your parameters
4. Create associated token account
5. Mint initial supply
6. Disable mint and freeze authorities

### Configuration

Edit the script to modify:
- Token name and symbol
- Total supply
- Decimals
- Network (devnet/testnet/mainnet)

## Script Files

- `create_token.py` - Main token creation script
- `create_mint.py` - Mint account creation
- `create_ata.py` - Associated token account creation
- `mint_tokens.py` - Token minting
- `convert_key.py` - Key format conversion
- `create_wsol_ata.py` - wSOL ATA creation

## Network Configuration

### Devnet (Recommended for testing)
```python
RPC_ENDPOINT = "https://api.devnet.solana.com"
```

### Testnet
```python
RPC_ENDPOINT = "https://api.testnet.solana.com"
```

### Mainnet
```python
RPC_ENDPOINT = "https://api.mainnet-beta.solana.com"
```

## Security Notes

⚠️ **IMPORTANT:**
- Never commit private keys to version control
- Use .env files for sensitive data
- Test on devnet before mainnet
- Keep private keys secure

## Token Parameters

- **Name**: Human-readable token name
- **Symbol**: Token ticker symbol
- **Supply**: Total token supply
- **Decimals**: Number of decimal places
- **Mint Authority**: Can mint new tokens (disabled after creation)
- **Freeze Authority**: Can freeze accounts (disabled after creation)

## Output

The script creates:
- Token mint address
- Associated token account
- Initial token supply
- Transaction signatures

Results are saved to `token_mint.txt`:
```
Token Name: YourToken
Ticker: YTK
Mint Address: [mint_address]
```

## Troubleshooting

### Common Issues

#### "Invalid private key"
- Check private key format (base58)
- Ensure key is 88 characters long

#### "Insufficient balance"
- Add SOL to your wallet
- Check network (devnet vs mainnet)

#### "RPC connection failed"
- Check internet connection
- Verify RPC endpoint
- Try different network

#### "Transaction failed"
- Check SOL balance for fees
- Verify token parameters
- Check network congestion

## Development

### Adding Features

1. **New token types**: Modify mint initialization
2. **Custom metadata**: Add metadata program integration
3. **Batch operations**: Create multiple tokens
4. **UI integration**: Add web interface

### Code Structure

```python
# Main components:
- Keypair management
- RPC connection
- Transaction building
- Error handling
- Logging
```

## License

MIT License - feel free to use and modify.

## Support

For issues and questions:
1. Check the logs
2. Verify configuration
3. Test on devnet first
4. Check Solana documentation

---

**Made with ❤️ for the Solana ecosystem**
