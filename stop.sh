#!/bin/bash

# 加密货币因子分析平台停止脚本
# Crypto Factor Analysis Platform Stop Script

echo "🛑 停止加密货币因子分析平台..."

# 停止Python进程
echo "停止Python进程..."
pkill -f "python.*app.py" 2>/dev/null || true
pkill -f "python.*http.server" 2>/dev/null || true

# 停止Node.js进程
echo "停止Node.js进程..."
pkill -f "node.*hardhat" 2>/dev/null || true

# 停止特定端口的进程
echo "停止端口服务..."
lsof -ti:5000 | xargs kill -9 2>/dev/null || true
lsof -ti:8080 | xargs kill -9 2>/dev/null || true

echo "✅ 平台已停止"
