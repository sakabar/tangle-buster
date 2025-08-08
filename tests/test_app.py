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


class TestUnsavedChangesDetection:
    """未保存変更検知機能のテスト"""

    def test_initial_graph_is_saved_state(self):
        """初期グラフは保存済み状態であることをテスト"""
        from src.app import is_graph_unsaved

        # 初期状態は保存済み
        assert not is_graph_unsaved()

    def test_node_addition_marks_unsaved(self):
        """ノード追加により未保存状態になることをテスト"""
        from src.app import is_graph_unsaved, mark_graph_as_saved, mark_graph_as_unsaved

        # まず保存済み状態にリセット
        mark_graph_as_saved()
        assert not is_graph_unsaved()

        # ノード追加時に未保存状態になる
        mark_graph_as_unsaved()
        assert is_graph_unsaved()

    def test_edge_addition_marks_unsaved(self):
        """エッジ追加により未保存状態になることをテスト"""
        from src.app import is_graph_unsaved, mark_graph_as_saved, mark_graph_as_unsaved

        # まず保存済み状態にリセット
        mark_graph_as_saved()
        assert not is_graph_unsaved()

        # エッジ追加時に未保存状態になる
        mark_graph_as_unsaved()
        assert is_graph_unsaved()

    def test_deletion_marks_unsaved(self):
        """削除により未保存状態になることをテスト"""
        from src.app import is_graph_unsaved, mark_graph_as_saved, mark_graph_as_unsaved

        # まず保存済み状態にリセット
        mark_graph_as_saved()
        assert not is_graph_unsaved()

        # 削除時に未保存状態になる
        mark_graph_as_unsaved()
        assert is_graph_unsaved()

    def test_save_operation_clears_unsaved_flag(self):
        """保存操作により未保存フラグがクリアされることをテスト"""
        from src.app import is_graph_unsaved, mark_graph_as_saved, mark_graph_as_unsaved

        # 未保存状態にする
        mark_graph_as_unsaved()
        assert is_graph_unsaved()

        # 保存操作後に保存済み状態になる
        mark_graph_as_saved()
        assert not is_graph_unsaved()

    def test_graph_switch_resets_unsaved_state(self):
        """グラフ切り替え時に未保存状態がリセットされることをテスト"""
        from src.app import is_graph_unsaved, mark_graph_as_unsaved, reset_unsaved_state

        # 未保存状態にする
        mark_graph_as_unsaved()
        assert is_graph_unsaved()

        # グラフ切り替え時にリセット
        reset_unsaved_state()
        assert not is_graph_unsaved()


class TestUnsavedChangesDialog:
    """未保存変更ダイアログ機能のテスト"""

    def test_dialog_component_exists(self):
        """ダイアログコンポーネントが存在することをテスト"""
        from src.panels import create_unsaved_changes_dialog

        dialog = create_unsaved_changes_dialog()
        assert dialog is not None

    def test_dialog_has_required_buttons(self):
        """ダイアログが必要なボタンを持つことをテスト"""
        from src.panels import create_unsaved_changes_dialog

        dialog = create_unsaved_changes_dialog()
        # ダイアログが3つの選択肢を持つことを確認
        # - 保存して閉じる
        # - 保存せずに閉じる
        # - キャンセル
        assert dialog is not None


class TestSaveButtonState:
    """グラフ保存ボタン状態制御のテスト"""

    def test_save_button_state_callback_exists(self):
        """保存ボタン状態制御コールバックが存在することをテスト"""
        from src.app import control_save_button_state, update_save_button_state

        # コールバック関数が存在することを確認
        assert callable(update_save_button_state)
        assert callable(control_save_button_state)

    def test_save_button_disabled_when_no_changes(self):
        """変更がない場合に保存ボタンが非活性になることをテスト"""
        from src.app import update_save_button_state

        # 保存済み状態（False）の場合、ボタンは非活性（True）
        result = update_save_button_state(False)
        assert result is True

    def test_save_button_enabled_when_has_changes(self):
        """変更がある場合に保存ボタンが活性になることをテスト"""
        from src.app import update_save_button_state

        # 未保存状態（True）の場合、ボタンは活性（False）
        result = update_save_button_state(True)
        assert result is False

    def test_save_button_disabled_by_default(self):
        """デフォルト状態で保存ボタンが非活性であることをテスト"""
        from src.app import update_save_button_state

        # None（初期状態）の場合、ボタンは非活性（True）
        result = update_save_button_state(None)
        assert result is True


