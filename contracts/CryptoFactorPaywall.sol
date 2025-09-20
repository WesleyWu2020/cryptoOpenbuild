// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title CryptoFactorPaywall
 * @dev 加密货币因子分析付费访问智能合约
 * @author OpenBuild Team
 */
contract CryptoFactorPaywall is ReentrancyGuard, Ownable {
    
    // USDC代币合约地址 (Polygon网络)
    IERC20 public immutable usdcToken;
    
    // 访问费用 (以USDC为单位，例如10 USDC = 10 * 10^6)
    uint256 public accessFee;
    
    // 用户访问状态映射
    mapping(address => bool) public hasAccess;
    
    // 用户支付记录
    mapping(address => uint256) public paymentTimestamp;
    
    // 最新投资组合文件哈希
    string public latestPortfolioHash;
    
    // 投资组合更新记录
    mapping(string => uint256) public portfolioUpdateTimestamp;
    
    // 事件定义
    event AccessPurchased(address indexed user, uint256 amount, uint256 timestamp);
    event PortfolioHashUpdated(string indexed newHash, uint256 timestamp);
    event AccessFeeUpdated(uint256 newFee);
    
    // 错误定义
    error InsufficientUSDCBalance();
    error TransferFailed();
    error AlreadyHasAccess();
    error InvalidHash();
    
    /**
     * @dev 构造函数
     * @param _usdcToken USDC代币合约地址
     * @param _accessFee 访问费用 (以USDC最小单位计算)
     */
    constructor(address _usdcToken, uint256 _accessFee) {
        usdcToken = IERC20(_usdcToken);
        accessFee = _accessFee;
    }
    
    /**
     * @dev 用户支付费用获取访问权限
     */
    function payToAccess() external nonReentrant {
        address user = msg.sender;
        
        // 检查用户是否已经有访问权限
        if (hasAccess[user]) {
            revert AlreadyHasAccess();
        }
        
        // 检查用户USDC余额
        uint256 userBalance = usdcToken.balanceOf(user);
        if (userBalance < accessFee) {
            revert InsufficientUSDCBalance();
        }
        
        // 从用户账户转移USDC到合约
        bool success = usdcToken.transferFrom(user, address(this), accessFee);
        if (!success) {
            revert TransferFailed();
        }
        
        // 更新用户访问状态
        hasAccess[user] = true;
        paymentTimestamp[user] = block.timestamp;
        
        emit AccessPurchased(user, accessFee, block.timestamp);
    }
    
    /**
     * @dev 检查用户是否有访问权限
     * @param user 用户地址
     * @return 是否有访问权限
     */
    function checkAccess(address user) external view returns (bool) {
        return hasAccess[user];
    }
    
    /**
     * @dev 更新最新投资组合文件哈希 (仅合约所有者可调用)
     * @param newHash 新的文件哈希值
     */
    function updatePortfolioHash(string memory newHash) external onlyOwner {
        if (bytes(newHash).length == 0) {
            revert InvalidHash();
        }
        
        latestPortfolioHash = newHash;
        portfolioUpdateTimestamp[newHash] = block.timestamp;
        
        emit PortfolioHashUpdated(newHash, block.timestamp);
    }
    
    /**
     * @dev 更新访问费用 (仅合约所有者可调用)
     * @param newFee 新的访问费用
     */
    function updateAccessFee(uint256 newFee) external onlyOwner {
        accessFee = newFee;
        emit AccessFeeUpdated(newFee);
    }
    
    /**
     * @dev 提取合约中的USDC (仅合约所有者可调用)
     * @param amount 提取数量
     */
    function withdrawUSDC(uint256 amount) external onlyOwner {
        uint256 contractBalance = usdcToken.balanceOf(address(this));
        require(contractBalance >= amount, "Insufficient contract balance");
        
        bool success = usdcToken.transfer(owner(), amount);
        require(success, "Transfer failed");
    }
    
    /**
     * @dev 获取合约USDC余额
     * @return 合约USDC余额
     */
    function getContractBalance() external view returns (uint256) {
        return usdcToken.balanceOf(address(this));
    }
    
    /**
     * @dev 获取用户支付信息
     * @param user 用户地址
     * @return hasAccessStatus 是否有访问权限
     * @return paidTimestamp 支付时间戳
     * @return paidAmount 支付金额
     */
    function getUserPaymentInfo(address user) external view returns (
        bool hasAccessStatus,
        uint256 paidTimestamp,
        uint256 paidAmount
    ) {
        hasAccessStatus = hasAccess[user];
        paidTimestamp = paymentTimestamp[user];
        paidAmount = hasAccessStatus ? accessFee : 0;
    }
    
    /**
     * @dev 获取投资组合哈希信息
     * @return currentHash 当前哈希
     * @return updateTime 更新时间戳
     */
    function getPortfolioInfo() external view returns (
        string memory currentHash,
        uint256 updateTime
    ) {
        currentHash = latestPortfolioHash;
        updateTime = portfolioUpdateTimestamp[latestPortfolioHash];
    }
}
