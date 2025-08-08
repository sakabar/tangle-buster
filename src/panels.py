"""
Tangle Buster - UI Panel Components

各パネルを生成するヘルパー関数
"""

import dash_cytoscape as cyto
from dash import dcc, html

from .styles import (
    APP_STYLE,
    BUTTON_STYLES,
    GRAPH_CONTAINER_STYLE,
    GRAPH_STYLE,
    HEADER_STYLE,
    INPUT_STYLES,
    LABEL_STYLE,
    LAYOUT_STYLES,
    PANEL_STYLES,
)


def create_header_panel():
    """ヘッダーパネルを作成"""
    return html.Div(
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
        style=HEADER_STYLE,
    )


def create_control_panel(available_graphs, current_graph_key):
    """コントロールパネルを作成"""
    return html.Div(
        [
            # レイアウト選択とグラフ管理を同一行に配置
            html.Div(
                [
                    html.Label("レイアウト:", style=LABEL_STYLE),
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
                    html.Label("グラフ選択:", style={**LABEL_STYLE, "marginLeft": "30px"}),
                    dcc.Dropdown(
                        id="graph-selector",
                        options=[
                            {"label": f"{graph.name} ({key})", "value": key}
                            for key, graph in available_graphs.items()
                        ],
                        value=current_graph_key,
                        style={"minWidth": "800px"},
                    ),
                    html.Button(
                        "新規グラフ",
                        id="new-graph-btn",
                        style={**BUTTON_STYLES["success"], "marginLeft": "10px"},
                    ),
                    html.Button(
                        "グラフ保存",
                        id="save-graph-btn",
                        style={**BUTTON_STYLES["orange"], "marginLeft": "10px"},
                    ),
                ],
                style=LAYOUT_STYLES["flex_row"],
            ),
            # 解析・出力ボタン
            html.Div(
                [
                    html.Button(
                        "サイクル検出",
                        id="detect-cycles-btn",
                        style={**BUTTON_STYLES["primary"], "marginRight": "10px"},
                    ),
                    html.Button(
                        "対立関係表示",
                        id="show-conflicts-btn",
                        style={**BUTTON_STYLES["secondary"], "marginRight": "10px"},
                    ),
                    html.Button(
                        "JSON出力",
                        id="export-json-btn",
                        style={**BUTTON_STYLES["primary"], "marginRight": "10px"},
                    ),
                    html.Button(
                        "PNG出力",
                        id="export-png-btn",
                        style={**BUTTON_STYLES["success"], "marginRight": "10px"},
                    ),
                    html.Button(
                        "SVG出力",
                        id="export-svg-btn",
                        style=BUTTON_STYLES["warning"],
                    ),
                ],
                style={**LAYOUT_STYLES["flex_row"], "marginTop": "15px"},
            ),
        ],
        style=PANEL_STYLES["base"],
    )


def create_edit_panel():
    """編集パネルを作成"""
    return html.Div(
        [
            html.H3("編集", style={"marginTop": "0", "color": "#495057"}),
            # ノード追加セクション
            html.Div(
                [
                    html.H4("ノード追加"),
                    dcc.Input(
                        id="node-name-input",
                        type="text",
                        placeholder="ノード名",
                        style=INPUT_STYLES["base"],
                    ),
                    dcc.Input(
                        id="node-desc-input",
                        type="text",
                        placeholder="説明（任意）",
                        style=INPUT_STYLES["base"],
                    ),
                    html.Button(
                        "ノード追加",
                        id="add-node-btn",
                        style={**BUTTON_STYLES["small"], **BUTTON_STYLES["success"]},
                    ),
                ],
                style={"marginBottom": "20px"},
            ),
            # エッジ追加セクション
            html.Div(
                [
                    html.H4("エッジ追加"),
                    html.Div(
                        [
                            dcc.Checklist(
                                id="from-keep-checkbox",
                                options=[{"label": "固定", "value": "keep"}],
                                value=[],
                                style={"marginRight": "10px", "marginTop": "5px"},
                            ),
                            dcc.Dropdown(
                                id="edge-from-dropdown",
                                placeholder="開始ノード",
                                style={"flex": "1"},
                            ),
                        ],
                        style={
                            "display": "flex",
                            "alignItems": "flex-start",
                            "marginBottom": "10px",
                        },
                    ),
                    html.Div(
                        [
                            html.Button(
                                "⇄ 入れ換え",
                                id="swap-edge-nodes-btn",
                                style={
                                    **BUTTON_STYLES["small"],
                                    **BUTTON_STYLES["secondary"],
                                    "marginBottom": "10px",
                                    "fontSize": "0.9rem",
                                    "padding": "5px 15px",
                                },
                            ),
                        ],
                        style={"textAlign": "left", "marginBottom": "5px"},
                    ),
                    html.Div(
                        [
                            dcc.Checklist(
                                id="to-keep-checkbox",
                                options=[{"label": "固定", "value": "keep"}],
                                value=[],
                                style={"marginRight": "10px", "marginTop": "5px"},
                            ),
                            dcc.Dropdown(
                                id="edge-to-dropdown",
                                placeholder="終了ノード",
                                style={"flex": "1"},
                            ),
                        ],
                        style={
                            "display": "flex",
                            "alignItems": "flex-start",
                            "marginBottom": "10px",
                        },
                    ),
                    dcc.Input(
                        id="edge-name-input",
                        type="text",
                        placeholder="エッジ名（任意）",
                        style=INPUT_STYLES["narrow"],
                    ),
                    dcc.Input(
                        id="edge-gain-input",
                        type="number",
                        placeholder="Gain",
                        value=0,
                        style=INPUT_STYLES["small"],
                    ),
                    html.Button(
                        "エッジ追加",
                        id="add-edge-btn",
                        style={**BUTTON_STYLES["small"], **BUTTON_STYLES["primary"]},
                    ),
                ],
                style={"marginBottom": "20px"},
            ),
            # 削除セクション
            html.Div(
                [
                    html.H4("削除"),
                    html.Button(
                        "選択要素を削除",
                        id="delete-selected-btn",
                        style={**BUTTON_STYLES["base"], **BUTTON_STYLES["danger"]},
                    ),
                ],
            ),
        ],
        style=PANEL_STYLES["base"],
    )


