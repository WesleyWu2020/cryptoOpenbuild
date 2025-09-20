const { ethers } = require("hardhat");

async function main() {
  console.log("开始部署CryptoFactorPaywall合约...");
  
  // 网络配置
  const networkConfig = {
    polygon: {
      usdcToken: "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", // Polygon USDC
      accessFee: ethers.utils.parseUnits("10", 6) // 10 USDC
    },
    arbitrum: {
      usdcToken: "0xA0b86a33E6441b8c4C8C0E1234567890abcdef12", // Arbitrum USDC (需要更新实际地址)
      accessFee: ethers.utils.parseUnits("10", 6) // 10 USDC
    },
    optimism: {
      usdcToken: "0x7F5c764cBc14f9669B88837ca1490cCa17c31607", // Optimism USDC
      accessFee: ethers.utils.parseUnits("10", 6) // 10 USDC
    }
  };
  
  const networkName = hre.network.name;
  console.log(`部署到网络: ${networkName}`);
  
  if (!networkConfig[networkName]) {
    throw new Error(`不支持的网络: ${networkName}`);
  }
  
  const config = networkConfig[networkName];
  
  // 获取部署者账户
  const [deployer] = await ethers.getSigners();
  console.log("部署者地址:", deployer.address);
  console.log("部署者余额:", ethers.utils.formatEther(await deployer.getBalance()), "ETH");
  
  // 部署合约
  const CryptoFactorPaywall = await ethers.getContractFactory("CryptoFactorPaywall");
  const paywall = await CryptoFactorPaywall.deploy(
    config.usdcToken,
    config.accessFee
  );
  
  await paywall.deployed();
  
  console.log("CryptoFactorPaywall合约已部署到:", paywall.address);
  console.log("USDC代币地址:", config.usdcToken);
  console.log("访问费用:", ethers.utils.formatUnits(config.accessFee, 6), "USDC");
  
  // 验证合约部署
  console.log("\n验证合约部署...");
  const contractBalance = await paywall.getContractBalance();
  console.log("合约USDC余额:", ethers.utils.formatUnits(contractBalance, 6), "USDC");
  
  const currentFee = await paywall.accessFee();
  console.log("当前访问费用:", ethers.utils.formatUnits(currentFee, 6), "USDC");
  
  // 保存部署信息
  const deploymentInfo = {
    network: networkName,
    contractAddress: paywall.address,
    usdcToken: config.usdcToken,
    accessFee: config.accessFee.toString(),
    deployer: deployer.address,
    deploymentTime: new Date().toISOString(),
    blockNumber: await ethers.provider.getBlockNumber()
  };
  
  const fs = require('fs');
  const path = require('path');
  const deploymentFile = path.join(__dirname, 'deployments', `${networkName}.json`);
  
  // 确保deployments目录存在
  const deploymentsDir = path.dirname(deploymentFile);
  if (!fs.existsSync(deploymentsDir)) {
    fs.mkdirSync(deploymentsDir, { recursive: true });
  }
  
  fs.writeFileSync(deploymentFile, JSON.stringify(deploymentInfo, null, 2));
  console.log(`部署信息已保存到: ${deploymentFile}`);
  
  console.log("\n部署完成!");
  console.log("下一步:");
  console.log("1. 在区块链浏览器上验证合约");
  console.log("2. 更新前端配置中的合约地址");
  console.log("3. 测试合约功能");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
