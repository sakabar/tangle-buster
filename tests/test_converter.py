"""
変換機能のテスト

GraphDataとCytoscape elements間の変換テスト
"""

from typing import Any

from src.converter import (
    create_empty_graph,
    create_sample_graph,
    cytoscape_elements_to_graph,
    get_cytoscape_stylesheet,
    graph_to_cytoscape_elements,
)
from src.core import Edge, GraphData, Node, Relation


class TestGraphToCytoscape:
    """GraphData → Cytoscape elements変換のテスト"""

    def test_empty_graph_conversion(self):
        """空のグラフの変換テスト"""
        graph = GraphData("Empty Graph")
        elements = graph_to_cytoscape_elements(graph)

        assert isinstance(elements, list)
        assert len(elements) == 0

    def test_nodes_only_conversion(self):
        """ノードのみのグラフ変換テスト"""
        graph = GraphData("Nodes Only")
        node1 = Node("ノード1", "説明1", "special")
        node2 = Node("ノード2", "説明2")

        graph.add_node(node1)
        graph.add_node(node2)

        elements = graph_to_cytoscape_elements(graph)

        assert len(elements) == 2

        # ノード1の確認
        node1_elem = next(e for e in elements if e["data"]["id"] == node1.id)
        assert node1_elem["data"]["label"] == "ノード1"
        assert node1_elem["data"]["description"] == "説明1"
        assert node1_elem["data"]["type"] == "special"
        assert node1_elem["classes"] == "node-special"
        assert "source" not in node1_elem["data"]  # ノードはsource/targetを持たない

        # ノード2の確認
        node2_elem = next(e for e in elements if e["data"]["id"] == node2.id)
        assert node2_elem["data"]["label"] == "ノード2"
        assert node2_elem["data"]["description"] == "説明2"
        assert node2_elem["data"]["type"] == "normal"
        assert node2_elem["classes"] == "node-normal"

    def test_edges_conversion(self):
        """エッジ変換のテスト"""
        graph = GraphData("Edge Test")
        node1 = Node("A")
        node2 = Node("B")
        graph.add_node(node1)
        graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "テストエッジ", "エッジ説明", 10)
        graph.add_edge(edge)

        elements = graph_to_cytoscape_elements(graph)

        assert len(elements) == 3  # ノード2個 + エッジ1個

        # エッジの確認
        edge_elem = next(e for e in elements if e["data"]["id"] == edge.id)
        assert edge_elem["data"]["source"] == node1.id
        assert edge_elem["data"]["target"] == node2.id
        assert edge_elem["data"]["label"] == "テストエッジ"
        assert edge_elem["data"]["gain"] == 10
        assert edge_elem["data"]["description"] == "エッジ説明"
        assert edge_elem["data"]["type"] == "directed"
        assert edge_elem["classes"] == "edge-directed edge-gain-positive"

    def test_relations_conversion(self):
        """関係変換のテスト"""
        graph = GraphData("Relation Test")
        node1 = Node("A")
        node2 = Node("B")
        graph.add_node(node1)
        graph.add_node(node2)

        relation = Relation(node1.id, node2.id, "対立説明")
        graph.add_relation(relation)

        elements = graph_to_cytoscape_elements(graph)

        assert len(elements) == 3  # ノード2個 + 関係1個

        # 関係の確認
        relation_elem = next(e for e in elements if e["data"]["id"] == relation.id)
        assert relation_elem["data"]["source"] == node1.id
        assert relation_elem["data"]["target"] == node2.id
        assert relation_elem["data"]["label"] == "conflict"
        assert relation_elem["data"]["description"] == "対立説明"
        assert relation_elem["data"]["type"] == "relation"
        assert relation_elem["classes"] == "edge-conflict"

    def test_complete_graph_conversion(self):
        """ノード・エッジ・関係すべてを含むグラフの変換テスト"""
        graph = GraphData("Complete Graph")
        node1 = Node("A")
        node2 = Node("B")
        node3 = Node("C")
        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)

        edge1 = Edge(node1.id, node2.id, "AB", gain=5)
        edge2 = Edge(node2.id, node3.id, "BC", gain=-2)
        relation = Relation(node1.id, node3.id, "対立")

        graph.add_edge(edge1)
        graph.add_edge(edge2)
        graph.add_relation(relation)

        elements = graph_to_cytoscape_elements(graph)

        assert len(elements) == 6  # ノード3個 + エッジ2個 + 関係1個

        # 要素タイプ別のカウント
        nodes = [e for e in elements if "source" not in e["data"]]
        edges_relations = [e for e in elements if "source" in e["data"]]

        assert len(nodes) == 3
        assert len(edges_relations) == 3


