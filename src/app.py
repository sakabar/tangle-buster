"""
Tangle Buster - Main Dash Application

基本的なDash Cytoscapeアプリケーション
"""


import json
from datetime import datetime

import dash
import dash_cytoscape as cyto
from dash import Input, Output, State, callback, clientside_callback, html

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
from .panels import (
    create_control_panel,
    create_edit_panel,
    create_graph_panel,
    create_header_panel,
    create_hidden_elements,
    create_info_panel,
    get_app_style,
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

# 未保存状態管理
_is_graph_unsaved = False


def is_graph_unsaved():
    """グラフが未保存かどうかを確認"""
    return _is_graph_unsaved


def mark_graph_as_unsaved():
    """グラフを未保存状態にマーク"""
    global _is_graph_unsaved
    _is_graph_unsaved = True


def mark_graph_as_saved():
    """グラフを保存済み状態にマーク"""
    global _is_graph_unsaved
    _is_graph_unsaved = False


def reset_unsaved_state():
    """未保存状態をリセット（グラフ切り替え時用）"""
    global _is_graph_unsaved
    _is_graph_unsaved = False


def update_save_button_state(unsaved_state):
    """保存ボタンの状態を更新（未保存がない場合は非活性）"""
    if unsaved_state is None:
        return True  # 初期状態は非活性
    return not unsaved_state  # 未保存でない場合は非活性


# Dashアプリケーションを初期化
app = dash.Dash(__name__)
app.title = "Tangle Buster - 有向グラフ可視化ツール"


# パネル順序定義（並べ替えやすくするため）
def get_panel_layout():
    """パネルレイアウトを定義（並び順を配列で管理）"""
    panels = [
        create_header_panel(),
        create_control_panel(available_graphs, current_graph_key),
        create_edit_panel(),
        create_info_panel(),
        create_graph_panel(current_graph, graph_to_cytoscape_elements, get_cytoscape_stylesheet),
    ]

    # 非表示要素を追加
    panels.extend(create_hidden_elements())

    return panels


# レイアウト定義
app.layout = html.Div(
    children=get_panel_layout(),
    style=get_app_style(),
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
            # 安全にノード名を取得（存在しない場合はIDを使用）
            def get_node_name(node_id):
                return current_graph.nodes.get(
                    node_id, type("Node", (), {"name": f"未知ノード({node_id})"})()
                ).name

            cycle_nodes = " → ".join([get_node_name(node_id) for node_id in cycle["nodes"]])
            first_node_name = get_node_name(cycle["nodes"][0]) if cycle["nodes"] else "未知"

            cycle_items.append(
                html.Div(
                    [
                        html.H4(f"サイクル {i+1}"),
                        html.P(f"ノード: {cycle_nodes} → {first_node_name}"),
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
            # 安全にノード名を取得（存在しない場合はIDを使用）
            def get_node_name(node_id):
                return current_graph.nodes.get(
                    node_id, type("Node", (), {"name": f"未知ノード({node_id})"})()
                ).name

            node_a_name = get_node_name(conflict.node_a)
            node_b_name = get_node_name(conflict.node_b)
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
        Output("unsaved-state-store", "data", allow_duplicate=True),
    ],
    Input("add-node-btn", "n_clicks"),
    [
        State("node-name-input", "value"),
        State("node-desc-input", "value"),
        State("cytoscape-graph", "elements"),
    ],
    prevent_initial_call=True,
)
def add_node(n_clicks, name, description, elements):
    """ノードを追加"""
    if not n_clicks or not name:
        return dash.no_update, dash.no_update, dash.no_update, dash.no_update

    # グローバルグラフに追加
    new_node = Node(name, description or "")
    current_graph.add_node(new_node)

    # 未保存状態にマーク
    mark_graph_as_unsaved()

    # 新しいelementsを生成
    updated_elements = graph_to_cytoscape_elements(current_graph)

    return updated_elements, "", "", True


# エッジのfrom/to入れ換え機能
@callback(
    [
        Output("edge-from-dropdown", "value", allow_duplicate=True),
        Output("edge-to-dropdown", "value", allow_duplicate=True),
    ],
    Input("swap-edge-nodes-btn", "n_clicks"),
    [
        State("edge-from-dropdown", "value"),
        State("edge-to-dropdown", "value"),
    ],
    prevent_initial_call=True,
)
def swap_edge_nodes(n_clicks, from_value, to_value):
    """エッジのfromとtoを入れ換え"""
    if not n_clicks:
        return dash.no_update, dash.no_update

    # from と to の値を入れ換え
    return to_value, from_value


# エッジ追加機能
@callback(
    [
        Output("cytoscape-graph", "elements", allow_duplicate=True),
        Output("edge-name-input", "value"),
        Output("edge-gain-input", "value"),
        Output("edge-from-dropdown", "value"),
        Output("edge-to-dropdown", "value"),
        Output("unsaved-state-store", "data", allow_duplicate=True),
    ],
    Input("add-edge-btn", "n_clicks"),
    [
        State("edge-from-dropdown", "value"),
        State("edge-to-dropdown", "value"),
        State("edge-name-input", "value"),
        State("edge-gain-input", "value"),
        State("from-keep-checkbox", "value"),
        State("to-keep-checkbox", "value"),
        State("cytoscape-graph", "elements"),
    ],
    prevent_initial_call=True,
)
def add_edge(n_clicks, from_node, to_node, name, gain, from_keep, to_keep, elements):
    """エッジを追加"""
    if not n_clicks or not from_node or not to_node:
        return (
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
        )

    if from_node == to_node:
        return (
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
        )

    try:
        # グローバルグラフに追加
        new_edge = Edge(from_node, to_node, name or "", "", gain or 0)
        current_graph.add_edge(new_edge)

        # 未保存状態にマーク
        mark_graph_as_unsaved()

        # 新しいelementsを生成
        updated_elements = graph_to_cytoscape_elements(current_graph)

        # チェックボックス状態に応じてエッジ追加後の値を決定
        from_keep_checked = "keep" in (from_keep or [])
        to_keep_checked = "keep" in (to_keep or [])

        if not from_keep_checked and not to_keep_checked:
            # 両方未チェック：既存の挙動（fromがtoに移り、toが空欄）
            new_from = to_node
            new_to = None
        elif from_keep_checked and not to_keep_checked:
            # fromのみ固定：from値を保持、toは空欄
            new_from = from_node
            new_to = None
        elif not from_keep_checked and to_keep_checked:
            # toのみ固定：to値を保持、fromは空欄
            new_from = None
            new_to = to_node
        else:
            # 両方固定：from/to両方とも値を保持
            new_from = from_node
            new_to = to_node

        return updated_elements, "", 0, new_from, new_to, True

    except ValueError as e:
        # ノード存在エラーなどの場合、何も変更せず入力もクリアしない
        print(f"エッジ追加エラー: {e}")
        return (
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
        )


# 削除機能
@callback(
    [
        Output("cytoscape-graph", "elements", allow_duplicate=True),
        Output("unsaved-state-store", "data", allow_duplicate=True),
    ],
    Input("delete-selected-btn", "n_clicks"),
    [
        State("cytoscape-graph", "selectedNodeData"),
        State("cytoscape-graph", "selectedEdgeData"),
    ],
    prevent_initial_call=True,
)
def delete_selected(n_clicks, selected_nodes, selected_edges):
    """選択された要素を削除"""
    if not n_clicks:
        return dash.no_update, dash.no_update

    has_changes = False

    # ノードを削除（関連するエッジも自動削除）
    if selected_nodes:
        for node in selected_nodes:
            node_id = node.get("id")
            if node_id and node_id in current_graph.nodes:
                current_graph.remove_node(node_id)
                has_changes = True

    # エッジを削除
    if selected_edges:
        for edge in selected_edges:
            edge_id = edge.get("id")
            if edge_id:
                if edge.get("type") == "directed":
                    current_graph.remove_edge(edge_id)
                    has_changes = True
                else:
                    current_graph.remove_relation(edge_id)
                    has_changes = True

    if has_changes:
        # 未保存状態にマーク
        mark_graph_as_unsaved()

        # 新しいelementsを生成
        updated_elements = graph_to_cytoscape_elements(current_graph)
        return updated_elements, True

    return dash.no_update, dash.no_update


# グラフ選択・管理コールバック
@callback(
    [
        Output("cytoscape-graph", "elements", allow_duplicate=True),
        Output("graph-selector", "options"),
        Output("graph-selector", "value"),
        Output("unsaved-state-store", "data", allow_duplicate=True),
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
        return dash.no_update, dash.no_update, dash.no_update, dash.no_update

    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if trigger_id == "graph-selector" and selected_graph:
        # グラフを切り替え
        if selected_graph in available_graphs:
            current_graph = available_graphs[selected_graph]
            current_graph_key = selected_graph

            # グラフ切り替え時は未保存状態をリセット
            reset_unsaved_state()

            elements = graph_to_cytoscape_elements(current_graph)
            return elements, dash.no_update, dash.no_update, False

    elif trigger_id == "new-graph-btn" and new_clicks:
        # 新規グラフ作成（空のNode）
        new_graph = create_empty_graph()

        # 一意なキーを生成
        new_key = f"new_{int(datetime.now().timestamp())}"
        available_graphs[new_key] = new_graph
        current_graph = new_graph
        current_graph_key = new_key

        # 新規グラフは保存済み状態からスタート
        reset_unsaved_state()

        # ドロップダウンオプションを更新
        options = [
            {"label": f"{graph.name} ({key})", "value": key}
            for key, graph in available_graphs.items()
        ]
        elements = graph_to_cytoscape_elements(current_graph)

        return elements, options, new_key, False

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

        # 保存後は保存済み状態にマーク
        mark_graph_as_saved()

        # 保存後、利用可能グラフリストを更新
        available_graphs = load_all_graphs_from_directory("output")
        options = [
            {"label": f"{graph.name} ({key})", "value": key}
            for key, graph in available_graphs.items()
        ]

        return dash.no_update, options, dash.no_update, False

    return dash.no_update, dash.no_update, dash.no_update, dash.no_update


# 保存ボタン状態制御コールバック
@callback(
    [
        Output("save-graph-btn", "disabled"),
        Output("save-graph-btn", "style"),
    ],
    Input("unsaved-state-store", "data"),
)
def control_save_button_state(unsaved_state):
    """保存ボタンの活性/非活性を制御"""
    from .styles import BUTTON_STYLES

    is_disabled = update_save_button_state(unsaved_state)

    if is_disabled:
        # 非活性時のスタイル
        disabled_style = {
            **BUTTON_STYLES["orange"],
            "opacity": "0.5",
            "cursor": "not-allowed",
            "marginLeft": "10px",
        }
        return True, disabled_style
    else:
        # 活性時のスタイル
        enabled_style = {
            **BUTTON_STYLES["orange"],
            "marginLeft": "10px",
        }
        return False, enabled_style


# beforeunloadイベント用のクライアントサイドコールバック
# noqa: W293
clientside_callback(
    """
    function(unsaved_state) {
        // beforeunloadイベントリスナーを設定
        window.onbeforeunload = function(e) {
            if (unsaved_state) {
                var message = '未保存の変更があります。本当にページを離れますか？';
                e.returnValue = message;
                return message;
            }
            return null;
        };

        // pagehideイベントも設定（iOS Safari対応）
        window.onpagehide = function(e) {
            if (unsaved_state && !e.persisted) {
                return '未保存の変更があります。';
            }
        };

        return window.dash_clientside.no_update;
    }
    """,
    Output("graph-data-store", "data"),
    Input("unsaved-state-store", "data"),
)


def run_app(debug=True, port=8050):
    """アプリケーションを実行"""
    app.run_server(debug=debug, port=port)


if __name__ == "__main__":
    run_app()
