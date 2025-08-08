"""
アプリケーションテスト

Dashアプリケーションの基本的なテスト
"""

import pytest

from src.app import app
from src.converter import create_sample_graph, graph_to_cytoscape_elements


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
        assert hasattr(app, 'layout')
        assert hasattr(app, 'server')
        assert hasattr(app, 'title')


# 注意: より詳細なUIテストやコールバックテストは、
# dash.testing.application_runners を使用することで可能ですが、
# ここでは基本的なテストのみ実装しています