"""
コアクラスのテスト

Node, Edge, Relation, GraphData の単体テスト
"""

import json
import os
import tempfile
import uuid

import pytest

from src.core import (
    Edge,
    GraphData,
    Node,
    Relation,
    detect_cycles_with_gain,
    get_conflicts,
    load_all_graphs_from_directory,
    load_graph_from_file,
    save_graph_to_file,
)


class TestNode:
    """Node クラスのテスト"""

    def test_node_creation(self):
        """ノード作成のテスト"""
        node = Node("テストノード", "説明")

        assert node.name == "テストノード"
        assert node.description == "説明"
        assert node.type == "normal"
        assert isinstance(node.id, str)
        assert len(node.id) == 36  # UUID4 形式

    def test_node_creation_with_type(self):
        """ノード作成（タイプ指定）のテスト"""
        node = Node("テストノード", "説明", "special")

        assert node.type == "special"

    def test_node_creation_minimal(self):
        """最小構成でのノード作成テスト"""
        node = Node("テストノード")

        assert node.name == "テストノード"
        assert node.description == ""
        assert node.type == "normal"

    def test_node_to_dict(self):
        """to_dict メソッドのテスト"""
        node = Node("テストノード", "説明", "special")
        data = node.to_dict()

        assert data["name"] == "テストノード"
        assert data["description"] == "説明"
        assert data["type"] == "special"
        assert "id" in data

    def test_node_from_dict(self):
        """from_dict メソッドのテスト"""
        original_node = Node("テストノード", "説明", "special")
        data = original_node.to_dict()
        restored_node = Node.from_dict(data)

        assert restored_node.id == original_node.id
        assert restored_node.name == original_node.name
        assert restored_node.description == original_node.description
        assert restored_node.type == original_node.type


class TestEdge:
    """Edge クラスのテスト"""

    def test_edge_creation(self):
        """エッジ作成のテスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        edge = Edge(node1_id, node2_id, "テストエッジ", "説明", 5)

        assert edge.from_node == node1_id
        assert edge.to_node == node2_id
        assert edge.name == "テストエッジ"
        assert edge.description == "説明"
        assert edge.gain == 5
        assert isinstance(edge.id, str)
        assert len(edge.id) == 36

    def test_edge_creation_minimal(self):
        """最小構成でのエッジ作成テスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        edge = Edge(node1_id, node2_id, "テストエッジ")

        assert edge.description == ""
        assert edge.gain == 0

    def test_edge_to_dict(self):
        """to_dict メソッドのテスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        edge = Edge(node1_id, node2_id, "テストエッジ", "説明", 5)
        data = edge.to_dict()

        assert data["from_node"] == node1_id
        assert data["to_node"] == node2_id
        assert data["name"] == "テストエッジ"
        assert data["description"] == "説明"
        assert data["gain"] == 5
        assert "id" in data

    def test_edge_from_dict(self):
        """from_dict メソッドのテスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        original_edge = Edge(node1_id, node2_id, "テストエッジ", "説明", 5)
        data = original_edge.to_dict()
        restored_edge = Edge.from_dict(data)

        assert restored_edge.id == original_edge.id
        assert restored_edge.from_node == original_edge.from_node
        assert restored_edge.to_node == original_edge.to_node
        assert restored_edge.name == original_edge.name
        assert restored_edge.description == original_edge.description
        assert restored_edge.gain == original_edge.gain


