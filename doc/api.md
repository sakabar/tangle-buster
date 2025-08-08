# Tangle Buster API リファレンス

Tangle Busterのコアクラスとその主要なメソッド・プロパティのAPI仕様書です。

## Core Classes

### Node

ノード（頂点）を表現するクラス

#### コンストラクタ

```python
Node(name: str, description: str = "", type_: str = "normal")
```

**パラメータ:**
- `name` (str): ノード名（必須）
- `description` (str): ノードの説明（任意、デフォルト: ""）
- `type_` (str): ノードタイプ（任意、デフォルト: "normal"）

#### プロパティ

- `id` (str): UUID v4形式の一意識別子（自動生成）
- `name` (str): ノード名
- `description` (str): ノードの説明
- `type` (str): ノードタイプ

#### メソッド

##### to_dict() → dict

ノードを辞書形式に変換

**戻り値:**
```python
{
    "id": "uuid-string",
    "name": "ノード名",
    "description": "説明",
    "type": "normal"
}
```

##### @classmethod from_dict(data: dict) → Node

辞書からNodeインスタンスを復元

**パラメータ:**
- `data` (dict): to_dict()で生成された辞書データ

**戻り値:** Node インスタンス

---

### Edge

有向エッジを表現するクラス

#### コンストラクタ

```python
Edge(from_node: str, to_node: str, name: str, description: str = "", gain: int = 0)
```

**パラメータ:**
- `from_node` (str): 開始ノードのID（必須）
- `to_node` (str): 終了ノードのID（必須）
- `name` (str): エッジ名（必須）
- `description` (str): エッジの説明（任意、デフォルト: ""）
- `gain` (int): gain値（任意、デフォルト: 0）

#### プロパティ

- `id` (str): UUID v4形式の一意識別子（自動生成）
- `from_node` (str): 開始ノードのID
- `to_node` (str): 終了ノードのID
- `name` (str): エッジ名
- `description` (str): エッジの説明
- `gain` (int): gain値

#### メソッド

##### to_dict() → dict

エッジを辞書形式に変換

**戻り値:**
```python
{
    "id": "uuid-string",
    "from_node": "start-node-id",
    "to_node": "end-node-id", 
    "name": "エッジ名",
    "description": "説明",
    "gain": 0
}
```

##### @classmethod from_dict(data: dict) → Edge

辞書からEdgeインスタンスを復元

---

### Relation

無向関係（対立関係など）を表現するクラス

#### コンストラクタ

```python
Relation(node_a: str, node_b: str, description: str = "")
```

**パラメータ:**
- `node_a` (str): 関係の対象ノードA（必須）
- `node_b` (str): 関係の対象ノードB（必須）
- `description` (str): 関係の説明（任意、デフォルト: ""）

#### プロパティ

- `id` (str): UUID v4形式の一意識別子（自動生成）
- `node_a` (str): 対象ノードAのID
- `node_b` (str): 対象ノードBのID
- `type` (str): 関係タイプ（現在は"conflict"固定）
- `description` (str): 関係の説明

#### メソッド

##### to_dict() → dict

関係を辞書形式に変換

**戻り値:**
```python
{
    "id": "uuid-string",
    "node_a": "node-a-id",
    "node_b": "node-b-id",
    "type": "conflict",
    "description": "説明"
}
```

##### @classmethod from_dict(data: dict) → Relation

辞書からRelationインスタンスを復元

---

### GraphData

グラフ全体のデータを管理するメインクラス

#### コンストラクタ

```python
GraphData(name: str, description: str = "")
```

**パラメータ:**
- `name` (str): グラフ名（必須）
- `description` (str): グラフの説明（任意、デフォルト: ""）

#### プロパティ

- `id` (str): UUID v4形式の一意識別子（自動生成）
- `name` (str): グラフ名
- `description` (str): グラフの説明
- `nodes` (dict[str, Node]): ノードのIDをキーとした辞書
- `edges` (list[Edge]): エッジのリスト
- `relations` (list[Relation]): 関係のリスト

#### メソッド

##### add_node(node: Node) → None

ノードをグラフに追加

**パラメータ:**
- `node` (Node): 追加するNodeインスタンス

##### add_edge(edge: Edge) → None

エッジをグラフに追加

**パラメータ:**
- `edge` (Edge): 追加するEdgeインスタンス

**例外:**
- `ValueError`: エッジの始点または終点のノードが存在しない場合

##### add_relation(relation: Relation) → None

関係をグラフに追加

**パラメータ:**
- `relation` (Relation): 追加するRelationインスタンス

**例外:**
- `ValueError`: 関係の対象ノードが存在しない場合

##### remove_node(node_id: str) → None

ノードとその関連するエッジ・関係を削除

**パラメータ:**
- `node_id` (str): 削除するノードのID

**例外:**
- `ValueError`: 指定されたノードが存在しない場合

##### remove_edge(edge_id: str) → None

エッジを削除

**パラメータ:**
- `edge_id` (str): 削除するエッジのID

##### remove_relation(relation_id: str) → None

関係を削除

**パラメータ:**
- `relation_id` (str): 削除する関係のID

##### to_networkx() → networkx.DiGraph

NetworkXのDiGraphオブジェクトに変換

**戻り値:** NetworkX の DiGraph インスタンス

##### to_dict() → dict

グラフ全体を辞書形式に変換（JSON出力用）

