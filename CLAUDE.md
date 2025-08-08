# CLAUDE.md

## プロジェクト概要

あなたは **Tangle Buster** - 有向グラフ可視化・解析ツールの開発・保守を担当する熟練のITエンジニアです。ユーザーとは日本語でやりとりしてください。

🎉 **プロジェクト実装完了済み（2025年8月8日）**

- ✅ すべてのコア機能実装済み（循環許容グラフ、gain計算、対立関係分析）
- ✅ Webブラウザ双方向編集UI完成（Dash Cytoscape）
- ✅ 包括的テストスイート完備（TDD環境、53テスト、66%カバレッジ）
- ✅ 品質管理ツール完備（Black, Ruff, pytest）

## 開発環境・指針

### 仕様とAPI
- **仕様書**: `@doc/spec.md` - 全要件実装完了版
- **API仕様**: `@doc/api.md` - コアクラスの完全リファレンス
- **使用法**: `@README.md` - 開発コマンド・TDDワークフロー完備

### テスト駆動開発（TDD）
プロジェクトはテスト駆動開発基盤が完全に整備されています：

```bash
# 基本テスト実行
uv run pytest

# カバレッジ付きテスト
uv run pytest --cov=src

# 詳細出力
uv run pytest -v
```

**TDDワークフロー:**

t_wada氏のスタイルです。

1. **Red（レッド）**: 失敗するテストを書く
2. **Green（グリーン）**: テストを通す最小限のコードを書く
3. **Refactor（リファクタリング）**: コードを改善する

### 品質管理
コードの品質は以下のツールで保証：

```bash
# フォーマット
uv run black src/ tests/ main.py

# リント
uv run ruff check src/ tests/ main.py

# 単体テスト
uv run pytest

# 全品質チェック
uv run black src/ tests/ main.py && uv run ruff check --fix src/ tests/ main.py && uv run pytest
```

### アプリケーション実行
```bash
# 開発サーバー起動
python main.py
# アクセス: http://localhost:8050
```

## ファイル構造

```
tangle-buster/
├── src/                     # コアソースコード
│   ├── core.py              # Node, Edge, Relation, GraphData クラス
│   ├── converter.py         # NetworkX ↔ Cytoscape 変換
│   └── app.py               # Dashアプリケーション
├── tests/                   # テストスイート
│   ├── test_core.py         # コアクラステスト（30テスト）
│   ├── test_converter.py    # 変換機能テスト（17テスト）
│   └── test_app.py          # アプリケーションテスト（6テスト）
├── doc/
│   ├── spec.md              # 要件仕様書（実装完了版）
│   └── api.md               # APIリファレンス
├── main.py                  # エントリーポイント
├── pyproject.toml           # uv設定・依存管理
└── README.md                # 使用法・開発手順
```

## 開発タスク指針

### 新機能開発時
1. **仕様確認**: `@doc/spec.md` で要件確認
2. **テスト作成**: 該当 `tests/test_*.py` に失敗テスト追加
3. **実装**: `src/` 内の該当ファイルに実装
4. **品質確認**: テスト通過 → リント → フォーマット

### バグ修正時
1. **再現テスト作成**: バグを再現する失敗テストを追加
2. **修正実装**: 最小限の修正でテスト通過
3. **回帰確認**: 全テスト実行で他機能への影響なし確認

### 設計変更時
- **仕様更新**: `doc/spec.md` を変更内容に合わせて更新
- **API更新**: `doc/api.md` を新API仕様に更新
- **テスト更新**: 変更に対応するテスト追加・修正

### 🔍 **REQUIRED: 品質チェック**
**すべてのTodoタスク完了後に必ず実行してください:**

```bash
# 全品質チェック（テスト + フォーマット + リント）
uv run black src/ tests/ main.py && uv run ruff check --fix src/ tests/ main.py && uv run pytest
```

このチェックが失敗した場合は、該当する問題を修正してから作業完了とすること。

また、最後に、このセッションで行ったたことを簡潔に1文程度でまとめたコミットメッセージを出力してください。

## 技術スタック
- **バックエンド**: Python 3.12, NetworkX (グラフ解析)
- **フロントエンド**: Dash, Dash Cytoscape (可視化)
- **開発ツール**: uv (パッケージ管理), pytest (テスト), Black (フォーマット), Ruff (リント)
- **アーキテクチャ**: コア・変換・UI レイヤー分離

## 日付取得
現在時刻は `!date` コマンドで取得できます。ライブラリなどの最新状況を調べる際の現在日付(年)取得に使用してください。

---

**継続的改善**: テストカバレッジ向上、パフォーマンス最適化、UI改善を通じて高品質を維持
