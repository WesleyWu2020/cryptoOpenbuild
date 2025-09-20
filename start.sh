#!/bin/bash

# 加密货币因子分析平台启动脚本
# Crypto Factor Analysis Platform Startup Script

set -e

echo "🚀 启动加密货币因子分析平台..."

# 检查必要的工具
check_requirements() {
    echo "📋 检查系统要求..."
    
    if ! command -v node &> /dev/null; then
        echo "❌ Node.js 未安装，请先安装 Node.js"
        exit 1
    fi
    
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python3 未安装，请先安装 Python3"
        exit 1
    fi
    
    if ! command -v pip3 &> /dev/null; then
        echo "❌ pip3 未安装，请先安装 pip3"
        exit 1
    fi
    
    echo "✅ 系统要求检查通过"
}

# 安装依赖
install_dependencies() {
    echo "📦 安装依赖..."
    
    # 安装Node.js依赖
    if [ -f "package.json" ]; then
        echo "安装 Node.js 依赖..."
        npm install
    fi
    
    # 安装Python依赖
    if [ -f "backend/requirements.txt" ]; then
        echo "安装 Python 依赖..."
        cd backend
        pip3 install -r requirements.txt
        cd ..
    fi
    
    echo "✅ 依赖安装完成"
}

# 拆分HTML报告
split_reports() {
    echo "📊 拆分HTML报告..."
    
    if [ -f "html_splitter.py" ]; then
        python3 html_splitter.py
        echo "✅ HTML报告拆分完成"
    else
        echo "⚠️  HTML拆分脚本不存在，跳过此步骤"
    fi
}

# 检查配置文件
check_config() {
    echo "⚙️ 检查配置文件..."
    
    # 检查后端环境配置
    if [ ! -f "backend/.env" ]; then
        if [ -f "backend/env.example" ]; then
            echo "⚠️  后端环境配置文件不存在，请复制 env.example 为 .env 并配置"
            echo "   cp backend/env.example backend/.env"
        fi
    fi
    
    # 检查合约地址配置
    if [ -z "$POLYGON_CONTRACT_ADDRESS" ]; then
        echo "⚠️  请设置 POLYGON_CONTRACT_ADDRESS 环境变量"
    fi
    
    echo "✅ 配置检查完成"
}

# 启动后端API
start_backend() {
    echo "🔧 启动后端API..."
    
    cd backend
    
    # 检查是否已安装依赖
    if [ ! -d "venv" ]; then
        echo "创建Python虚拟环境..."
        python3 -m venv venv
    fi
    
    # 激活虚拟环境
    source venv/bin/activate
    
    # 安装依赖
    pip install -r requirements.txt
    
    # 启动Flask应用
    echo "启动Flask应用..."
    python app.py &
    
    BACKEND_PID=$!
    echo "后端API PID: $BACKEND_PID"
    
    cd ..
    
    # 等待API启动
    sleep 3
    
    # 检查API是否正常运行
    if curl -s http://localhost:5000/api/health > /dev/null; then
        echo "✅ 后端API启动成功 (http://localhost:5000)"
    else
        echo "❌ 后端API启动失败"
        exit 1
    fi
}

# 启动前端
start_frontend() {
    echo "🌐 启动前端服务..."
    
    # 使用Python内置HTTP服务器
    cd frontend
    
    echo "启动前端服务器..."
    python3 -m http.server 8080 &
    
    FRONTEND_PID=$!
    echo "前端服务器 PID: $FRONTEND_PID"
    
    cd ..
    
    # 等待前端启动
    sleep 2
    
    echo "✅ 前端服务启动成功 (http://localhost:8080)"
}

# 显示启动信息
show_startup_info() {
    echo ""
    echo "🎉 平台启动完成!"
    echo ""
    echo "📱 访问地址:"
    echo "   前端界面: http://localhost:8080"
    echo "   后端API:  http://localhost:5000"
    echo ""
    echo "📊 API接口:"
    echo "   健康检查: http://localhost:5000/api/health"
    echo "   因子列表: http://localhost:5000/api/factors"
    echo "   合约信息: http://localhost:5000/api/contract-info"
    echo ""
    echo "🔧 管理命令:"
    echo "   停止服务: ./stop.sh"
    echo "   查看日志: tail -f backend/app.log"
    echo "   更新哈希: python3 scripts/update_hash.py polygon"
    echo ""
    echo "⚠️  注意事项:"
    echo "   1. 请确保已配置智能合约地址"
    echo "   2. 请确保MetaMask钱包已连接"
    echo "   3. 请确保有足够的USDC余额"
    echo ""
}

# 清理函数
cleanup() {
    echo ""
    echo "🛑 正在停止服务..."
    
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        echo "后端API已停止"
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        echo "前端服务已停止"
    fi
    
    echo "✅ 服务已停止"
}

# 设置信号处理
trap cleanup EXIT INT TERM

# 主函数
main() {
    echo "=========================================="
    echo "🚀 加密货币因子分析平台启动脚本"
    echo "=========================================="
    echo ""
    
    check_requirements
    install_dependencies
    split_reports
    check_config
    start_backend
    start_frontend
    show_startup_info
    
    echo "按 Ctrl+C 停止服务"
    
    # 等待用户中断
    wait
}

# 运行主函数
main "$@"
