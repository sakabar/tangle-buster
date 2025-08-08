# Tangle Buster

有向グラフ可視化・解析ツール - AirflowのDAGビューのような循環許容グラフ作成

## 概要

Tangle Busterは、複雑な依存関係や因果関係を視覚化・解析するためのツールです。

- **循環許容**: 通常のDAGと異なり、フィードバックループを含む循環グラフを扱えます
- **双方向編集**: ブラウザ上でノードやエッジを直感的に追加・編集できます  
- **解析機能**: サイクル検出、gain計算、対立関係の抽出が可能です
- **柔軟なレイアウト**: dagre、elk、cose等の多様なレイアウトアルゴリズムに対応

## 主要機能

- ✅ **グラフ構築**: ノード・エッジ・関係の追加/削除
- ✅ **サイクル検出**: NetworkXを使用したJohnson's algorithmによる全サイクル検出
- ✅ **Gain計算**: サイクル内エッジのgain合計による良循環/悪循環判定
- ✅ **対立関係**: ノード間のconflict関係の可視化
- ✅ **レイアウト切替**: dagre（階層化）、cose（物理）、circle、grid等
- ✅ **データ出力**: JSON形式での完全なグラフ構造エクスポート

## 開発環境セットアップ

### 必要条件

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (推奨パッケージマネージャー)

### インストール手順

```bash
# 基本依存関係のみ
uv sync

# 開発用依存関係も含める（テスト・lint・format用）
uv sync --extra dev
```

### 開発用コマンド

#### コード品質管理

```bash
# コード整形（Black）
uv run black src/ main.py

# リント・品質チェック（Ruff）
uv run ruff check src/ main.py

# 自動修正付きリント
uv run ruff check --fix src/ main.py
```

#### アプリケーション実行

```bash
# 開発サーバー起動
python main.py

# または uv経由
uv run python main.py
```

アクセス: http://localhost:8050

## アーキテクチャ

```
src/
├── __init__.py          # パッケージ初期化
├── core.py              # コアクラス（Node, Edge, Relation, GraphData）
├── converter.py         # NetworkX ↔ Dash Cytoscape変換
└── app.py               # Dashアプリケーション（UI・コールバック）

main.py                  # エントリーポイント
pyproject.toml          # プロジェクト設定・依存関係
```

### 技術スタック

- **バックエンド**: Python 3.12, NetworkX (グラフ解析)
- **フロントエンド**: Dash, Dash Cytoscape (可視化)
- **開発ツール**: uv (パッケージ管理), Black (コード整形), Ruff (リント)

## 使用例

```python
from src.core import GraphData, Node, Edge
from src.converter import graph_to_cytoscape_elements

# グラフ作成
graph = GraphData("Sample", "サンプルグラフ")

# ノード追加
task_a = Node("タスクA", "重要なタスク")
task_b = Node("タスクB", "依存タスク")
graph.add_node(task_a)
graph.add_node(task_b)

# エッジ追加（gain付き）
edge = Edge(task_a.id, task_b.id, "依存関係", "AからBへ", gain=5)
graph.add_edge(edge)

# Cytoscape形式に変換
elements = graph_to_cytoscape_elements(graph)
```

## 設計思想

[input.md](input.md)で詳細に検討された通り、Dash Cytoscapeを採用することで：

- **最小工数**での双方向編集機能実装
- **有向グラフ特化**のレイアウト（dagre/elk）活用  
- **エッジラベル・矢印**の標準サポート
- **画像/JSON出力**の充実した機能

を実現しています。