class TestRelation:
    """Relation クラスのテスト"""

    def test_relation_creation(self):
        """関係作成のテスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        relation = Relation(node1_id, node2_id, "対立関係")

        assert relation.node_a == node1_id
        assert relation.node_b == node2_id
        assert relation.type == "conflict"
        assert relation.description == "対立関係"
        assert isinstance(relation.id, str)
        assert len(relation.id) == 36

    def test_relation_creation_minimal(self):
        """最小構成での関係作成テスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        relation = Relation(node1_id, node2_id)

        assert relation.description == ""
        assert relation.type == "conflict"

    def test_relation_to_dict(self):
        """to_dict メソッドのテスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        relation = Relation(node1_id, node2_id, "対立関係")
        data = relation.to_dict()

        assert data["node_a"] == node1_id
        assert data["node_b"] == node2_id
        assert data["type"] == "conflict"
        assert data["description"] == "対立関係"
        assert "id" in data

    def test_relation_from_dict(self):
        """from_dict メソッドのテスト"""
        node1_id = str(uuid.uuid4())
        node2_id = str(uuid.uuid4())
        original_relation = Relation(node1_id, node2_id, "対立関係")
        data = original_relation.to_dict()
        restored_relation = Relation.from_dict(data)

        assert restored_relation.id == original_relation.id
        assert restored_relation.node_a == original_relation.node_a
        assert restored_relation.node_b == original_relation.node_b
        assert restored_relation.type == original_relation.type
        assert restored_relation.description == original_relation.description


class TestGraphData:
    """GraphData クラスのテスト"""

    def test_graph_creation(self):
        """グラフ作成のテスト"""
        graph = GraphData("テストグラフ", "説明")

        assert graph.name == "テストグラフ"
        assert graph.description == "説明"
        assert isinstance(graph.id, str)
        assert len(graph.id) == 36
        assert len(graph.nodes) == 0
        assert len(graph.edges) == 0
        assert len(graph.relations) == 0

    def test_add_node(self):
        """ノード追加のテスト"""
        graph = GraphData("テストグラフ")
        node = Node("テストノード")

        graph.add_node(node)

        assert len(graph.nodes) == 1
        assert node.id in graph.nodes
        assert graph.nodes[node.id] == node

    def test_add_edge_valid(self):
        """有効なエッジ追加のテスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        graph.add_node(node1)
        graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "テストエッジ")
        graph.add_edge(edge)

        assert len(graph.edges) == 1
        assert graph.edges[0] == edge

    def test_add_edge_invalid(self):
        """無効なエッジ追加のテスト（存在しないノード）"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        graph.add_node(node1)

        # 存在しないノードIDを使用
        invalid_node_id = str(uuid.uuid4())
        edge = Edge(node1.id, invalid_node_id, "無効エッジ")

        with pytest.raises(ValueError, match="エッジの始点または終点のノードが存在しません"):
            graph.add_edge(edge)

    def test_add_duplicate_edge(self):
        """重複エッジ追加の制限テスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        graph.add_node(node1)
        graph.add_node(node2)

        # 最初のエッジを追加
        edge1 = Edge(node1.id, node2.id, "エッジ1")
        graph.add_edge(edge1)

        # 同じ方向の重複エッジを追加しようとする
        edge2 = Edge(node1.id, node2.id, "エッジ2")

        with pytest.raises(ValueError, match="同じノード間に既にエッジが存在します"):
            graph.add_edge(edge2)

        # エッジが1つだけ追加されていることを確認
        assert len(graph.edges) == 1
        assert graph.edges[0] == edge1

    def test_add_reverse_edge_allowed(self):
        """逆方向エッジの追加は許可されることをテスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        graph.add_node(node1)
        graph.add_node(node2)

        # A -> B のエッジを追加
        edge1 = Edge(node1.id, node2.id, "エッジ1")
        graph.add_edge(edge1)

        # B -> A のエッジ（逆方向）を追加
        edge2 = Edge(node2.id, node1.id, "エッジ2")
        graph.add_edge(edge2)

        # 両方のエッジが追加されていることを確認
        assert len(graph.edges) == 2
        assert edge1 in graph.edges
        assert edge2 in graph.edges

    def test_add_relation_valid(self):
        """有効な関係追加のテスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        graph.add_node(node1)
        graph.add_node(node2)

        relation = Relation(node1.id, node2.id, "対立")
        graph.add_relation(relation)

        assert len(graph.relations) == 1
        assert graph.relations[0] == relation

    def test_add_relation_invalid(self):
        """無効な関係追加のテスト（存在しないノード）"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        graph.add_node(node1)

        # 存在しないノードIDを使用
        invalid_node_id = str(uuid.uuid4())
        relation = Relation(node1.id, invalid_node_id, "無効関係")

        with pytest.raises(ValueError, match="関係の対象ノードが存在しません"):
            graph.add_relation(relation)

    def test_remove_node(self):
        """ノード削除のテスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        node3 = Node("ノード3")
        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)

        # エッジと関係を追加
        edge1 = Edge(node1.id, node2.id, "エッジ1")
        edge2 = Edge(node2.id, node3.id, "エッジ2")
        relation = Relation(node1.id, node3.id, "関係")
        graph.add_edge(edge1)
        graph.add_edge(edge2)
        graph.add_relation(relation)

        # node1を削除
        graph.remove_node(node1.id)

        assert len(graph.nodes) == 2
        assert node1.id not in graph.nodes
        assert len(graph.edges) == 1  # edge1が削除される
        assert graph.edges[0] == edge2
        assert len(graph.relations) == 0  # relationが削除される

    def test_remove_nonexistent_node(self):
        """存在しないノード削除のテスト"""
        graph = GraphData("テストグラフ")
        invalid_id = str(uuid.uuid4())

        with pytest.raises(ValueError, match="指定されたノードが存在しません"):
            graph.remove_node(invalid_id)

    def test_remove_edge(self):
        """エッジ削除のテスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        graph.add_node(node1)
        graph.add_node(node2)

        edge1 = Edge(node1.id, node2.id, "エッジ1")
        edge2 = Edge(node2.id, node1.id, "エッジ2")
        graph.add_edge(edge1)
        graph.add_edge(edge2)

        graph.remove_edge(edge1.id)

        assert len(graph.edges) == 1
        assert graph.edges[0] == edge2

    def test_remove_relation(self):
        """関係削除のテスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        graph.add_node(node1)
        graph.add_node(node2)

        relation1 = Relation(node1.id, node2.id, "関係1")
        relation2 = Relation(node2.id, node1.id, "関係2")
        graph.add_relation(relation1)
        graph.add_relation(relation2)

        graph.remove_relation(relation1.id)

        assert len(graph.relations) == 1
        assert graph.relations[0] == relation2

    def test_to_networkx(self):
        """NetworkX変換のテスト"""
        graph = GraphData("テストグラフ")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        graph.add_node(node1)
        graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "エッジ", "説明", 5)
        graph.add_edge(edge)

        nx_graph = graph.to_networkx()

        assert len(nx_graph.nodes) == 2
        assert len(nx_graph.edges) == 1
        assert node1.id in nx_graph.nodes
        assert node2.id in nx_graph.nodes
        assert nx_graph.has_edge(node1.id, node2.id)
        assert nx_graph[node1.id][node2.id]["gain"] == 5

    def test_to_dict(self):
        """辞書変換のテスト"""
        graph = GraphData("テストグラフ", "説明")
        node = Node("ノード")
        graph.add_node(node)

        data = graph.to_dict()

        assert data["schema_version"] == "1.0.0"
        assert data["name"] == "テストグラフ"
        assert data["description"] == "説明"
        assert "id" in data
        assert len(data["nodes"]) == 1
        assert node.id in data["nodes"]

    def test_from_dict(self):
        """辞書復元のテスト"""
        original_graph = GraphData("テストグラフ", "説明")
        node1 = Node("ノード1")
        node2 = Node("ノード2")
        original_graph.add_node(node1)
        original_graph.add_node(node2)

        edge = Edge(node1.id, node2.id, "エッジ", "説明", 5)
        relation = Relation(node1.id, node2.id, "対立")
        original_graph.add_edge(edge)
        original_graph.add_relation(relation)

        data = original_graph.to_dict()
        restored_graph = GraphData.from_dict(data)

        assert restored_graph.name == original_graph.name
        assert restored_graph.description == original_graph.description
        assert len(restored_graph.nodes) == len(original_graph.nodes)
        assert len(restored_graph.edges) == len(original_graph.edges)
        assert len(restored_graph.relations) == len(original_graph.relations)


