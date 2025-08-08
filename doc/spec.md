あなたには、Macで動く「有向グラフ可視化・解析ツール」の設計と実装支援をしてほしい。
以下は要件仕様である。これを前提に実装や追加設計を行ってほしい。

---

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
  - id : UUID v4（自動発番）
  - name : str
  - description : str
  - type : str（"normal"。将来は"if"や"loop"など追加可）

### Edge（有向）
- 属性:
  - id : UUID v4
  - from_node : Node.id
  - to_node : Node.id
  - name : str
  - description : str
  - gain : 正負整数（小数不可、単位はユーザー任意）
- 循環可

### Relation（無向）
- 属性:
  - id : UUID v4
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

## 出力
- JSON形式（AI渡し用、完全構造を含む）
- JSONトップレベルに`schema_version`を含める
- DOT形式（Graphviz可視化用）
- UI依存しない内部構造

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

この仕様を理解した上で、

* 実装の続き（UIやpyvis描画、JSONスキーマ作成など）
* 機能追加
  を行ってほしい。
