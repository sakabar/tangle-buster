"""
Tangle Buster - Main Dash Application

基本的なDash Cytoscapeアプリケーション
"""


import dash
import dash_cytoscape as cyto
from dash import Input, Output, callback, dcc, html

from .converter import (
    create_sample_graph,
    get_cytoscape_stylesheet,
    graph_to_cytoscape_elements,
)
from .core import detect_cycles_with_gain, get_conflicts

# Cytoscapeの追加レイアウトを読み込み
cyto.load_extra_layouts()

# グローバル変数（セッション管理は後で改善）
current_graph = create_sample_graph()

# Dashアプリケーションを初期化
app = dash.Dash(__name__)
app.title = "Tangle Buster - 有向グラフ可視化ツール"

# レイアウト定義
app.layout = html.Div(
    [
        # ヘッダー
        html.Div(
            [
                html.H1(
                    "Tangle Buster",
                    style={"margin": "0", "fontSize": "2.5rem", "fontWeight": "300"},
                ),
                html.P(
                    "有向グラフ可視化・解析ツール",
                    style={"margin": "10px 0 0 0", "fontSize": "1.1rem", "opacity": "0.9"},
                ),
            ],
            style={
                "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
                "color": "white",
                "padding": "20px",
                "textAlign": "center",
                "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
            },
        ),
        # コントロールパネル
        html.Div(
            [
                html.Div(
                    [
                        html.Label(
                            "レイアウト:",
                            style={"fontWeight": "500", "color": "#495057", "marginRight": "10px"},
                        ),
                        dcc.Dropdown(
                            id="layout-dropdown",
                            options=[
                                {"label": "Dagre (階層化)", "value": "dagre"},
                                {"label": "Breadthfirst (階層)", "value": "breadthfirst"},
                                {"label": "Cose (物理)", "value": "cose"},
                                {"label": "Circle (円形)", "value": "circle"},
                                {"label": "Grid (格子)", "value": "grid"},
                            ],
                            value="dagre",
                            style={"minWidth": "200px"},
                        ),
                    ],
                    style={"display": "flex", "alignItems": "center", "gap": "15px"},
                ),
                html.Div(
                    [
                        html.Button(
                            "サイクル検出",
                            id="detect-cycles-btn",
                            style={
                                "padding": "8px 16px",
                                "border": "none",
                                "borderRadius": "5px",
                                "backgroundColor": "#007bff",
                                "color": "white",
                                "marginRight": "10px",
                            },
                        ),
                        html.Button(
                            "対立関係表示",
                            id="show-conflicts-btn",
                            style={
                                "padding": "8px 16px",
                                "border": "none",
                                "borderRadius": "5px",
                                "backgroundColor": "#6c757d",
                                "color": "white",
                                "marginRight": "10px",
                            },
                        ),
                        html.Button(
                            "JSON出力",
                            id="export-json-btn",
                            style={
                                "padding": "8px 16px",
                                "border": "none",
                                "borderRadius": "5px",
                                "backgroundColor": "#17a2b8",
                                "color": "white",
                            },
                        ),
                    ],
                    style={"display": "flex", "alignItems": "center", "gap": "15px"},
                ),
            ],
            style={
                "display": "flex",
                "justifyContent": "space-between",
                "alignItems": "center",
                "padding": "20px",
                "background": "white",
                "margin": "20px",
                "borderRadius": "10px",
                "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
            },
        ),
        # メインのグラフ表示エリア
        html.Div(
            [
                cyto.Cytoscape(
                    id="cytoscape-graph",
                    elements=graph_to_cytoscape_elements(current_graph),
                    stylesheet=get_cytoscape_stylesheet(),
                    layout={"name": "dagre", "spacingFactor": 1.5},
                    style={
                        "width": "100%",
                        "height": "600px",
                        "border": "1px solid #ddd",
                        "borderRadius": "5px",
                    },
                    responsive=True,
                    boxSelectionEnabled=True,
                    userPanningEnabled=True,
                    userZoomingEnabled=True,
                )
            ],
            style={
                "margin": "20px",
                "background": "white",
                "borderRadius": "10px",
                "padding": "10px",
                "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
            },
        ),
        # 情報表示エリア
        html.Div(
            [
                html.Div(
                    id="selected-info",
                    style={
                        "flex": "1",
                        "background": "white",
                        "padding": "20px",
                        "borderRadius": "10px",
                        "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
                        "minHeight": "200px",
                    },
                ),
                html.Div(
                    id="analysis-results",
                    style={
                        "flex": "1",
                        "background": "white",
                        "padding": "20px",
                        "borderRadius": "10px",
                        "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
                        "minHeight": "200px",
                    },
                ),
            ],
            style={"display": "flex", "gap": "20px", "margin": "20px"},
        ),
        # 非表示の要素（データ保存用）
        dcc.Store(id="graph-data-store"),
    ],
    style={
        "fontFamily": "Segoe UI, Tahoma, Geneva, Verdana, sans-serif",
        "backgroundColor": "#f8f9fa",
        "minHeight": "100vh",
    },
)


