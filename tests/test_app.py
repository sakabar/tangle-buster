"""
アプリケーションテスト

Dashアプリケーションの基本的なテスト
"""


from src.app import app
from src.converter import create_empty_graph, create_sample_graph, graph_to_cytoscape_elements


class TestApp:
    """Dashアプリケーションの基本テスト"""

    def test_app_creation(self):
        """アプリケーション作成のテスト"""
        assert app is not None
        assert app.title == "Tangle Buster - 有向グラフ可視化ツール"

    def test_app_layout_exists(self):
        """レイアウトの存在確認テスト"""
        assert app.layout is not None

    def test_app_server(self):
        """サーバー取得のテスト"""
        server = app.server
        assert server is not None


class TestSampleGraphIntegration:
    """サンプルグラフとアプリケーションの統合テスト"""

    def test_sample_graph_elements(self):
        """サンプルグラフの要素生成テスト"""
        sample_graph = create_sample_graph()
        elements = graph_to_cytoscape_elements(sample_graph)

        assert len(elements) > 0

        # ノードとエッジの存在確認
        nodes = [e for e in elements if "source" not in e["data"]]
        edges = [e for e in elements if "source" in e["data"]]

        assert len(nodes) > 0
        assert len(edges) > 0

    def test_sample_graph_structure(self):
        """サンプルグラフ構造の確認テスト"""
        sample_graph = create_sample_graph()

        # 基本的な構造確認
        assert len(sample_graph.nodes) >= 3  # 最低3つのノード
        assert len(sample_graph.edges) >= 3  # 最低3つのエッジ

        # グラフ名と説明の確認
        assert sample_graph.name == "Sample Graph"
        assert "サンプル" in sample_graph.description


class TestAppConfiguration:
    """アプリケーション設定のテスト"""

    def test_app_config(self):
        """アプリケーション設定の確認"""
        # Dashアプリの基本設定確認
        assert hasattr(app, "layout")
        assert hasattr(app, "server")
        assert hasattr(app, "title")


class TestGraphManagementButtons:
    """グラフ管理ボタンの動作テスト"""

    def test_new_graph_button_creates_empty_graph(self):
        """「新規グラフ」ボタンが空グラフを作成することをテスト"""
        empty_graph = create_empty_graph()

        # 「新規グラフ」ボタンで作成されるグラフの構造確認
        assert isinstance(empty_graph.name, str)
        assert empty_graph.name.startswith("新規グラフ_")
        assert len(empty_graph.nodes) == 0
        assert len(empty_graph.edges) == 0
        assert len(empty_graph.relations) == 0

    def test_new_graph_button_cytoscape_integration(self):
        """「新規グラフ」ボタンで作成したグラフのCytoscape統合テスト"""
        empty_graph = create_empty_graph()
        elements = graph_to_cytoscape_elements(empty_graph)

        # 新規作成グラフは空のelementsリストになることを確認
        assert isinstance(elements, list)
        assert len(elements) == 0

    def test_graph_type_differences(self):
        """サンプルグラフと新規作成グラフの構造違いテスト"""
        sample_graph = create_sample_graph()
        empty_graph = create_empty_graph()

        # サンプルグラフは初期データを持つ
        assert len(sample_graph.nodes) > 0
        assert len(sample_graph.edges) > 0

        # 新規作成グラフは要素を持たない
        assert len(empty_graph.nodes) == 0
        assert len(empty_graph.edges) == 0
        assert len(empty_graph.relations) == 0


class TestEdgeCreationWithEmptyName:
    """空のエッジ名でのエッジ作成テスト"""

    def test_edge_creation_with_empty_name(self):
        """空のエッジ名でエッジが作成できることをテスト"""
        from src.core import Edge, GraphData, Node

        # テスト用のグラフとノードを作成
        graph = GraphData("Test Graph")
        node1 = Node("Node1")
        node2 = Node("Node2")
        graph.add_node(node1)
        graph.add_node(node2)

        # 空のエッジ名でエッジを作成
        edge = Edge(node1.id, node2.id, "", "", 0)
        graph.add_edge(edge)

        # エッジが正常に追加されたことを確認
        assert len(graph.edges) == 1
        assert graph.edges[0].name == ""
        assert graph.edges[0].from_node == node1.id
        assert graph.edges[0].to_node == node2.id

    def test_edge_creation_with_none_name(self):
        """None のエッジ名でもエッジが作成できることをテスト"""
        from src.core import Edge, GraphData, Node

        # テスト用のグラフとノードを作成
        graph = GraphData("Test Graph")
        node1 = Node("Node1")
        node2 = Node("Node2")
        graph.add_node(node1)
        graph.add_node(node2)

        # None のエッジ名でエッジを作成（app.pyで name or "" により空文字列になる）
        edge = Edge(node1.id, node2.id, None or "", "", 0)
        graph.add_edge(edge)

        # エッジが正常に追加されたことを確認
        assert len(graph.edges) == 1
        assert graph.edges[0].name == ""
        assert graph.edges[0].from_node == node1.id
        assert graph.edges[0].to_node == node2.id


# 注意: より詳細なUIテストやコールバックテストは、
# dash.testing.application_runners を使用することで可能ですが、
# ここでは基本的なテストのみ実装しています
