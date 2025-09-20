// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "./CryptoFactorPaywall.sol";

/**
 * @title CryptoFactorPaywallDeployer
 * @dev 合约部署脚本
 */
contract CryptoFactorPaywallDeployer {
    
    event ContractDeployed(address indexed contractAddress, address indexed owner);
    
    /**
     * @dev 部署CryptoFactorPaywall合约
     * @param usdcToken USDC代币合约地址
     * @param accessFee 访问费用 (以USDC最小单位计算，例如10 USDC = 10 * 10^6)
     * @return contractAddress 部署的合约地址
     */
    function deployCryptoFactorPaywall(
        address usdcToken,
        uint256 accessFee
    ) external returns (address contractAddress) {
        CryptoFactorPaywall paywall = new CryptoFactorPaywall(usdcToken, accessFee);
        contractAddress = address(paywall);
        
        // 将所有权转移给部署者
        paywall.transferOwnership(msg.sender);
        
        emit ContractDeployed(contractAddress, msg.sender);
        
        return contractAddress;
    }
}