class TestAnalysisFunctions:
    """解析機能のテスト"""

    def test_detect_cycles_simple(self):
        """シンプルなサイクル検出のテスト"""
        graph = GraphData("サイクルテスト")
        node1 = Node("A")
        node2 = Node("B")
        node3 = Node("C")
        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)

        # A -> B -> C -> A のサイクルを作成
        edge1 = Edge(node1.id, node2.id, "AB", gain=1)
        edge2 = Edge(node2.id, node3.id, "BC", gain=2)
        edge3 = Edge(node3.id, node1.id, "CA", gain=3)
        graph.add_edge(edge1)
        graph.add_edge(edge2)
        graph.add_edge(edge3)

        cycles = detect_cycles_with_gain(graph)

        assert len(cycles) == 1
        cycle = cycles[0]
        assert len(cycle["nodes"]) == 3
        assert cycle["gain_total"] == 6  # 1 + 2 + 3
        assert len(cycle["edges"]) == 3

    def test_detect_cycles_no_cycle(self):
        """サイクルなしのテスト"""
        graph = GraphData("非サイクルテスト")
        node1 = Node("A")
        node2 = Node("B")
        node3 = Node("C")
        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)

        # A -> B -> C（サイクルなし）
        edge1 = Edge(node1.id, node2.id, "AB")
        edge2 = Edge(node2.id, node3.id, "BC")
        graph.add_edge(edge1)
        graph.add_edge(edge2)

        cycles = detect_cycles_with_gain(graph)

        assert len(cycles) == 0

    def test_get_conflicts(self):
        """対立関係抽出のテスト"""
        graph = GraphData("対立テスト")
        node1 = Node("A")
        node2 = Node("B")
        node3 = Node("C")
        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)

        # 対立関係を追加
        conflict1 = Relation(node1.id, node2.id, "対立1")
        conflict2 = Relation(node2.id, node3.id, "対立2")
        graph.add_relation(conflict1)
        graph.add_relation(conflict2)

        conflicts = get_conflicts(graph)

        assert len(conflicts) == 2
        assert conflict1 in conflicts
        assert conflict2 in conflicts

    def test_get_conflicts_empty(self):
        """対立関係なしのテスト"""
        graph = GraphData("対立なしテスト")
        conflicts = get_conflicts(graph)
        assert len(conflicts) == 0


