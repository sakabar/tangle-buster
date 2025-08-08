"""
Tangle Buster - Main entry point

アプリケーションのエントリーポイント
"""

from src.app import run_app

if __name__ == '__main__':
    print("🎯 Tangle Buster を起動中...")
    print("📊 有向グラフ可視化・解析ツール")
    print("🌐 http://localhost:8050 でアクセスできます")
    print("⏹️  終了するには Ctrl+C を押してください")
    print("-" * 50)
    
    run_app(debug=True, port=8050)