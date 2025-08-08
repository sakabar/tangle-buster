"""
Tangle Buster - Core classes

有向グラフの基本構造を定義するコアクラス群
"""

import json
import os

import networkx as nx
import uuid7


class Node:
    """グラフのノード（頂点）を表現するクラス"""

    def __init__(self, name: str, description: str = "", type_: str = "normal"):
        self.id = str(uuid7.create())
        self.name = name
        self.description = description
        self.type = type_

    def to_dict(self) -> dict:
        """辞書形式に変換"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "type": self.type,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Node":
        """辞書から復元"""
        node = cls(data["name"], data.get("description", ""), data.get("type", "normal"))
        node.id = data["id"]
        return node


class Edge:
    """有向エッジを表現するクラス"""

    def __init__(
        self, from_node: str, to_node: str, name: str, description: str = "", gain: int = 0
    ):
        self.id = str(uuid7.create())
        self.from_node = from_node
        self.to_node = to_node
        self.name = name
        self.description = description
        self.gain = gain

    def to_dict(self) -> dict:
        """辞書形式に変換"""
        return {
            "id": self.id,
            "from_node": self.from_node,
            "to_node": self.to_node,
            "name": self.name,
            "description": self.description,
            "gain": self.gain,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Edge":
        """辞書から復元"""
        edge = cls(
            data["from_node"],
            data["to_node"],
            data["name"],
            data.get("description", ""),
            data.get("gain", 0),
        )
        edge.id = data["id"]
        return edge


class Relation:
    """無向関係（対立など）を表現するクラス"""

    def __init__(self, node_a: str, node_b: str, description: str = ""):
        self.id = str(uuid7.create())
        self.node_a = node_a
        self.node_b = node_b
        self.type = "conflict"
        self.description = description

    def to_dict(self) -> dict:
        """辞書形式に変換"""
        return {
            "id": self.id,
            "node_a": self.node_a,
            "node_b": self.node_b,
            "type": self.type,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Relation":
        """辞書から復元"""
        relation = cls(data["node_a"], data["node_b"], data.get("description", ""))
        relation.id = data["id"]
        relation.type = data.get("type", "conflict")
        return relation


class GraphData:
    """グラフ全体のデータを管理するクラス"""

    def __init__(self, name: str, description: str = ""):
        self.id = str(uuid7.create())
        self.name = name
        self.description = description
        self.nodes: dict[str, Node] = {}
        self.edges: list[Edge] = []
        self.relations: list[Relation] = []

    def add_node(self, node: Node) -> None:
        """ノードを追加"""
        self.nodes[node.id] = node

    def add_edge(self, edge: Edge) -> None:
        """エッジを追加"""
        if edge.from_node not in self.nodes or edge.to_node not in self.nodes:
            raise ValueError("エッジの始点または終点のノードが存在しません")

        # 重複エッジをチェック
        for existing_edge in self.edges:
            if existing_edge.from_node == edge.from_node and existing_edge.to_node == edge.to_node:
                raise ValueError("同じノード間に既にエッジが存在します")

        self.edges.append(edge)

    def add_relation(self, relation: Relation) -> None:
        """関係を追加"""
        if relation.node_a not in self.nodes or relation.node_b not in self.nodes:
            raise ValueError("関係の対象ノードが存在しません")
        self.relations.append(relation)

    def remove_node(self, node_id: str) -> None:
        """ノードを削除（関連するエッジ・関係も削除）"""
        if node_id not in self.nodes:
            raise ValueError("指定されたノードが存在しません")

        # ノードを削除
        del self.nodes[node_id]

        # 関連するエッジを削除
        self.edges = [e for e in self.edges if e.from_node != node_id and e.to_node != node_id]

        # 関連する関係を削除
        self.relations = [r for r in self.relations if r.node_a != node_id and r.node_b != node_id]

    def remove_edge(self, edge_id: str) -> None:
        """エッジを削除"""
        self.edges = [e for e in self.edges if e.id != edge_id]

    def remove_relation(self, relation_id: str) -> None:
        """関係を削除"""
        self.relations = [r for r in self.relations if r.id != relation_id]

    def to_networkx(self) -> nx.DiGraph:
        """NetworkXのDiGraphに変換"""
        g = nx.DiGraph()

        # ノードを追加
        for node in self.nodes.values():
            g.add_node(node.id, name=node.name, description=node.description, type=node.type)

        # エッジを追加
        for edge in self.edges:
            g.add_edge(
                edge.from_node,
                edge.to_node,
                id=edge.id,
                name=edge.name,
                description=edge.description,
                gain=edge.gain,
            )

        return g

    def to_dict(self) -> dict:
        """辞書形式に変換（JSON出力用）"""
        return {
            "schema_version": "1.0.0",
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "nodes": {node_id: node.to_dict() for node_id, node in self.nodes.items()},
            "edges": [edge.to_dict() for edge in self.edges],
            "relations": [relation.to_dict() for relation in self.relations],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GraphData":
        """辞書から復元（JSON読み込み用）"""
        graph = cls(data["name"], data.get("description", ""))
        graph.id = data["id"]

        # ノードを復元
        for node_data in data["nodes"].values():
            graph.add_node(Node.from_dict(node_data))

        # エッジを復元
        for edge_data in data["edges"]:
            graph.add_edge(Edge.from_dict(edge_data))

        # 関係を復元
        for relation_data in data["relations"]:
            graph.add_relation(Relation.from_dict(relation_data))

        return graph


def detect_cycles_with_gain(graph: GraphData) -> list[dict]:
    """
    サイクル検出とgain集計

    Args:
        graph: 解析対象のGraphData

    Returns:
        サイクル情報のリスト
    """
    g = graph.to_networkx()
    cycles_info = []

    for cycle in nx.simple_cycles(g):
        gain_sum = 0
        edges_in_cycle = []

        for i in range(len(cycle)):
            u = cycle[i]
            v = cycle[(i + 1) % len(cycle)]
            edge_data = g[u][v]
            gain = edge_data.get("gain", 0)
            gain_sum += gain
            edges_in_cycle.append((u, v, gain))

        cycles_info.append({"nodes": cycle, "edges": edges_in_cycle, "gain_total": gain_sum})

    return cycles_info


def get_conflicts(graph: GraphData) -> list[Relation]:
    """
    対立関係を抽出

    Args:
        graph: 解析対象のGraphData

    Returns:
        conflict関係のリスト
    """
    return [r for r in graph.relations if r.type == "conflict"]


def save_graph_to_file(graph: GraphData, output_dir: str = "output") -> str:
    """
    グラフをJSONファイルに保存

    Args:
        graph: 保存するGraphData
        output_dir: 保存先ディレクトリ

    Returns:
        str: 保存されたファイルのパス
    """
    # ディレクトリが存在しない場合は作成
    os.makedirs(output_dir, exist_ok=True)

    # ファイル名にグラフのIDを使用
    filename = f"{graph.id}.json"
    filepath = os.path.join(output_dir, filename)

    # JSONファイルに保存
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(graph.to_dict(), f, ensure_ascii=False, indent=2)

    return filepath


def load_graph_from_file(filepath: str) -> GraphData:
    """
    JSONファイルからグラフを読み込み

    Args:
        filepath: 読み込むファイルのパス

    Returns:
        GraphData: 復元されたグラフ
    """
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)

    return GraphData.from_dict(data)


def load_all_graphs_from_directory(output_dir: str = "output") -> dict[str, GraphData]:
    """
    指定ディレクトリからすべてのグラフファイルを読み込み

    Args:
        output_dir: 読み込み元ディレクトリ

    Returns:
        dict[str, GraphData]: ファイル名をキーとしたグラフの辞書
    """
    graphs = {}

    # ディレクトリが存在しない場合は空の辞書を返す
    if not os.path.exists(output_dir):
        return graphs

    # .jsonファイルをすべて読み込み
    for filename in os.listdir(output_dir):
        if filename.endswith(".json"):
            filepath = os.path.join(output_dir, filename)
            try:
                graph = load_graph_from_file(filepath)
                graphs[filename] = graph
            except Exception as e:
                print(f"グラフファイル {filename} の読み込みに失敗しました: {e}")

    return graphs