@callback(Output("cytoscape-graph", "layout"), Input("layout-dropdown", "value"))
def update_layout(layout_name):
    """レイアウト変更コールバック"""
    layout_configs = {
        "dagre": {"name": "dagre", "spacingFactor": 1.5, "rankDir": "TB"},
        "breadthfirst": {"name": "breadthfirst", "spacingFactor": 1.5, "directed": True},
        "cose": {"name": "cose", "idealEdgeLength": 100, "nodeOverlap": 20},
        "circle": {"name": "circle", "radius": 200},
        "grid": {"name": "grid", "spacingFactor": 1.5},
    }
    return layout_configs.get(layout_name, layout_configs["dagre"])


@callback(
    Output("selected-info", "children"),
    Input("cytoscape-graph", "selectedNodeData"),
    Input("cytoscape-graph", "selectedEdgeData"),
)
def display_selected_info(selected_nodes, selected_edges):
    """選択要素の情報表示"""
    if not selected_nodes and not selected_edges:
        return html.Div([html.H3("選択情報"), html.P("ノードまたはエッジを選択してください")])

    info_content = [html.H3("選択情報")]

    if selected_nodes:
        for node in selected_nodes:
            info_content.extend(
                [
                    html.H4(f"ノード: {node.get('label', 'Unnamed')}"),
                    html.P(f"ID: {node.get('id', 'N/A')}"),
                    html.P(f"説明: {node.get('description', 'なし')}"),
                    html.P(f"タイプ: {node.get('type', 'normal')}"),
                    html.Hr(),
                ]
            )

    if selected_edges:
        for edge in selected_edges:
            edge_type = "有向エッジ" if edge.get("type") == "directed" else "無向関係"
            info_content.extend(
                [
                    html.H4(f"{edge_type}: {edge.get('label', 'Unnamed')}"),
                    html.P(f"ID: {edge.get('id', 'N/A')}"),
                    html.P(f"開始: {edge.get('source', 'N/A')}"),
                    html.P(f"終了: {edge.get('target', 'N/A')}"),
                    html.P(f"説明: {edge.get('description', 'なし')}"),
                    html.Hr(),
                ]
            )

            if edge.get("type") == "directed" and "gain" in edge:
                info_content.insert(-1, html.P(f"Gain: {edge.get('gain', 0)}"))

    return html.Div(info_content)


@callback(
    Output("analysis-results", "children"),
    Input("detect-cycles-btn", "n_clicks"),
    Input("show-conflicts-btn", "n_clicks"),
)
def display_analysis_results(cycles_clicks, conflicts_clicks):
    """解析結果表示"""
    ctx = dash.callback_context
    if not ctx.triggered:
        return html.Div([html.H3("解析結果"), html.P("「サイクル検出」または「対立関係表示」ボタンをクリックしてください")])

    button_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if button_id == "detect-cycles-btn" and cycles_clicks:
        cycles = detect_cycles_with_gain(current_graph)

        if not cycles:
            return html.Div(
                [html.H3("サイクル検出結果"), html.P("サイクルは検出されませんでした", style={"color": "green"})]
            )

        cycle_items = [html.H3(f"サイクル検出結果 ({len(cycles)}個発見)")]
        for i, cycle in enumerate(cycles):
            cycle_nodes = " → ".join(
                [current_graph.nodes[node_id].name for node_id in cycle["nodes"]]
            )
            cycle_items.append(
                html.Div(
                    [
                        html.H4(f"サイクル {i+1}"),
                        html.P(
                            f"ノード: {cycle_nodes} → {current_graph.nodes[cycle['nodes'][0]].name}"
                        ),
                        html.P(
                            f"Gain合計: {cycle['gain_total']}",
                            style={"color": "red" if cycle["gain_total"] < 0 else "green"},
                        ),
                    ],
                    className="cycle-item",
                )
            )

        return html.Div(cycle_items)

    elif button_id == "show-conflicts-btn" and conflicts_clicks:
        conflicts = get_conflicts(current_graph)

        if not conflicts:
            return html.Div([html.H3("対立関係"), html.P("対立関係は見つかりませんでした")])

        conflict_items = [html.H3(f"対立関係 ({len(conflicts)}個)")]
        for conflict in conflicts:
            node_a_name = current_graph.nodes[conflict.node_a].name
            node_b_name = current_graph.nodes[conflict.node_b].name
            conflict_items.append(
                html.Div(
                    [
                        html.P(f"{node_a_name} ⚡ {node_b_name}"),
                        html.P(f"説明: {conflict.description or 'なし'}"),
                    ],
                    className="conflict-item",
                )
            )

        return html.Div(conflict_items)

    return html.Div([html.H3("解析結果"), html.P("解析を実行してください")])


def run_app(debug=True, port=8050):
    """アプリケーションを実行"""
    app.run_server(debug=debug, port=port)


if __name__ == "__main__":
    run_app()
