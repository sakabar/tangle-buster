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
- ✅ **リアルタイム編集**: UIからのノード・エッジ追加・削除機能
- ✅ **選択削除**: クリック選択した要素の一括削除
- ✅ **PNG/SVG出力**: 高解像度画像エクスポート（白背景、倍率対応）
- ✅ **JSON出力**: 完全なグラフ構造データのエクスポート
- ✅ **ドロップダウン連動**: エッジ作成時の始点・終点自動更新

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

#### テスト駆動開発（TDD）

```bash
# 基本テスト実行
uv run pytest

# カバレッジ付きテスト実行
uv run pytest --cov=src

# 詳細出力付きテスト実行
uv run pytest -v

# 特定のテストファイル実行
uv run pytest tests/test_core.py

# 特定のテストクラス実行
uv run pytest tests/test_core.py::TestNode

# ファイル変更監視モード（要pytest-watch）
uv run ptw -- --cov=src
```

#### TDDワークフロー

1. **Red（レッド）**: 失敗するテストを書く
2. **Green（グリーン）**: テストを通す最小限のコードを書く
3. **Refactor（リファクタリング）**: コードを改善する

#### テスト構造

```
tests/
├── __init__.py          # テストパッケージ初期化
├── test_core.py         # コアクラステスト（Node, Edge, Relation, GraphData）
├── test_converter.py    # 変換機能テスト（Cytoscape ↔ GraphData）
└── test_app.py         # アプリケーションテスト（基本的なDashテスト）
```

#### コード品質管理

```bash
# フォーマット
uv run black src/ tests/ main.py

# リント
uv run ruff check src/ tests/ main.py

# 自動修正付きリント
uv run ruff check --fix src/ tests/ main.py

# 単体テスト
uv run pytest

# 全品質チェック
uv run black src/ tests/ main.py && uv run ruff check --fix src/ tests/ main.py && uv run pytest
```

#### アプリケーション実行

```bash
# 開発サーバー起動
python main.py

# または uv経由
uv run python main.py
```

アクセス: http://localhost:8050

## 使用方法

### 基本操作

1. **アプリケーション起動**
   ```bash
   python main.py
   ```
   ブラウザで http://localhost:8050 にアクセス

2. **レイアウト変更**
   - 画面上部のドロップダウンから選択
   - **Dagre**: 階層化レイアウト（推奨）
   - **Cose**: 物理シミュレーション
   - **Circle**: 円形配置
   - **Grid**: 格子状配置

3. **解析実行**
   - **サイクル検出**: 循環パスとgain合計を表示
   - **対立関係表示**: conflict関係を一覧表示

### 編集機能

#### ノード追加
1. 編集パネルの「ノード追加」セクション
2. ノード名を入力（必須）
3. 説明を入力（任意）
4. 「ノード追加」ボタンをクリック

#### エッジ追加
1. 編集パネルの「エッジ追加」セクション
2. 開始ノードをドロップダウンで選択
3. 終了ノードをドロップダウンで選択
4. エッジ名とGain値を入力
5. 「エッジ追加」ボタンをクリック

#### 要素削除
1. グラフ上でノードまたはエッジをクリック選択
2. 「選択要素を削除」ボタンをクリック
3. ノード削除時は関連するエッジも自動削除

### 出力機能

#### 画像出力
- **PNG出力**: 高解像度PNG画像（白背景、2倍スケール）
- **SVG出力**: ベクター形式で拡大縮小対応

#### データ出力
- **JSON出力**: 完全なグラフ構造データ
  - ノード情報（ID、名前、説明、タイプ）
  - エッジ情報（ID、始点、終点、名前、gain）
  - 関係情報（conflict等）
  - スキーマバージョン情報

### 表示機能

#### 選択情報
- ノードまたはエッジを選択すると詳細情報を表示
- ID、名前、説明、属性値を確認可能

#### 解析結果
- サイクル検出：ノード順序とgain合計
- 対立関係：競合するノードペア一覧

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