class TestCytoscapeToGraph:
    """Cytoscape elements → GraphData変換のテスト"""

    def test_empty_elements_conversion(self):
        """空の要素リストの変換テスト"""
        elements: list[dict[str, Any]] = []
        graph = cytoscape_elements_to_graph(elements, "Test Graph", "説明")

        assert graph.name == "Test Graph"
        assert graph.description == "説明"
        assert len(graph.nodes) == 0
        assert len(graph.edges) == 0
        assert len(graph.relations) == 0

    def test_nodes_only_conversion(self):
        """ノードのみの要素変換テスト"""
        elements = [
            {
                "data": {
                    "id": "node1",
                    "label": "テストノード1",
                    "description": "説明1",
                    "type": "special",
                },
                "classes": "node-special",
            },
            {
                "data": {"id": "node2", "label": "テストノード2", "description": "説明2", "type": "normal"},
                "classes": "node-normal",
            },
        ]

        graph = cytoscape_elements_to_graph(elements, "Node Test")

        assert len(graph.nodes) == 2
        assert len(graph.edges) == 0
        assert len(graph.relations) == 0

        # ノード1の確認
        node1 = graph.nodes["node1"]
        assert node1.name == "テストノード1"
        assert node1.description == "説明1"
        assert node1.type == "special"
        assert node1.id == "node1"

        # ノード2の確認
        node2 = graph.nodes["node2"]
        assert node2.name == "テストノード2"
        assert node2.description == "説明2"
        assert node2.type == "normal"
        assert node2.id == "node2"

    def test_edges_conversion(self):
        """エッジ変換のテスト"""
        elements = [
            {"data": {"id": "node1", "label": "A"}},
            {"data": {"id": "node2", "label": "B"}},
            {
                "data": {
                    "id": "edge1",
                    "source": "node1",
                    "target": "node2",
                    "label": "AB",
                    "gain": 5,
                    "description": "A to B",
                    "type": "directed",
                },
                "classes": "edge-directed",
            },
        ]

        graph = cytoscape_elements_to_graph(elements)

        assert len(graph.nodes) == 2
        assert len(graph.edges) == 1
        assert len(graph.relations) == 0

        edge = graph.edges[0]
        assert edge.id == "edge1"
        assert edge.from_node == "node1"
        assert edge.to_node == "node2"
        assert edge.name == "AB"
        assert edge.gain == 5
        assert edge.description == "A to B"

    def test_relations_conversion(self):
        """関係変換のテスト"""
        elements = [
            {"data": {"id": "node1", "label": "A"}},
            {"data": {"id": "node2", "label": "B"}},
            {
                "data": {
                    "id": "relation1",
                    "source": "node1",
                    "target": "node2",
                    "label": "conflict",
                    "description": "対立関係",
                    "type": "relation",
                },
                "classes": "edge-conflict",
            },
        ]

        graph = cytoscape_elements_to_graph(elements)

        assert len(graph.nodes) == 2
        assert len(graph.edges) == 0
        assert len(graph.relations) == 1

        relation = graph.relations[0]
        assert relation.id == "relation1"
        assert relation.node_a == "node1"
        assert relation.node_b == "node2"
        assert relation.type == "conflict"
        assert relation.description == "対立関係"

    def test_mixed_elements_conversion(self):
        """エッジと関係が混在する要素の変換テスト"""
        elements = [
            {"data": {"id": "node1", "label": "A"}},
            {"data": {"id": "node2", "label": "B"}},
            {"data": {"id": "node3", "label": "C"}},
            {
                "data": {
                    "id": "edge1",
                    "source": "node1",
                    "target": "node2",
                    "type": "directed",
                    "gain": 3,
                }
            },
            {
                "data": {
                    "id": "relation1",
                    "source": "node2",
                    "target": "node3",
                    "type": "relation",
                    "label": "conflict",
                }
            },
        ]

        graph = cytoscape_elements_to_graph(elements)

        assert len(graph.nodes) == 3
        assert len(graph.edges) == 1
        assert len(graph.relations) == 1

    def test_missing_data_handling(self):
        """データが不完全な要素の変換テスト"""
        elements = [
            {"data": {"id": "node1"}},  # label未指定
            {
                "data": {
                    "id": "edge1",
                    "source": "node1",
                    "target": "node1",  # 自己ループ
                    "type": "directed"
                    # gain, label, description未指定
                }
            },
        ]

        graph = cytoscape_elements_to_graph(elements)

        assert len(graph.nodes) == 1
        assert len(graph.edges) == 1

        # デフォルト値での作成確認
        node = list(graph.nodes.values())[0]
        assert node.name == ""  # デフォルト
        assert node.description == ""
        assert node.type == "normal"

        edge = graph.edges[0]
        assert edge.name == ""  # デフォルト
        assert edge.gain == 0  # デフォルト
        assert edge.description == ""


