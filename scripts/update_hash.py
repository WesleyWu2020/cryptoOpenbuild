#!/usr/bin/env python3
"""
投资组合哈希更新工具
用于更新智能合约中的投资组合文件哈希
"""

import os
import sys
import json
import hashlib
from web3 import Web3
from datetime import datetime

def calculate_file_hash(file_path):
    """计算文件SHA-256哈希值"""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def update_portfolio_hash(network='polygon', private_key=None):
    """更新投资组合哈希到智能合约"""
    
    # 网络配置
    networks = {
        'polygon': {
            'rpc_url': 'https://polygon-rpc.com',
            'contract_address': os.getenv('POLYGON_CONTRACT_ADDRESS'),
            'chain_id': 137
        },
        'arbitrum': {
            'rpc_url': 'https://arb1.arbitrum.io/rpc',
            'contract_address': os.getenv('ARBITRUM_CONTRACT_ADDRESS'),
            'chain_id': 42161
        },
        'optimism': {
            'rpc_url': 'https://mainnet.optimism.io',
            'contract_address': os.getenv('OPTIMISM_CONTRACT_ADDRESS'),
            'chain_id': 10
        }
    }
    
    config = networks.get(network)
    if not config or not config['contract_address']:
        print(f"错误: 网络 {network} 未配置或合约地址为空")
        return False
    
    if not private_key:
        print("错误: 需要提供私钥")
        return False
    
    try:
        # 初始化Web3
        w3 = Web3(Web3.HTTPProvider(config['rpc_url']))
        if not w3.is_connected():
            print(f"错误: 无法连接到 {network} 网络")
            return False
        
        # 合约ABI (简化版)
        contract_abi = [
            {
                "inputs": [{"internalType": "string", "name": "newHash", "type": "string"}],
                "name": "updatePortfolioHash",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            }
        ]
        
        # 创建合约实例
        contract = w3.eth.contract(
            address=config['contract_address'],
            abi=contract_abi
        )
        
        # 创建账户
        account = w3.eth.account.from_key(private_key)
        
        # 计算最新投资组合文件哈希
        portfolio_dir = '/Users/dmiwu/work/PythonProject/Openbuild/split_reports'
        portfolio_files = [f for f in os.listdir(portfolio_dir) if f.endswith('_latest_portfolio.html')]
        
        if not portfolio_files:
            print("错误: 未找到投资组合文件")
            return False
        
        # 使用最新的文件
        latest_file = max(portfolio_files, key=lambda f: os.path.getmtime(os.path.join(portfolio_dir, f)))
        file_path = os.path.join(portfolio_dir, latest_file)
        file_hash = calculate_file_hash(file_path)
        
        print(f"更新投资组合哈希:")
        print(f"  文件: {latest_file}")
        print(f"  哈希: {file_hash}")
        print(f"  网络: {network}")
        print(f"  合约: {config['contract_address']}")
        
        # 构建交易
        transaction = contract.functions.updatePortfolioHash(file_hash).build_transaction({
            'from': account.address,
            'gas': 100000,
            'gasPrice': w3.eth.gas_price,
            'nonce': w3.eth.get_transaction_count(account.address),
            'chainId': config['chain_id']
        })
        
        # 签名并发送交易
        signed_txn = w3.eth.account.sign_transaction(transaction, private_key)
        tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        print(f"交易已发送: {tx_hash.hex()}")
        print("等待交易确认...")
        
        # 等待交易确认
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if receipt.status == 1:
            print("✅ 投资组合哈希更新成功!")
            print(f"交易哈希: {tx_hash.hex()}")
            print(f"区块号: {receipt.blockNumber}")
            print(f"Gas使用: {receipt.gasUsed}")
            return True
        else:
            print("❌ 交易失败")
            return False
            
    except Exception as e:
        print(f"错误: {e}")
        return False

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python update_hash.py <network> [private_key]")
        print("网络选项: polygon, arbitrum, optimism")
        print("示例: python update_hash.py polygon")
        return
    
    network = sys.argv[1]
    private_key = sys.argv[2] if len(sys.argv) > 2 else None
    
    if network not in ['polygon', 'arbitrum', 'optimism']:
        print("错误: 不支持的网络")
        return
    
    # 如果没有提供私钥，从环境变量获取
    if not private_key:
        private_key = os.getenv('PRIVATE_KEY')
        if not private_key:
            print("错误: 请提供私钥或设置PRIVATE_KEY环境变量")
            return
    
    success = update_portfolio_hash(network, private_key)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
