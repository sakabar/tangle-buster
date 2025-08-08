"""
Tangle Buster - Converter module

GraphDataとDash Cytoscape elements間の変換機能
"""

from typing import Any

from .core import Edge, GraphData, Node, Relation


def graph_to_cytoscape_elements(graph: GraphData) -> list[dict[str, Any]]:
    """
    GraphDataをDash Cytoscape elementsに変換

    Args:
        graph: 変換対象のGraphData

    Returns:
        Dash Cytoscape elements形式のリスト
    """
    elements = []

    # ノード要素を追加
    for node in graph.nodes.values():
        elements.append(
            {
                "data": {
                    "id": node.id,
                    "label": node.name,
                    "description": node.description,
                    "type": node.type,
                },
                "classes": f"node-{node.type}",
            }
        )

    # エッジ要素を追加（有向）
    for edge in graph.edges:
        # gain値に応じてクラスを決定
        gain_class = "edge-gain-zero"
        if edge.gain > 0:
            gain_class = "edge-gain-positive"
        elif edge.gain < 0:
            gain_class = "edge-gain-negative"

        elements.append(
            {
                "data": {
                    "id": edge.id,
                    "source": edge.from_node,
                    "target": edge.to_node,
                    "label": edge.name,
                    "gain": edge.gain,
                    "description": edge.description,
                    "type": "directed",
                },
                "classes": f"edge-directed {gain_class}",
            }
        )

    # 関係要素を追加（無向）
    for relation in graph.relations:
        elements.append(
            {
                "data": {
                    "id": relation.id,
                    "source": relation.node_a,
                    "target": relation.node_b,
                    "label": relation.type,
                    "description": relation.description,
                    "type": "relation",
                },
                "classes": f"edge-{relation.type}",
            }
        )

    return elements


def cytoscape_elements_to_graph(
    elements: list[dict[str, Any]], name: str = "Untitled Graph", description: str = ""
) -> GraphData:
    """
    Dash Cytoscape elementsをGraphDataに変換

    Args:
        elements: Dash Cytoscape elements
        name: グラフ名
        description: グラフ説明

    Returns:
        GraphData instance
    """
    graph = GraphData(name, description)

    # まずノードを処理
    node_elements = [elem for elem in elements if "source" not in elem["data"]]
    for elem in node_elements:
        data = elem["data"]
        node = Node(
            name=data.get("label", ""),
            description=data.get("description", ""),
            type_=data.get("type", "normal"),
        )
        node.id = data["id"]  # 既存のIDを保持
        graph.add_node(node)

    # エッジ/関係を処理
    edge_elements = [elem for elem in elements if "source" in elem["data"]]
    for elem in edge_elements:
        data = elem["data"]

        if data.get("type") == "directed":
            # 有向エッジ
            edge = Edge(
                from_node=data["source"],
                to_node=data["target"],
                name=data.get("label", ""),
                description=data.get("description", ""),
                gain=data.get("gain", 0),
            )
            edge.id = data["id"]
            graph.add_edge(edge)
        else:
            # 無向関係
            relation = Relation(
                node_a=data["source"],
                node_b=data["target"],
                description=data.get("description", ""),
            )
            relation.id = data["id"]
            relation.type = data.get("label", "conflict")
            graph.add_relation(relation)

    return graph


