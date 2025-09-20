#!/usr/bin/env python3
"""
加密货币因子分析平台后端API
处理付费内容访问和区块链验证
"""

import os
import json
import hashlib
from datetime import datetime
from flask import Flask, request, jsonify, send_file, render_template_string
from flask_cors import CORS
from web3 import Web3
import requests
from functools import wraps
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# 配置
class Config:
    # 区块链网络配置
    NETWORKS = {
        'polygon': {
            'rpc_url': os.getenv('POLYGON_RPC_URL', 'https://polygon-rpc.com'),
            'contract_address': os.getenv('POLYGON_CONTRACT_ADDRESS', ''),
            'usdc_address': '0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174'
        },
        'arbitrum': {
            'rpc_url': os.getenv('ARBITRUM_RPC_URL', 'https://arb1.arbitrum.io/rpc'),
            'contract_address': os.getenv('ARBITRUM_CONTRACT_ADDRESS', ''),
            'usdc_address': '0xA0b86a33E6441b8c4C8C0E1234567890abcdef12'
        },
        'optimism': {
            'rpc_url': os.getenv('OPTIMISM_RPC_URL', 'https://mainnet.optimism.io'),
            'contract_address': os.getenv('OPTIMISM_CONTRACT_ADDRESS', ''),
            'usdc_address': '0x7F5c764cBc14f9669B88837ca1490cCa17c31607'
        }
    }
    
    # 合约ABI
    CONTRACT_ABI = [
        {
            "inputs": [],
            "name": "payToAccess",
            "outputs": [],
            "stateMutability": "nonpayable",
            "type": "function"
        },
        {
            "inputs": [{"internalType": "address", "name": "user", "type": "address"}],
            "name": "checkAccess",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function"
        },
        {
            "inputs": [],
            "name": "latestPortfolioHash",
            "outputs": [{"internalType": "string", "name": "", "type": "string"}],
            "stateMutability": "view",
            "type": "function"
        },
        {
            "inputs": [],
            "name": "accessFee",
            "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
            "stateMutability": "view",
            "type": "function"
        }
    ]
    
    # 文件路径配置
    SPLIT_REPORTS_DIR = '/Users/dmiwu/work/PythonProject/Openbuild/split_reports'
    ORIGINAL_REPORTS_DIR = '/Users/dmiwu/work/PythonProject/Openbuild/reports'

# 初始化Web3连接
def init_web3(network='polygon'):
    """初始化Web3连接"""
    config = Config.NETWORKS.get(network)
    if not config or not config['contract_address']:
        raise ValueError(f"网络 {network} 未配置或合约地址为空")
    
    w3 = Web3(Web3.HTTPProvider(config['rpc_url']))
    if not w3.is_connected():
        raise ConnectionError(f"无法连接到 {network} 网络")
    
    contract = w3.eth.contract(
        address=config['contract_address'],
        abi=Config.CONTRACT_ABI
    )
    
    return w3, contract, config

def verify_access(user_address, network='polygon'):
    """验证用户是否有访问权限"""
    try:
        w3, contract, config = init_web3(network)
        has_access = contract.functions.checkAccess(user_address).call()
        return has_access
    except Exception as e:
        logger.error(f"验证访问权限失败: {e}")
        return False

def calculate_file_hash(file_path):
    """计算文件SHA-256哈希值"""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def verify_file_integrity(file_path, expected_hash):
    """验证文件完整性"""
    actual_hash = calculate_file_hash(file_path)
    return actual_hash == expected_hash

