"""
Tangle Buster - Main entry point

アプリケーションのエントリーポイント
"""

import argparse

from src.app import run_app


def main():
    parser = argparse.ArgumentParser(description="Tangle Buster - 有向グラフ可視化・解析ツール")
    parser.add_argument("-p", "--port", type=int, default=8050, help="サーバーのポート番号 (デフォルト: 8050)")

    args = parser.parse_args()

    # ポート番号のバリデーション
    if not (1 <= args.port <= 65535):
        print(f"❌ エラー: ポート番号は1-65535の範囲で指定してください (指定値: {args.port})")
        return

    print("🎯 Tangle Buster を起動中...")
    print("📊 有向グラフ可視化・解析ツール")
    print(f"🌐 http://localhost:{args.port} でアクセスできます")
    print("⏹️  終了するには Ctrl+C を押してください")
    print("-" * 50)

    run_app(debug=False, port=args.port)


if __name__ == "__main__":
    main()
