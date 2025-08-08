"""
Tangle Buster - Main Dash Application

基本的なDash Cytoscapeアプリケーション
"""


import json
from datetime import datetime

import dash
import dash_cytoscape as cyto
from dash import Input, Output, callback, dcc, html

from .converter import (
    create_empty_graph,
    create_sample_graph,
    get_cytoscape_stylesheet,
    graph_to_cytoscape_elements,
)
from .core import (
    Edge,
    Node,
    detect_cycles_with_gain,
    get_conflicts,
    load_all_graphs_from_directory,
    save_graph_to_file,
)

# Cytoscapeの追加レイアウトを読み込み
cyto.load_extra_layouts()

# グローバル変数（セッション管理は後で改善）
available_graphs = load_all_graphs_from_directory("output")
if not available_graphs:
    # 既存グラフがない場合はサンプルグラフを作成
    current_graph = create_sample_graph()
    available_graphs = {"sample": current_graph}
    current_graph_key = "sample"
else:
    # 最初に見つかったグラフを現在のグラフとして設定
    current_graph_key = list(available_graphs.keys())[0]
    current_graph = available_graphs[current_graph_key]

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
                # グラフ管理コントロール
                html.Div(
                    [
                        html.Label(
                            "グラフ選択:",
                            style={"fontWeight": "500", "color": "#495057", "marginRight": "10px"},
                        ),
                        dcc.Dropdown(
                            id="graph-selector",
                            options=[
                                {"label": f"{key} ({graph.name})", "value": key}
                                for key, graph in available_graphs.items()
                            ],
                            value=current_graph_key,
                            style={"minWidth": "250px"},
                        ),
                        html.Button(
                            "新規グラフ",
                            id="new-graph-btn",
                            style={
                                "padding": "8px 16px",
                                "border": "none",
                                "borderRadius": "5px",
                                "backgroundColor": "#28a745",
                                "color": "white",
                                "marginLeft": "10px",
                            },
                        ),
                        html.Button(
                            "グラフ保存",
                            id="save-graph-btn",
                            style={
                                "padding": "8px 16px",
                                "border": "none",
                                "borderRadius": "5px",
                                "backgroundColor": "#fd7e14",
                                "color": "white",
                                "marginLeft": "10px",
                            },
                        ),
                    ],
                    style={
                        "display": "flex",
                        "alignItems": "center",
                        "gap": "15px",
                        "marginTop": "15px",
                    },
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
                                "marginRight": "10px",
                            },
                        ),
                        html.Button(
                            "PNG出力",
                            id="export-png-btn",
                            style={
                                "padding": "8px 16px",
                                "border": "none",
                                "borderRadius": "5px",
                                "backgroundColor": "#28a745",
                                "color": "white",
                                "marginRight": "10px",
                            },
                        ),
                        html.Button(
                            "SVG出力",
                            id="export-svg-btn",
                            style={
                                "padding": "8px 16px",
                                "border": "none",
                                "borderRadius": "5px",
                                "backgroundColor": "#ffc107",
                                "color": "black",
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
        # 編集パネル
        html.Div(
            [
                html.H3("編集", style={"marginTop": "0", "color": "#495057"}),
                html.Div(
                    [
                        html.H4("ノード追加"),
                        dcc.Input(
                            id="node-name-input",
                            type="text",
                            placeholder="ノード名",
                            style={"marginRight": "10px", "padding": "5px"},
                        ),
                        dcc.Input(
                            id="node-desc-input",
                            type="text",
                            placeholder="説明（任意）",
                            style={"marginRight": "10px", "padding": "5px"},
                        ),
                        html.Button(
                            "ノード追加",
                            id="add-node-btn",
                            style={
                                "padding": "5px 15px",
                                "backgroundColor": "#28a745",
                                "color": "white",
                                "border": "none",
                                "borderRadius": "3px",
                            },
                        ),
                    ],
                    style={"marginBottom": "20px"},
                ),
                html.Div(
                    [
                        html.H4("エッジ追加"),
                        dcc.Dropdown(
                            id="edge-from-dropdown",
                            placeholder="開始ノード",
                            style={"marginBottom": "10px"},
                        ),
                        dcc.Dropdown(
                            id="edge-to-dropdown",
                            placeholder="終了ノード",
                            style={"marginBottom": "10px"},
                        ),
                        dcc.Input(
                            id="edge-name-input",
                            type="text",
                            placeholder="エッジ名",
                            style={"marginRight": "10px", "padding": "5px", "width": "100px"},
                        ),
                        dcc.Input(
                            id="edge-gain-input",
                            type="number",
                            placeholder="Gain",
                            value=0,
                            style={"marginRight": "10px", "padding": "5px", "width": "80px"},
                        ),
                        html.Button(
                            "エッジ追加",
                            id="add-edge-btn",
                            style={
                                "padding": "5px 15px",
                                "backgroundColor": "#17a2b8",
                                "color": "white",
                                "border": "none",
                                "borderRadius": "3px",
                            },
                        ),
                    ],
                    style={"marginBottom": "20px"},
                ),
                html.Div(
                    [
                        html.H4("削除"),
                        html.Button(
                            "選択要素を削除",
                            id="delete-selected-btn",
                            style={
                                "padding": "8px 16px",
                                "backgroundColor": "#dc3545",
                                "color": "white",
                                "border": "none",
                                "borderRadius": "3px",
                            },
                        ),
                    ],
                ),
            ],
            style={
                "background": "white",
                "padding": "20px",
                "margin": "20px",
                "borderRadius": "10px",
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
        # 非表示の要素（データ保存用・ダウンロード用）
        dcc.Store(id="graph-data-store"),
        dcc.Download(id="download-json"),
        dcc.Download(id="download-image"),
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


@callback(
    Output("download-json", "data"),
    Input("export-json-btn", "n_clicks"),
    prevent_initial_call=True,
)
def export_json(n_clicks):
    """JSON形式でグラフデータをエクスポート"""
    if n_clicks:
        # 現在の日時でファイル名を生成
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"tangle_buster_graph_{timestamp}.json"

        # GraphDataをJSON形式に変換
        graph_dict = current_graph.to_dict()

        return {
            "content": json.dumps(graph_dict, ensure_ascii=False, indent=2),
            "filename": filename,
            "type": "application/json",
        }

    return dash.no_update


@callback(
    Output("cytoscape-graph", "generateImage"),
    Input("export-png-btn", "n_clicks"),
    Input("export-svg-btn", "n_clicks"),
    prevent_initial_call=True,
)
def trigger_image_export(png_clicks, svg_clicks):
    """PNG/SVG出力をトリガー"""
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update

    button_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if button_id == "export-png-btn" and png_clicks:
        return {
            "type": "png",
            "action": "download",
            "options": {"output": "base64uri", "bg": "white", "full": True, "scale": 2},  # 高解像度
        }
    elif button_id == "export-svg-btn" and svg_clicks:
        return {
            "type": "svg",
            "action": "download",
            "options": {"output": "base64uri", "bg": "white", "full": True},
        }

    return dash.no_update


@callback(
    Output("download-image", "data"),
    Input("cytoscape-graph", "imageData"),
    prevent_initial_call=True,
)
def export_image(image_data):
    """PNG/SVG形式で画像をエクスポート"""
    if image_data:
        # 現在の日時でファイル名を生成
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # base64データから形式を判定
        if "data:image/png" in image_data:
            filename = f"tangle_buster_graph_{timestamp}.png"
            content_type = "image/png"
        elif "data:image/svg" in image_data:
            filename = f"tangle_buster_graph_{timestamp}.svg"
            content_type = "image/svg+xml"
        else:
            # デフォルトはPNG
            filename = f"tangle_buster_graph_{timestamp}.png"
            content_type = "image/png"

        return {
            "content": image_data,
            "filename": filename,
            "type": content_type,
            "base64": True,
        }

    return dash.no_update


# エッジ追加用ドロップダウンの更新
@callback(
    [Output("edge-from-dropdown", "options"), Output("edge-to-dropdown", "options")],
    Input("cytoscape-graph", "elements"),
)
def update_node_dropdowns(elements):
    """ノードドロップダウンの選択肢を更新"""
    if not elements:
        return [], []

    nodes = [elem for elem in elements if "source" not in elem.get("data", {})]
    options = [
        {"label": elem["data"].get("label", "Unnamed"), "value": elem["data"]["id"]}
        for elem in nodes
    ]

    return options, options


# ノード追加機能
@callback(
    [
        Output("cytoscape-graph", "elements", allow_duplicate=True),
        Output("node-name-input", "value"),
        Output("node-desc-input", "value"),
    ],
    Input("add-node-btn", "n_clicks"),
    [
        dash.State("node-name-input", "value"),
        dash.State("node-desc-input", "value"),
        dash.State("cytoscape-graph", "elements"),
    ],
    prevent_initial_call=True,
)
def add_node(n_clicks, name, description, elements):
    """ノードを追加"""
    if not n_clicks or not name:
        return dash.no_update, dash.no_update, dash.no_update

    # グローバルグラフに追加
    new_node = Node(name, description or "")
    current_graph.add_node(new_node)

    # 新しいelementsを生成
    updated_elements = graph_to_cytoscape_elements(current_graph)

    return updated_elements, "", ""


# エッジ追加機能
@callback(
    [
        Output("cytoscape-graph", "elements", allow_duplicate=True),
        Output("edge-name-input", "value"),
        Output("edge-gain-input", "value"),
    ],
    Input("add-edge-btn", "n_clicks"),
    [
        dash.State("edge-from-dropdown", "value"),
        dash.State("edge-to-dropdown", "value"),
        dash.State("edge-name-input", "value"),
        dash.State("edge-gain-input", "value"),
        dash.State("cytoscape-graph", "elements"),
    ],
    prevent_initial_call=True,
)
def add_edge(n_clicks, from_node, to_node, name, gain, elements):
    """エッジを追加"""
    if not n_clicks or not from_node or not to_node or not name:
        return dash.no_update, dash.no_update, dash.no_update

    if from_node == to_node:
        return dash.no_update, dash.no_update, dash.no_update

    # グローバルグラフに追加
    new_edge = Edge(from_node, to_node, name, "", gain or 0)
    current_graph.add_edge(new_edge)

    # 新しいelementsを生成
    updated_elements = graph_to_cytoscape_elements(current_graph)

    return updated_elements, "", 0


# 削除機能
@callback(
    Output("cytoscape-graph", "elements", allow_duplicate=True),
    Input("delete-selected-btn", "n_clicks"),
    [
        dash.State("cytoscape-graph", "selectedNodeData"),
        dash.State("cytoscape-graph", "selectedEdgeData"),
    ],
    prevent_initial_call=True,
)
def delete_selected(n_clicks, selected_nodes, selected_edges):
    """選択された要素を削除"""
    if not n_clicks:
        return dash.no_update

    # ノードを削除（関連するエッジも自動削除）
    if selected_nodes:
        for node in selected_nodes:
            node_id = node.get("id")
            if node_id and node_id in current_graph.nodes:
                current_graph.remove_node(node_id)

    # エッジを削除
    if selected_edges:
        for edge in selected_edges:
            edge_id = edge.get("id")
            if edge_id:
                if edge.get("type") == "directed":
                    current_graph.remove_edge(edge_id)
                else:
                    current_graph.remove_relation(edge_id)

    # 新しいelementsを生成
    updated_elements = graph_to_cytoscape_elements(current_graph)

    return updated_elements


# グラフ選択・管理コールバック
@callback(
    [
        Output("cytoscape-graph", "elements", allow_duplicate=True),
        Output("graph-selector", "options"),
        Output("graph-selector", "value"),
    ],
    [
        Input("graph-selector", "value"),
        Input("new-graph-btn", "n_clicks"),
        Input("save-graph-btn", "n_clicks"),
    ],
    prevent_initial_call=True,
)
def manage_graphs(selected_graph, new_clicks, save_clicks):
    """グラフ選択・管理機能"""
    global current_graph, current_graph_key, available_graphs

    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update, dash.no_update, dash.no_update

    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if trigger_id == "graph-selector" and selected_graph:
        # グラフを切り替え
        if selected_graph in available_graphs:
            current_graph = available_graphs[selected_graph]
            current_graph_key = selected_graph
            elements = graph_to_cytoscape_elements(current_graph)
            return elements, dash.no_update, dash.no_update

    elif trigger_id == "new-graph-btn" and new_clicks:
        # 新規グラフ作成（空のNode）
        new_graph = create_empty_graph()

        # 一意なキーを生成
        new_key = f"new_{int(datetime.now().timestamp())}"
        available_graphs[new_key] = new_graph
        current_graph = new_graph
        current_graph_key = new_key

        # ドロップダウンオプションを更新
        options = [
            {"label": f"{key} ({graph.name})", "value": key}
            for key, graph in available_graphs.items()
        ]
        elements = graph_to_cytoscape_elements(current_graph)

        return elements, options, new_key

    elif trigger_id == "save-graph-btn" and save_clicks:
        # サンプルを除く全グラフを保存
        saved_count = 0
        for key, graph in available_graphs.items():
            if key != "sample":  # サンプルグラフは除外
                saved_path = save_graph_to_file(graph)
                print(f"グラフを保存しました: {saved_path}")
                saved_count += 1

        if saved_count == 0:
            print("保存対象のグラフがありません（サンプル以外）")
        else:
            print(f"{saved_count}個のグラフを保存しました")

        # 保存後、利用可能グラフリストを更新
        available_graphs = load_all_graphs_from_directory("output")
        options = [
            {"label": f"{key} ({graph.name})", "value": key}
            for key, graph in available_graphs.items()
        ]

        return dash.no_update, options, dash.no_update

    return dash.no_update, dash.no_update, dash.no_update


def run_app(debug=True, port=8050):
    """アプリケーションを実行"""
    app.run_server(debug=debug, port=port)


if __name__ == "__main__":
    run_app()