# API路由

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/factors', methods=['GET'])
def get_factors():
    """获取因子列表"""
    try:
        factors = []
        
        # 扫描拆分后的报告文件
        if os.path.exists(Config.SPLIT_REPORTS_DIR):
            for filename in os.listdir(Config.SPLIT_REPORTS_DIR):
                if filename.endswith('_factor_analysis.html'):
                    # 提取因子名称
                    factor_name = filename.replace('_factor_analysis.html', '')
                    factors.append({
                        'id': factor_name,
                        'name': factor_name.replace('_', ' ').title(),
                        'description': f'{factor_name} 因子分析报告',
                        'public_content_url': f'/api/factors/{factor_name}/public',
                        'premium_content_url': f'/api/factors/{factor_name}/premium'
                    })
        
        return jsonify({
            'success': True,
            'factors': factors,
            'count': len(factors)
        })
    
    except Exception as e:
        logger.error(f"获取因子列表失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 修复后的 get_public_factor_content 函数
@app.route('/api/factors/<factor_id>/public', methods=['GET'])
def get_public_factor_content(factor_id):
    """获取公开的因子分析内容"""
    try:
        # 直接使用 factor_id 作为文件名，因为它已经是完整的文件名
        file_path = os.path.join(Config.SPLIT_REPORTS_DIR, f'{factor_id}_factor_analysis.html')
        
        # 添加调试日志
        logger.info(f"尝试访问文件: {file_path}")
        logger.info(f"文件是否存在: {os.path.exists(file_path)}")
        
        if not os.path.exists(file_path):
            logger.error(f"文件不存在: {file_path}")
            return jsonify({
                'success': False,
                'error': f'因子文件不存在: {file_path}'
            }), 404
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        logger.info(f"成功读取文件: {file_path}")
        return content, 200, {'Content-Type': 'text/html; charset=utf-8'}
    
    except Exception as e:
        logger.error(f"获取公开内容失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/factors/<factor_id>/premium', methods=['GET'])
def get_premium_factor_content(factor_id):
    """获取付费的因子分析内容"""
    try:
        # 验证用户访问权限
        user_address = request.args.get('address')
        network = request.args.get('network', 'polygon')
        
        if not user_address:
            return jsonify({
                'success': False,
                'error': '缺少用户地址参数'
            }), 400
        
        # 验证访问权限
        if not verify_access(user_address, network):
            return jsonify({
                'success': False,
                'error': '用户未付费或访问权限验证失败'
            }), 403
        
        # 获取付费内容文件
        file_path = os.path.join(Config.SPLIT_REPORTS_DIR, f'{factor_id}_latest_portfolio.html')
        
        if not os.path.exists(file_path):
            return jsonify({
                'success': False,
                'error': '付费内容文件不存在'
            }), 404
        
        # 验证文件完整性
        w3, contract, config = init_web3(network)
        expected_hash = contract.functions.latestPortfolioHash().call()
        
        if expected_hash and not verify_file_integrity(file_path, expected_hash):
            logger.warning(f"文件完整性验证失败: {file_path}")
            return jsonify({
                'success': False,
                'error': '文件完整性验证失败'
            }), 500
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return content, 200, {'Content-Type': 'text/html; charset=utf-8'}
    
    except Exception as e:
        logger.error(f"获取付费内容失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/verify-access', methods=['POST'])
def verify_user_access():
    """验证用户访问权限"""
    try:
        data = request.get_json()
        user_address = data.get('address')
        network = data.get('network', 'polygon')
        
        if not user_address:
            return jsonify({
                'success': False,
                'error': '缺少用户地址'
            }), 400
        
        has_access = verify_access(user_address, network)
        
        return jsonify({
            'success': True,
            'has_access': has_access,
            'user_address': user_address,
            'network': network,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"验证用户访问权限失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/portfolio-hash', methods=['GET'])
def get_portfolio_hash():
    """获取最新投资组合文件哈希"""
    try:
        network = request.args.get('network', 'polygon')
        w3, contract, config = init_web3(network)
        
        portfolio_hash = contract.functions.latestPortfolioHash().call()
        
        return jsonify({
            'success': True,
            'portfolio_hash': portfolio_hash,
            'network': network,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"获取投资组合哈希失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/contract-info', methods=['GET'])
def get_contract_info():
    """获取合约信息"""
    try:
        network = request.args.get('network', 'polygon')
        w3, contract, config = init_web3(network)
        
        access_fee = contract.functions.accessFee().call()
        contract_balance = w3.eth.get_balance(contract.address)
        
        return jsonify({
            'success': True,
            'contract_address': config['contract_address'],
            'access_fee': str(access_fee),
            'access_fee_usdc': str(access_fee / 10**6),  # 转换为USDC单位
            'contract_balance': str(contract_balance),
            'network': network,
            'usdc_address': config['usdc_address']
        })
    
    except Exception as e:
        logger.error(f"获取合约信息失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/update-portfolio-hash', methods=['POST'])
def update_portfolio_hash():
    """更新投资组合文件哈希 (管理员功能)"""
    try:
        data = request.get_json()
        admin_key = data.get('admin_key')
        new_hash = data.get('hash')
        network = data.get('network', 'polygon')
        
        # 简单的管理员验证 (生产环境应使用更安全的方式)
        if admin_key != os.getenv('ADMIN_KEY', 'default_admin_key'):
            return jsonify({
                'success': False,
                'error': '无效的管理员密钥'
            }), 403
        
        if not new_hash:
            return jsonify({
                'success': False,
                'error': '缺少哈希值'
            }), 400
        
        # 这里应该调用智能合约的updatePortfolioHash函数
        # 由于需要私钥签名，这里只是记录日志
        logger.info(f"管理员请求更新投资组合哈希: {new_hash} (网络: {network})")
        
        return jsonify({
            'success': True,
            'message': '哈希更新请求已记录',
            'new_hash': new_hash,
            'network': network,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"更新投资组合哈希失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取平台统计信息"""
    try:
        stats = {
            'total_factors': 0,
            'total_portfolio_files': 0,
            'last_updated': None
        }
        
        if os.path.exists(Config.SPLIT_REPORTS_DIR):
            files = os.listdir(Config.SPLIT_REPORTS_DIR)
            stats['total_factors'] = len([f for f in files if f.endswith('_factor_analysis.html')])
            stats['total_portfolio_files'] = len([f for f in files if f.endswith('_latest_portfolio.html')])
            
            if files:
                # 获取最新文件修改时间
                latest_file = max(files, key=lambda f: os.path.getmtime(os.path.join(Config.SPLIT_REPORTS_DIR, f)))
                stats['last_updated'] = datetime.fromtimestamp(
                    os.path.getmtime(os.path.join(Config.SPLIT_REPORTS_DIR, latest_file))
                ).isoformat()
        
        return jsonify({
            'success': True,
            'stats': stats,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': '接口不存在'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': '服务器内部错误'
    }), 500

if __name__ == '__main__':
    # 检查必要的环境变量
    required_env_vars = ['POLYGON_CONTRACT_ADDRESS']
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.warning(f"缺少环境变量: {missing_vars}")
        logger.warning("请设置合约地址环境变量")
    
    # 启动Flask应用
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    logger.info(f"启动API服务器，端口: {port}, 调试模式: {debug}")
    app.run(host='0.0.0.0', port=port, debug=debug)