**戻り値:**
```python
{
    "schema_version": "1.0.0",
    "id": "uuid-string",
    "name": "グラフ名",
    "description": "グラフ説明",
    "nodes": {
        "node-id-1": {...},  # Node.to_dict()形式
        "node-id-2": {...}
    },
    "edges": [
        {...},  # Edge.to_dict()形式
        {...}
    ],
    "relations": [
        {...},  # Relation.to_dict()形式
        {...}
    ]
}
```

##### @classmethod from_dict(data: dict) → GraphData

辞書からGraphDataインスタンスを復元（JSON読み込み用）

**パラメータ:**
- `data` (dict): to_dict()で生成された辞書データ

**戻り値:** GraphData インスタンス

---

## Analysis Functions

### detect_cycles_with_gain(graph: GraphData) → list[dict]

グラフ内のサイクルを検出し、gain値を計算

**パラメータ:**
- `graph` (GraphData): 解析対象のグラフ

**戻り値:**
```python
[
    {
        "nodes": ["node-id-1", "node-id-2", "node-id-3"],  # サイクルのノード順序
        "edges": [
            ("node-id-1", "node-id-2", gain1),
            ("node-id-2", "node-id-3", gain2),
            ("node-id-3", "node-id-1", gain3)
        ],
        "gain_total": gain1 + gain2 + gain3
    }
]
```

**アルゴリズム:** NetworkXのsimple_cycles()（Johnson's algorithm）を使用

### get_conflicts(graph: GraphData) → list[Relation]

対立関係（conflict）を抽出

**パラメータ:**
- `graph` (GraphData): 解析対象のグラフ

**戻り値:** type="conflict" の Relation インスタンスのリスト

---

## Converter Functions

### graph_to_cytoscape_elements(graph: GraphData) → list[dict]

GraphDataをDash Cytoscape elements形式に変換

**パラメータ:**
- `graph` (GraphData): 変換対象のグラフ

**戻り値:** Dash Cytoscape elements形式のリスト

### cytoscape_elements_to_graph(elements: list[dict], name: str, description: str) → GraphData

Dash Cytoscape elementsをGraphDataに変換

**パラメータ:**
- `elements` (list[dict]): Dash Cytoscape elements
- `name` (str): グラフ名
- `description` (str): グラフ説明

**戻り値:** GraphData インスタンス

### get_cytoscape_stylesheet() → list[dict]

Dash Cytoscapeのスタイルシート定義を取得

**戻り値:** スタイルシート定義のリスト

### create_sample_graph() → GraphData

テスト用のサンプルグラフを生成

**戻り値:** サンプルデータが入ったGraphData インスタンス

---

## JSON Schema

### GraphData JSON出力フォーマット

```json
{
  "schema_version": "1.0.0",
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Sample Graph",
  "description": "グラフの説明",
  "nodes": {
    "node-id-1": {
      "id": "node-id-1",
      "name": "ノード名",
      "description": "ノード説明",
      "type": "normal"
    }
  },
  "edges": [
    {
      "id": "edge-id-1", 
      "from_node": "node-id-1",
      "to_node": "node-id-2",
      "name": "エッジ名",
      "description": "エッジ説明",
      "gain": 5
    }
  ],
  "relations": [
    {
      "id": "relation-id-1",
      "node_a": "node-id-1",
      "node_b": "node-id-3", 
      "type": "conflict",
      "description": "対立関係の説明"
    }
  ]
}
```

---

## 使用例

### 基本的なグラフ作成

```python
from src.core import GraphData, Node, Edge, Relation

# グラフ作成
graph = GraphData("プロジェクト管理", "タスクの依存関係")

# ノード作成・追加
task_a = Node("要件定義", "システムの要件を明確化")
task_b = Node("設計", "システムアーキテクチャの設計")
task_c = Node("実装", "コードの実装作業")

graph.add_node(task_a)
graph.add_node(task_b)  
graph.add_node(task_c)

# エッジ作成・追加
edge1 = Edge(task_a.id, task_b.id, "順次実行", "要件定義完了後に設計開始", gain=5)
edge2 = Edge(task_b.id, task_c.id, "依存関係", "設計完了後に実装開始", gain=3)

graph.add_edge(edge1)
graph.add_edge(edge2)

# 対立関係追加
conflict = Relation(task_a.id, task_c.id, "直接実装はリスクが高い")
graph.add_relation(conflict)
```

### サイクル検出

```python
from src.core import detect_cycles_with_gain

# サイクルを含むグラフの解析
cycles = detect_cycles_with_gain(graph)

for i, cycle in enumerate(cycles):
    print(f"サイクル {i+1}:")
    print(f"  ノード順序: {' → '.join(cycle['nodes'])}")
    print(f"  総gain: {cycle['gain_total']}")
    print(f"  良循環度: {'良循環' if cycle['gain_total'] > 0 else '悪循環'}")
```

### JSON出力・読み込み

```python
import json

# JSON出力
graph_dict = graph.to_dict()
json_str = json.dumps(graph_dict, ensure_ascii=False, indent=2)

# ファイル保存
with open("graph.json", "w", encoding="utf-8") as f:
    f.write(json_str)

# JSON読み込み
with open("graph.json", "r", encoding="utf-8") as f:
    loaded_dict = json.load(f)

restored_graph = GraphData.from_dict(loaded_dict)
```