class TestRoundTripConversion:
    """往復変換（GraphData ⇄ Cytoscape）のテスト"""

    def test_simple_round_trip(self):
        """シンプルなグラフの往復変換テスト"""
        # オリジナルグラフ作成
        original_graph = GraphData("Round Trip Test", "往復テスト")
        node1 = Node("ノード1", "説明1", "special")
        node2 = Node("ノード2", "説明2")
        original_graph.add_node(node1)
        original_graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "エッジ1", "エッジ説明", 7)
        original_graph.add_edge(edge)

        relation = Relation(node1.id, node2.id, "対立")
        original_graph.add_relation(relation)

        # GraphData → Cytoscape → GraphData
        elements = graph_to_cytoscape_elements(original_graph)
        restored_graph = cytoscape_elements_to_graph(
            elements, original_graph.name, original_graph.description
        )

        # 検証
        assert restored_graph.name == original_graph.name
        assert restored_graph.description == original_graph.description
        assert len(restored_graph.nodes) == len(original_graph.nodes)
        assert len(restored_graph.edges) == len(original_graph.edges)
        assert len(restored_graph.relations) == len(original_graph.relations)

        # ノードの詳細比較（IDベースで比較）
        for node_id, original_node in original_graph.nodes.items():
            restored_node = restored_graph.nodes[node_id]
            assert restored_node.name == original_node.name
            assert restored_node.description == original_node.description
            assert restored_node.type == original_node.type

        # エッジの詳細比較
        original_edge = original_graph.edges[0]
        restored_edge = restored_graph.edges[0]
        assert restored_edge.from_node == original_edge.from_node
        assert restored_edge.to_node == original_edge.to_node
        assert restored_edge.name == original_edge.name
        assert restored_edge.gain == original_edge.gain

        # 関係の詳細比較
        original_relation = original_graph.relations[0]
        restored_relation = restored_graph.relations[0]
        assert restored_relation.node_a == original_relation.node_a
        assert restored_relation.node_b == original_relation.node_b
        assert restored_relation.type == original_relation.type


class TestStylesheet:
    """スタイルシート生成のテスト"""

    def test_stylesheet_generation(self):
        """スタイルシート生成のテスト"""
        stylesheet = get_cytoscape_stylesheet()

        assert isinstance(stylesheet, list)
        assert len(stylesheet) > 0

        # 基本的なセレクタの存在確認
        selectors = [style["selector"] for style in stylesheet]
        assert "node" in selectors
        assert "edge" in selectors
        assert ".edge-directed" in selectors
        assert ".edge-conflict" in selectors
        assert ":selected" in selectors

    def test_stylesheet_structure(self):
        """スタイルシート構造のテスト"""
        stylesheet = get_cytoscape_stylesheet()

        for style in stylesheet:
            assert "selector" in style
            assert "style" in style
            assert isinstance(style["style"], dict)


class TestSampleGraph:
    """サンプルグラフ作成のテスト"""

    def test_sample_graph_creation(self):
        """サンプルグラフ作成のテスト"""
        graph = create_sample_graph()

        assert isinstance(graph, GraphData)
        assert graph.name == "Sample Graph"
        assert graph.description == "テスト用のサンプルグラフ"
        assert len(graph.nodes) > 0
        assert len(graph.edges) > 0
        assert len(graph.relations) > 0

    def test_sample_graph_validity(self):
        """サンプルグラフの有効性テスト"""
        graph = create_sample_graph()

        # すべてのエッジが有効なノードを参照していることを確認
        node_ids = set(graph.nodes.keys())
        for edge in graph.edges:
            assert edge.from_node in node_ids
            assert edge.to_node in node_ids

        # すべての関係が有効なノードを参照していることを確認
        for relation in graph.relations:
            assert relation.node_a in node_ids
            assert relation.node_b in node_ids

    def test_sample_graph_cytoscape_conversion(self):
        """サンプルグラフのCytoscape変換テスト"""
        graph = create_sample_graph()
        elements = graph_to_cytoscape_elements(graph)

        assert len(elements) > 0

        # ノードとエッジ/関係が適切に含まれているか確認
        nodes = [e for e in elements if "source" not in e["data"]]
        edges_relations = [e for e in elements if "source" in e["data"]]

        assert len(nodes) == len(graph.nodes)
        assert len(edges_relations) == len(graph.edges) + len(graph.relations)


class TestEmptyGraphFeatures:
    """空グラフ作成機能のテスト"""

    def test_create_empty_graph(self):
        """空グラフ作成のテスト"""
        graph = create_empty_graph()

        # 基本属性の確認
        assert isinstance(graph, GraphData)
        assert isinstance(graph.name, str)
        assert graph.name.startswith("新規グラフ_")
        assert graph.description == ""

        # 空であることを確認
        assert len(graph.nodes) == 0
        assert len(graph.edges) == 0
        assert len(graph.relations) == 0

        # IDが適切に設定されていることを確認
        assert isinstance(graph.id, str)
        assert len(graph.id) > 0

    def test_create_empty_graph_cytoscape_conversion(self):
        """空グラフのCytoscape変換テスト"""
        graph = create_empty_graph()
        elements = graph_to_cytoscape_elements(graph)

        # 空のelementsが返されることを確認
        assert isinstance(elements, list)
        assert len(elements) == 0


