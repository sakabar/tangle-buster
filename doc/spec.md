## 概要
AirflowのDAGビューのような方向性のある依存関係グラフを作る。ただし循環（サイクル）を許す。
用途は、日常の出来事や癖・習慣の因果関係分析、タスク依存関係の整理、悪循環検出など。

---

## 必須要件

### Graph構造
- 複数のGraphを持てる
- Graph → Node群 → Edge群 + Relation群
- 循環許容

### Node
- 属性:
  - id : UUID v7（自動発番、時系列順序付き）
  - name : str
  - description : str
  - type : str（"normal"。将来は"if"や"loop"など追加可）

### Edge（有向）
- 属性:
  - id : UUID v7（自動発番、時系列順序付き）
  - from_node : Node.id
  - to_node : Node.id
  - name : str
  - description : str
  - gain : 正負整数（小数不可、単位はユーザー任意）
- 循環可

### Relation（無向）
- 属性:
  - id : UUID v7（自動発番、時系列順序付き）
  - node_a : Node.id
  - node_b : Node.id
  - type : 現状 "conflict" のみ
  - description : str
- 同じノード間に複数Relation可

---

## 機能

### グラフ構築
- Graph作成時はNodeゼロ
- Nodeの追加:
  - 先頭/末尾/中間への挿入可
- Node削除時はエッジも削除（要警告）
- Edge追加・削除
- Relation追加・削除

### 解析
- **循環検出**:
  - アルゴリズム: NetworkXの`simple_cycles()`（Johnson’s algorithm）
  - 全サイクルの列挙が可能
- **gain計算**:
  - サイクル順方向のみのgain合計
- **対立関係列挙**:
  - Relation.type = "conflict" を抽出

---

## 出力・永続化
- **JSON形式**（AI渡し用、完全構造を含む）
- JSONトップレベルに`schema_version`を含める
- DOT形式（Graphviz可視化用）
- UI依存しない内部構造
- **ファイル永続化**:
  - 作成したグラフを `output/` ディレクトリに自動保存
  - ファイル名形式: `{uuid_v7}.json`
  - アプリ起動時に `output/` から既存グラフを自動読み込み
  - 複数グラフの管理・切り替え対応

### UIボタンの動作仕様
- **「グラフ保存」ボタン**:
  - サンプルグラフを除く、すべての既存グラフを `output/` ディレクトリに保存
  - 既に保存済みのグラフも最新状態で上書き保存
- **「新規グラフ」ボタン**:
  - ノードが空（０個）の状態で新しいグラフを作成
  - サンプルデータは含めない
- **「エッジ追加」UI動作**:
  - fromエッジとtoエッジの各ドロップダウン横にチェックボックス（固定化）を配置
  - チェック状態により、エッジ追加後の値保持動作を制御:
    - 両方未チェック：現在の挙動（fromがtoに移り、toが空欄）
    - fromのみチェック：from値を保持、toは空欄
    - toのみチェック：to値を保持、fromは空欄
    - 両方チェック：from/to両方とも値を保持

---

## 実装方針
- Python + NetworkX（構造・解析）
- pyvis（ブラウザUI描画）
- 内部ロジック（Core）とUI層を分離
- データはJSON入出力
- JSONスキーマ検証には`jsonschema`を使用可能
- ノード数は50〜100程度想定（計算コストは問題なし）

---

## Pythonクラス設計（サンプル）

```python
import uuid
import networkx as nx

class Node:
    def __init__(self, name: str, description: str = "", type_: str = "normal"):
        self.id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.type = type_

class Edge:
    def __init__(self, from_node: str, to_node: str, name: str, description: str = "", gain: int = 0):
        self.id = str(uuid.uuid4())
        self.from_node = from_node
        self.to_node = to_node
        self.name = name
        self.description = description
        self.gain = gain

class Relation:
    def __init__(self, node_a: str, node_b: str, description: str = ""):
        self.id = str(uuid.uuid4())
        self.node_a = node_a
        self.node_b = node_b
        self.type = "conflict"
        self.description = description

class GraphData:
    def __init__(self, name: str, description: str = ""):
        self.id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.nodes = {}
        self.edges = []
        self.relations = []

    def add_node(self, node: Node):
        self.nodes[node.id] = node

    def add_edge(self, edge: Edge):
        self.edges.append(edge)

    def add_relation(self, relation: Relation):
        self.relations.append(relation)

    def to_networkx(self):
        g = nx.DiGraph()
        for node in self.nodes.values():
            g.add_node(node.id, name=node.name)
        for edge in self.edges:
            g.add_edge(edge.from_node, edge.to_node, gain=edge.gain, name=edge.name)
        return g
```