class TestFileOperations:
    """ファイル保存・読み込み機能のテスト"""

    def test_save_and_load_graph(self):
        """グラフ保存・読み込みテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # テストグラフを作成
            graph = GraphData("テストグラフ", "保存テスト用")
            node1 = Node("ノード1")
            node2 = Node("ノード2")
            graph.add_node(node1)
            graph.add_node(node2)

            edge = Edge(node1.id, node2.id, "テストエッジ", "説明", 10)
            relation = Relation(node1.id, node2.id, "対立関係")
            graph.add_edge(edge)
            graph.add_relation(relation)

            # ファイルに保存
            saved_path = save_graph_to_file(graph, temp_dir)
            assert os.path.exists(saved_path)
            assert saved_path.endswith(".json")

            # ファイルから読み込み
            loaded_graph = load_graph_from_file(saved_path)

            # 内容が一致することを確認
            assert loaded_graph.name == graph.name
            assert loaded_graph.description == graph.description
            assert len(loaded_graph.nodes) == len(graph.nodes)
            assert len(loaded_graph.edges) == len(graph.edges)
            assert len(loaded_graph.relations) == len(graph.relations)

    def test_load_all_graphs_from_directory(self):
        """ディレクトリからの全グラフ読み込みテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # 複数のグラフファイルを作成
            graph1 = GraphData("グラフ1")
            graph1.add_node(Node("ノードA"))

            graph2 = GraphData("グラフ2")
            graph2.add_node(Node("ノードB"))

            # 保存
            path1 = save_graph_to_file(graph1, temp_dir)
            path2 = save_graph_to_file(graph2, temp_dir)

            # 全て読み込み
            all_graphs = load_all_graphs_from_directory(temp_dir)

            assert len(all_graphs) == 2
            # ファイル名をキーとして格納されている
            filename1 = os.path.basename(path1)
            filename2 = os.path.basename(path2)
            assert filename1 in all_graphs
            assert filename2 in all_graphs

    def test_load_all_graphs_empty_directory(self):
        """空ディレクトリからの読み込みテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            all_graphs = load_all_graphs_from_directory(temp_dir)
            assert len(all_graphs) == 0

    def test_load_all_graphs_nonexistent_directory(self):
        """存在しないディレクトリからの読み込みテスト"""
        all_graphs = load_all_graphs_from_directory("nonexistent_directory")
        assert len(all_graphs) == 0

    def test_json_file_format(self):
        """JSONファイルの形式テスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            graph = GraphData("形式テスト")
            node = Node("テストノード")
            graph.add_node(node)

            saved_path = save_graph_to_file(graph, temp_dir)

            # JSONとして読み込める
            with open(saved_path, encoding="utf-8") as f:
                data = json.load(f)

            # スキーマバージョンが含まれている
            assert "schema_version" in data
            assert data["schema_version"] == "1.0.0"

            # 必要なフィールドが含まれている
            assert "id" in data
            assert "name" in data
            assert "nodes" in data
            assert "edges" in data
            assert "relations" in data

    def test_save_graph_id_matches_filename(self):
        """グラフIDとファイル名のIDが一致することをテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            graph = GraphData("IDテスト")
            saved_path = save_graph_to_file(graph, temp_dir)

            # ファイル名からIDを取得
            filename = os.path.basename(saved_path)
            filename_id = filename.replace(".json", "")

            # JSONファイルからIDを取得
            with open(saved_path, encoding="utf-8") as f:
                data = json.load(f)
            json_id = data["id"]

            # IDが一致することを確認
            assert filename_id == json_id, f"ファイル名ID: {filename_id}, JSON内ID: {json_id}"