def get_cytoscape_stylesheet() -> list[dict[str, Any]]:
    """
    Dash Cytoscapeのスタイルシートを生成

    Returns:
        スタイルシート定義のリスト
    """
    return [
        # ノードの基本スタイル
        {
            "selector": "node",
            "style": {
                "shape": "rectangle",
                "content": "data(label)",
                "text-valign": "center",
                "text-halign": "center",
                "background-color": "#3498db",
                "color": "white",
                "font-size": "14px",
                "font-weight": "bold",
                "width": "160px",
                "height": "60px",
                "border-width": "2px",
                "border-color": "#2980b9",
                "text-wrap": "wrap",
                "text-max-width": "150px",
            },
        },
        # ノードタイプ別スタイル
        {
            "selector": ".node-normal",
            "style": {"background-color": "#3498db", "border-color": "#2980b9"},
        },
        # エッジの基本スタイル
        {
            "selector": "edge",
            "style": {
                "curve-style": "bezier",
                "width": "2px",
                "line-color": "#95a5a6",
                "font-size": "10px",
                "text-rotation": "autorotate",
                "text-margin-y": "-10px",
            },
        },
        # 有向エッジの基本スタイル
        {
            "selector": ".edge-directed",
            "style": {
                "target-arrow-shape": "triangle",
                "content": "data(gain)",
                "font-size": "24px",
            },
        },
        # gain = 0 のエッジスタイル（黒）
        {
            "selector": ".edge-gain-zero",
            "style": {
                "target-arrow-color": "#2c3e50",
                "line-color": "#2c3e50",
                "color": "#2c3e50",
            },
        },
        # gain > 0 のエッジスタイル（緑）
        {
            "selector": ".edge-gain-positive",
            "style": {
                "target-arrow-color": "#27ae60",
                "line-color": "#27ae60",
                "color": "#27ae60",
            },
        },
        # gain < 0 のエッジスタイル（赤）
        {
            "selector": ".edge-gain-negative",
            "style": {
                "target-arrow-color": "#e74c3c",
                "line-color": "#e74c3c",
                "color": "#e74c3c",
            },
        },
        # conflict関係スタイル
        {
            "selector": ".edge-conflict",
            "style": {
                "line-style": "dashed",
                "line-color": "#f39c12",
                "width": "3px",
                "target-arrow-shape": "none",
                "source-arrow-shape": "none",
                "content": "data(label)",
                "color": "#f39c12",
            },
        },
        # 選択時のスタイル
        {
            "selector": ":selected",
            "style": {
                "background-color": "#e74c3c",
                "line-color": "#e74c3c",
                "target-arrow-color": "#e74c3c",
                "source-arrow-color": "#e74c3c",
                "border-color": "#c0392b",
                "border-width": "3px",
            },
        },
        # ホバー時のスタイル
        {
            "selector": "node:active",
            "style": {"overlay-opacity": "0.2", "overlay-color": "#2c3e50"},
        },
    ]


def create_sample_graph() -> GraphData:
    """
    テスト用のサンプルグラフを作成

    Returns:
        サンプルのGraphData
    """
    graph = GraphData("Sample Graph", "テスト用のサンプルグラフ")

    # ノードを作成
    node1 = Node("タスクA", "重要なタスク")
    node2 = Node("タスクB", "中程度のタスク")
    node3 = Node("タスクC", "簡単なタスク")
    node4 = Node("タスクD", "依存タスク")

    graph.add_node(node1)
    graph.add_node(node2)
    graph.add_node(node3)
    graph.add_node(node4)

    # エッジを作成（循環あり）
    edge1 = Edge(node1.id, node2.id, "依存関係", "AからBへの依存", 5)
    edge2 = Edge(node2.id, node3.id, "順次実行", "BからCへの流れ", 3)
    edge3 = Edge(node3.id, node4.id, "完了後", "Cの完了後にD", 2)
    edge4 = Edge(node4.id, node1.id, "フィードバック", "Dの結果がAに影響", -1)  # 循環

    graph.add_edge(edge1)
    graph.add_edge(edge2)
    graph.add_edge(edge3)
    graph.add_edge(edge4)

    # 対立関係を作成
    conflict1 = Relation(node1.id, node3.id, "リソース競合")
    graph.add_relation(conflict1)

    return graph


def create_empty_graph() -> GraphData:
    """
    空のグラフを作成（ノード、エッジ、関係なし）

    Returns:
        空のGraphData
    """
    from datetime import datetime

    timestamp = datetime.now().strftime("%H%M%S")
    graph = GraphData(f"新規グラフ_{timestamp}", "")

    return graph
