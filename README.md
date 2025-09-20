# Crypto量化截面策略-链上交易平台

基于区块链的加密货币量化因子分析平台，支持Web3钱包支付和内容访问控制。

## 🚀 功能特性

- **智能合约付费**: 使用USDC、Monad代币支付访问费用
- **多链支持**: 支持Monad、Polygon、Arbitrum、Optimism等网络
- **内容完整性**: 通过区块链哈希验证确保内容不被篡改
- **Web3集成**: 支持MetaMask等主流钱包
- **响应式设计**: 现代化的用户界面

## 📁 项目结构

```
Openbuild/
├── contracts/                 # 智能合约
│   ├── CryptoFactorPaywall.sol
│   └── CryptoFactorPaywallDeployer.sol
├── frontend/                  # 前端界面
│   └── index.html
├── backend/                   # 后端API
│   ├── app.py
│   ├── requirements.txt
│   └── env.example
├── scripts/                   # 部署和管理脚本
│   ├── deploy.js
│   └── update_hash.py
├── split_reports/             # 拆分后的HTML报告
├── package.json              # Node.js依赖
├── hardhat.config.js         # Hardhat配置
└── README.md                 # 项目说明
```

## 🛠️ 安装和部署

### 1. 环境准备

```bash
# 安装Node.js依赖
npm install

# 安装Python依赖
cd backend
pip install -r requirements.txt
```

### 2. 智能合约部署

#### 配置环境变量
```bash
# 创建.env文件
cp backend/env.example backend/.env

# 编辑.env文件，填入以下信息：
POLYGON_CONTRACT_ADDRESS=your_contract_address
ARBITRUM_CONTRACT_ADDRESS=your_contract_address
OPTIMISM_CONTRACT_ADDRESS=your_contract_address
PRIVATE_KEY=your_private_key
```

#### 部署合约
```bash
# 部署到Polygon网络
npm run deploy:polygon

# 部署到Arbitrum网络
npm run deploy:arbitrum

# 部署到Optimism网络
npm run deploy:optimism
```

### 3. 后端API部署

```bash
cd backend

# 开发模式运行
python app.py

# 生产模式运行
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 4. 前端部署

将`frontend/index.html`部署到Web服务器，并更新合约地址配置。

## 🔧 配置说明

### 智能合约配置

在`frontend/index.html`中更新合约地址：

```javascript
const CONTRACT_CONFIG = {
    polygon: {
        address: "0x...", // 部署后的合约地址
        usdcAddress: "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
        accessFee: "10000000" // 10 USDC
    }
};
```

### 后端API配置

在`backend/.env`中配置：

```bash
# 区块链网络配置
POLYGON_RPC_URL=https://polygon-rpc.com
POLYGON_CONTRACT_ADDRESS=0x...

# 管理员配置
ADMIN_KEY=your_secure_admin_key
```

## 📊 使用流程

### 1. 内容准备

```bash
# 拆分HTML报告
python html_splitter.py
```

这将生成：
- `*_factor_analysis.html`: 公开的因子分析内容
- `*_latest_portfolio.html`: 付费的投资组合内容

### 2. 更新投资组合哈希

```bash
# 更新Polygon网络的投资组合哈希
python scripts/update_hash.py polygon

# 更新Arbitrum网络的投资组合哈希
python scripts/update_hash.py arbitrum
```

### 3. 用户访问流程

1. **连接钱包**: 用户连接MetaMask钱包
2. **检查权限**: 系统检查用户是否已付费
3. **支付费用**: 未付费用户支付10 USDC获取访问权限
4. **访问内容**: 付费用户可查看完整的投资组合信息

## 🔐 安全特性

### 智能合约安全
- **重入攻击防护**: 使用OpenZeppelin的ReentrancyGuard
- **访问控制**: 只有合约所有者可更新投资组合哈希
- **费用管理**: 支持动态调整访问费用

### 内容完整性
- **哈希验证**: 每次访问都验证文件哈希
- **区块链记录**: 投资组合哈希记录在区块链上
- **不可篡改**: 确保内容不被恶意修改

## 📱 API接口

### 公开接口

```bash
# 健康检查
GET /api/health

# 获取因子列表
GET /api/factors

# 获取公开内容
GET /api/factors/{factor_id}/public

# 获取合约信息
GET /api/contract-info?network=polygon
```

### 付费接口

```bash
# 验证访问权限
POST /api/verify-access
{
    "address": "0x...",
    "network": "polygon"
}

# 获取付费内容
GET /api/factors/{factor_id}/premium?address=0x...&network=polygon
```

### 管理接口

```bash
# 更新投资组合哈希
POST /api/update-portfolio-hash
{
    "admin_key": "your_admin_key",
    "hash": "new_hash_value",
    "network": "polygon"
}
```

## 🧪 测试

### 智能合约测试

```bash
# 运行测试
npm test

# 编译合约
npm run compile
```

### API测试

```bash
# 测试健康检查
curl http://localhost:5000/api/health

# 测试因子列表
curl http://localhost:5000/api/factors
```

## 🚀 部署到生产环境

### 1. 服务器部署

```bash
# 使用Docker部署
docker build -t crypto-factor-platform .
docker run -p 5000:5000 crypto-factor-platform

# 使用PM2部署
pm2 start backend/app.py --name crypto-factor-api
```

### 2. 域名和SSL

```bash
# 配置Nginx反向代理
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. 监控和日志

```bash
# 配置日志轮转
logrotate /var/log/crypto-factor-platform.log

# 监控服务状态
systemctl status crypto-factor-platform
```

## 🔧 故障排除

### 常见问题

1. **钱包连接失败**
   - 检查MetaMask是否安装
   - 确认网络配置正确

2. **支付失败**
   - 检查USDC余额
   - 确认授权额度足够

3. **内容加载失败**
   - 检查文件路径配置
   - 验证文件哈希

### 日志查看

```bash
# 查看API日志
tail -f /var/log/crypto-factor-platform.log

# 查看合约事件
# 使用区块链浏览器查看交易详情
```

## 📈 性能优化

### 前端优化
- 使用CDN加速静态资源
- 实现内容缓存
- 优化图片和字体加载

### 后端优化
- 使用Redis缓存
- 数据库连接池
- 负载均衡

### 区块链优化
- 使用Layer 2网络降低Gas费用
- 批量处理交易
- 优化合约Gas消耗

## 🤝 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 发起Pull Request

## 📄 许可证

MIT License

## 📞 支持

如有问题，请通过以下方式联系：
- 邮箱: support@openbuild.com
- GitHub Issues: [项目Issues页面]

---

**注意**: 这是一个演示项目，生产环境使用前请进行充分的安全审计和测试。
# cryptoOpenbuild