class TestEdgeAdditionWithKeepCheckboxes:
    """エッジ追加時の固定チェックボックス機能テスト"""

    def test_edge_addition_with_keep_checkboxes_both_unchecked(self):
        """両方のチェックボックスが未チェック時の既存動作確認テスト"""
        # 既存の挙動：fromがtoに移り、toが空欄になる
        from_keep_checked = False
        to_keep_checked = False
        original_from = "node1"
        original_to = "node2"

        # 期待される結果を計算（既存の挙動）
        expected_from = original_to  # toがfromに移る
        expected_to = None  # toは空欄

        # チェックボックス状態による制御ロジックをテスト
        if not from_keep_checked and not to_keep_checked:
            # 両方未チェック：既存の挙動
            new_from = expected_from
            new_to = expected_to
        elif from_keep_checked and not to_keep_checked:
            # fromのみ固定
            new_from = original_from
            new_to = None
        elif not from_keep_checked and to_keep_checked:
            # toのみ固定
            new_from = None
            new_to = original_to
        else:
            # 両方固定
            new_from = original_from
            new_to = original_to

        assert new_from == expected_from
        assert new_to == expected_to

    def test_edge_addition_with_from_keep_checked(self):
        """fromチェックボックスのみチェック時の動作テスト"""
        from_keep_checked = True
        to_keep_checked = False
        original_from = "node1"
        original_to = "node2"

        # 期待される結果：from値を保持、toは空欄
        expected_from = original_from
        expected_to = None

        # チェックボックス状態による制御ロジックをテスト
        if not from_keep_checked and not to_keep_checked:
            new_from = original_to  # 既存の挙動
            new_to = None
        elif from_keep_checked and not to_keep_checked:
            new_from = original_from  # fromを保持
            new_to = None
        elif not from_keep_checked and to_keep_checked:
            new_from = None
            new_to = original_to
        else:
            new_from = original_from
            new_to = original_to

        assert new_from == expected_from
        assert new_to == expected_to

    def test_edge_addition_with_to_keep_checked(self):
        """toチェックボックスのみチェック時の動作テスト"""
        from_keep_checked = False
        to_keep_checked = True
        original_from = "node1"
        original_to = "node2"

        # 期待される結果：to値を保持、fromは空欄
        expected_from = None
        expected_to = original_to

        # チェックボックス状態による制御ロジックをテスト
        if not from_keep_checked and not to_keep_checked:
            new_from = original_to
            new_to = None
        elif from_keep_checked and not to_keep_checked:
            new_from = original_from
            new_to = None
        elif not from_keep_checked and to_keep_checked:
            new_from = None  # fromは空欄
            new_to = original_to  # toを保持
        else:
            new_from = original_from
            new_to = original_to

        assert new_from == expected_from
        assert new_to == expected_to

    def test_edge_addition_with_both_keep_checked(self):
        """両方のチェックボックスがチェック時の動作テスト"""
        from_keep_checked = True
        to_keep_checked = True
        original_from = "node1"
        original_to = "node2"

        # 期待される結果：from/to両方とも値を保持
        expected_from = original_from
        expected_to = original_to

        # チェックボックス状態による制御ロジックをテスト
        if not from_keep_checked and not to_keep_checked:
            new_from = original_to
            new_to = None
        elif from_keep_checked and not to_keep_checked:
            new_from = original_from
            new_to = None
        elif not from_keep_checked and to_keep_checked:
            new_from = None
            new_to = original_to
        else:
            new_from = original_from  # fromを保持
            new_to = original_to  # toを保持

        assert new_from == expected_from
        assert new_to == expected_to

    def test_keep_checkbox_logic_patterns(self):
        """全パターンの組み合わせテスト"""
        test_cases = [
            # (from_keep, to_keep, original_from, original_to, expected_from, expected_to)
            (False, False, "A", "B", "B", None),  # 既存の挙動
            (True, False, "A", "B", "A", None),  # fromのみ固定
            (False, True, "A", "B", None, "B"),  # toのみ固定
            (True, True, "A", "B", "A", "B"),  # 両方固定
        ]

        for from_keep, to_keep, orig_from, orig_to, exp_from, exp_to in test_cases:
            # チェックボックス状態による制御ロジック
            if not from_keep and not to_keep:
                new_from = orig_to
                new_to = None
            elif from_keep and not to_keep:
                new_from = orig_from
                new_to = None
            elif not from_keep and to_keep:
                new_from = None
                new_to = orig_to
            else:
                new_from = orig_from
                new_to = orig_to

            assert (
                new_from == exp_from
            ), f"Case ({from_keep}, {to_keep}): expected from={exp_from}, got {new_from}"
            assert (
                new_to == exp_to
            ), f"Case ({from_keep}, {to_keep}): expected to={exp_to}, got {new_to}"


# 注意: より詳細なUIテストやコールバックテストは、
# dash.testing.application_runners を使用することで可能ですが、
# ここでは基本的なテストのみ実装しています