class TestEdgeGainColoring:
    """エッジのgain値による色分け機能のテスト"""

    def test_gain_zero_edge_class(self):
        """gain=0のエッジクラステスト"""
        graph = GraphData("Gain Zero Test")
        node1 = Node("A")
        node2 = Node("B")
        graph.add_node(node1)
        graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "Zero Edge", "gain=0のエッジ", 0)
        graph.add_edge(edge)

        elements = graph_to_cytoscape_elements(graph)
        edge_elem = next(e for e in elements if e["data"]["id"] == edge.id)

        assert edge_elem["classes"] == "edge-directed edge-gain-zero"

    def test_gain_positive_edge_class(self):
        """gain>0のエッジクラステスト"""
        graph = GraphData("Gain Positive Test")
        node1 = Node("A")
        node2 = Node("B")
        graph.add_node(node1)
        graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "Positive Edge", "gain>0のエッジ", 5)
        graph.add_edge(edge)

        elements = graph_to_cytoscape_elements(graph)
        edge_elem = next(e for e in elements if e["data"]["id"] == edge.id)

        assert edge_elem["classes"] == "edge-directed edge-gain-positive"

    def test_gain_negative_edge_class(self):
        """gain<0のエッジクラステスト"""
        graph = GraphData("Gain Negative Test")
        node1 = Node("A")
        node2 = Node("B")
        graph.add_node(node1)
        graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "Negative Edge", "gain<0のエッジ", -3)
        graph.add_edge(edge)

        elements = graph_to_cytoscape_elements(graph)
        edge_elem = next(e for e in elements if e["data"]["id"] == edge.id)

        assert edge_elem["classes"] == "edge-directed edge-gain-negative"

    def test_mixed_gain_edges(self):
        """異なるgain値のエッジが混在する場合のテスト"""
        graph = GraphData("Mixed Gain Test")
        node1 = Node("A")
        node2 = Node("B")
        node3 = Node("C")
        node4 = Node("D")

        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)
        graph.add_node(node4)

        edge_zero = Edge(node1.id, node2.id, "Zero", gain=0)
        edge_positive = Edge(node2.id, node3.id, "Positive", gain=10)
        edge_negative = Edge(node3.id, node4.id, "Negative", gain=-5)

        graph.add_edge(edge_zero)
        graph.add_edge(edge_positive)
        graph.add_edge(edge_negative)

        elements = graph_to_cytoscape_elements(graph)

        # gain=0のエッジ
        zero_elem = next(e for e in elements if e["data"]["id"] == edge_zero.id)
        assert zero_elem["classes"] == "edge-directed edge-gain-zero"

        # gain>0のエッジ
        positive_elem = next(e for e in elements if e["data"]["id"] == edge_positive.id)
        assert positive_elem["classes"] == "edge-directed edge-gain-positive"

        # gain<0のエッジ
        negative_elem = next(e for e in elements if e["data"]["id"] == edge_negative.id)
        assert negative_elem["classes"] == "edge-directed edge-gain-negative"

    def test_gain_color_stylesheet(self):
        """gain色分けスタイルシートのテスト"""
        stylesheet = get_cytoscape_stylesheet()

        # gain値別のセレクタが含まれているか確認
        selectors = [style["selector"] for style in stylesheet]

        assert ".edge-gain-zero" in selectors
        assert ".edge-gain-positive" in selectors
        assert ".edge-gain-negative" in selectors

        # 各スタイルの色設定を確認
        zero_style = next(s for s in stylesheet if s["selector"] == ".edge-gain-zero")
        positive_style = next(s for s in stylesheet if s["selector"] == ".edge-gain-positive")
        negative_style = next(s for s in stylesheet if s["selector"] == ".edge-gain-negative")

        # 黒色（zero）
        assert zero_style["style"]["line-color"] == "#2c3e50"
        assert zero_style["style"]["target-arrow-color"] == "#2c3e50"
        assert zero_style["style"]["color"] == "#2c3e50"

        # 緑色（positive）
        assert positive_style["style"]["line-color"] == "#27ae60"
        assert positive_style["style"]["target-arrow-color"] == "#27ae60"
        assert positive_style["style"]["color"] == "#27ae60"

        # 赤色（negative）
        assert negative_style["style"]["line-color"] == "#e74c3c"
        assert negative_style["style"]["target-arrow-color"] == "#e74c3c"
        assert negative_style["style"]["color"] == "#e74c3c"