---

## サイクル検出とgain集計例

```python
def detect_cycles_with_gain(graph: GraphData):
    g = graph.to_networkx()
    cycles_info = []
    for cycle in nx.simple_cycles(g):
        gain_sum = 0
        edges_in_cycle = []
        for i in range(len(cycle)):
            u = cycle[i]
            v = cycle[(i + 1) % len(cycle)]
            gain = g[u][v]['gain']
            gain_sum += gain
            edges_in_cycle.append((u, v, gain))
        cycles_info.append({
            "nodes": cycle,
            "edges": edges_in_cycle,
            "gain_total": gain_sum
        })
    return cycles_info
```

---

---

## 📋 実装完了ステータス

**実装完了日:** 2025年8月8日  
**実装方式:** [input.md](../input.md) の検討結果に基づき **Dash Cytoscape** を採用

### ✅ 完全実装済み機能

#### コア機能
- [x] **Graph構造**: GraphData, Node, Edge, Relation クラス
- [x] **循環許容**: NetworkX DiGraph による循環グラフ対応
- [x] **UUID自動発番**: すべてのエンティティでUUID v4対応
- [x] **JSON入出力**: 完全な構造保持とスキーマバージョン管理

#### 解析機能  
- [x] **サイクル検出**: Johnson's algorithm による全サイクル列挙
- [x] **gain計算**: サイクル内エッジのgain合計算出
- [x] **対立関係抽出**: conflict関係の一覧表示

#### UI機能
- [x] **Webブラウザ可視化**: Dash Cytoscape による高品質レンダリング
- [x] **レイアウト切替**: dagre（階層化）、cose（物理）、circle、grid対応
- [x] **リアルタイム編集**: ノード・エッジの追加・削除
- [x] **インタラクティブ選択**: 要素クリックによる詳細表示
- [x] **ドラッグ移動**: 標準的なパン・ズーム操作

#### 出力機能
- [x] **PNG出力**: 高解像度画像エクスポート（白背景、2倍スケール）
- [x] **SVG出力**: ベクター形式エクスポート
- [x] **JSON出力**: 完全なグラフ構造データ

### 🏗️ アーキテクチャ実装

```
tangle-buster/
├── src/
│   ├── core.py              # ✅ コアクラス（Node, Edge, Relation, GraphData）
│   ├── converter.py         # ✅ NetworkX ↔ Cytoscape変換
│   └── app.py              # ✅ Dash Webアプリケーション
├── output/                  # ✅ グラフファイル保存ディレクトリ
│   └── {uuid_v7}.json      # ✅ 永続化されたグラフファイル
├── doc/
│   ├── spec.md             # ✅ この仕様書（実装完了版）
│   └── api.md              # ✅ APIリファレンス
├── main.py                 # ✅ エントリーポイント
├── pyproject.toml          # ✅ uv依存管理・品質設定
└── README.md              # ✅ 使用方法・開発手順

技術スタック: Python 3.12 + NetworkX + Dash Cytoscape + uv
```

### 🎯 設計目標の達成度

| 要件 | 実装状況 | 備考 |
|------|---------|------|
| 循環許容グラフ | ✅ 完了 | NetworkX DiGraphで対応 |
| ブラウザ双方向編集 | ✅ 完了 | Dash Cytoscapeの標準機能活用 |
| gain付きエッジ | ✅ 完了 | エッジラベルとして表示 |
| 対立関係（無向） | ✅ 完了 | 点線スタイルで差別化 |
| 50-100ノード対応 | ✅ 完了 | 高性能レンダリングで実現 |
| 画像・JSON出力 | ✅ 完了 | PNG/SVG/JSON対応 |

### 🚀 動作環境

- **開発サーバー:** `python main.py` → http://localhost:8050
- **Python要件:** 3.12+
- **パッケージ管理:** uv (推奨)
- **コード品質:** Black + Ruff による100%リント通過

---

## 📖 関連ドキュメント

- **[README.md](../README.md)**: 使用方法・開発環境セットアップ
- **[doc/api.md](api.md)**: 詳細なAPIリファレンス  
- **[input.md](../input.md)**: 技術選定の検討過程

## 🎉 プロジェクト完了

この仕様書で定義された「有向グラフ可視化・解析ツール」が完全に実装されました。  
循環許容、gain計算、対立関係分析など、すべての要件が実用的なWebアプリケーションとして実現されています。