def create_info_panel():
    """情報表示パネルを作成"""
    return html.Div(
        [
            # 選択情報表示エリア
            html.Div(
                id="selected-info",
                style=PANEL_STYLES["info_panel"],
            ),
            # 解析結果表示エリア
            html.Div(
                id="analysis-results",
                style=PANEL_STYLES["info_panel"],
            ),
        ],
        style=LAYOUT_STYLES["info_row"],
    )


def create_graph_panel(current_graph, graph_to_cytoscape_elements, get_cytoscape_stylesheet):
    """メインのグラフ表示パネルを作成"""
    return html.Div(
        [
            cyto.Cytoscape(
                id="cytoscape-graph",
                elements=graph_to_cytoscape_elements(current_graph),
                stylesheet=get_cytoscape_stylesheet(),
                layout={"name": "dagre", "spacingFactor": 1.5},
                style=GRAPH_STYLE,
                responsive=True,
                boxSelectionEnabled=True,
                userPanningEnabled=True,
                userZoomingEnabled=True,
            )
        ],
        style=GRAPH_CONTAINER_STYLE,
    )


def create_hidden_elements():
    """非表示要素（データ保存用・ダウンロード用）を作成"""
    return [
        dcc.Store(id="graph-data-store"),
        dcc.Store(id="unsaved-state-store", data=False),
        dcc.Download(id="download-json"),
        dcc.Download(id="download-image"),
        create_unsaved_changes_dialog(),
    ]


def create_unsaved_changes_dialog():
    """未保存変更警告ダイアログを作成"""
    return html.Div(
        [
            html.Div(
                [
                    html.Div(
                        [
                            html.H3(
                                "未保存の変更があります",
                                style={"margin": "0 0 20px 0", "color": "#dc3545"},
                            ),
                            html.P(
                                "グラフに未保存の変更があります。どうしますか？",
                                style={"marginBottom": "30px"},
                            ),
                            html.Div(
                                [
                                    html.Button(
                                        "保存して閉じる",
                                        id="save-and-close-btn",
                                        style={
                                            **BUTTON_STYLES["success"],
                                            "marginRight": "10px",
                                        },
                                    ),
                                    html.Button(
                                        "保存せずに閉じる",
                                        id="close-without-save-btn",
                                        style={
                                            **BUTTON_STYLES["danger"],
                                            "marginRight": "10px",
                                        },
                                    ),
                                    html.Button(
                                        "キャンセル",
                                        id="cancel-close-btn",
                                        style=BUTTON_STYLES["secondary"],
                                    ),
                                ],
                                style={"textAlign": "center"},
                            ),
                        ],
                        style={
                            "background": "white",
                            "padding": "30px",
                            "borderRadius": "10px",
                            "boxShadow": "0 4px 20px rgba(0,0,0,0.3)",
                            "minWidth": "400px",
                            "maxWidth": "500px",
                        },
                    )
                ],
                style={
                    "position": "fixed",
                    "top": "0",
                    "left": "0",
                    "right": "0",
                    "bottom": "0",
                    "backgroundColor": "rgba(0,0,0,0.5)",
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "center",
                    "zIndex": "9999",
                },
            )
        ],
        id="unsaved-changes-dialog",
        style={"display": "none"},
    )


def get_app_style():
    """アプリ全体のスタイルを取得"""
    return APP_STYLE
