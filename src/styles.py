"""
Tangle Buster - UI Style Constants

UIコンポーネント用の共通スタイル定義
"""

# 基本色設定
COLORS = {
    "primary": "#667eea",
    "primary_dark": "#764ba2",
    "success": "#28a745",
    "info": "#17a2b8",
    "warning": "#ffc107",
    "danger": "#dc3545",
    "orange": "#fd7e14",
    "secondary": "#6c757d",
    "light": "#f8f9fa",
    "white": "#ffffff",
    "text": "#495057",
}

# ボタンスタイル
BUTTON_STYLES = {
    "base": {
        "border": "none",
        "borderRadius": "5px",
        "padding": "8px 16px",
        "color": "white",
    },
    "primary": {
        **{"border": "none", "borderRadius": "5px", "padding": "8px 16px", "color": "white"},
        "backgroundColor": COLORS["info"],
    },
    "success": {
        **{"border": "none", "borderRadius": "5px", "padding": "8px 16px", "color": "white"},
        "backgroundColor": COLORS["success"],
    },
    "warning": {
        **{"border": "none", "borderRadius": "5px", "padding": "8px 16px", "color": "black"},
        "backgroundColor": COLORS["warning"],
    },
    "danger": {
        **{"border": "none", "borderRadius": "5px", "padding": "8px 16px", "color": "white"},
        "backgroundColor": COLORS["danger"],
    },
    "orange": {
        **{"border": "none", "borderRadius": "5px", "padding": "8px 16px", "color": "white"},
        "backgroundColor": COLORS["orange"],
    },
    "secondary": {
        **{"border": "none", "borderRadius": "5px", "padding": "8px 16px", "color": "white"},
        "backgroundColor": COLORS["secondary"],
    },
    "small": {
        "padding": "5px 15px",
        "border": "none",
        "borderRadius": "3px",
    },
}

# パネル共通スタイル
PANEL_STYLES = {
    "base": {
        "background": COLORS["white"],
        "borderRadius": "10px",
        "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
        "margin": "20px",
        "padding": "20px",
    },
    "info_panel": {
        "background": COLORS["white"],
        "borderRadius": "10px",
        "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
        "padding": "20px",
        "minHeight": "200px",
        "flex": "1",
    },
}

# ヘッダースタイル
HEADER_STYLE = {
    "background": f"linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['primary_dark']} 100%)",
    "color": COLORS["white"],
    "padding": "20px",
    "textAlign": "center",
    "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
}

# メインアプリスタイル
APP_STYLE = {
    "fontFamily": "Segoe UI, Tahoma, Geneva, Verdana, sans-serif",
    "backgroundColor": COLORS["light"],
    "minHeight": "100vh",
}

# インプットスタイル
INPUT_STYLES = {
    "base": {
        "padding": "5px",
        "marginRight": "10px",
    },
    "narrow": {
        "padding": "5px",
        "marginRight": "10px",
        "width": "100px",
    },
    "small": {
        "padding": "5px",
        "marginRight": "10px",
        "width": "80px",
    },
}

# レイアウト用スタイル
LAYOUT_STYLES = {
    "flex_row": {
        "display": "flex",
        "alignItems": "center",
        "gap": "15px",
    },
    "flex_column": {
        "display": "flex",
        "flexDirection": "column",
        "gap": "15px",
    },
    "flex_between": {
        "display": "flex",
        "justifyContent": "space-between",
        "alignItems": "center",
        "gap": "15px",
    },
    "info_row": {
        "display": "flex",
        "gap": "20px",
        "margin": "20px",
    },
}

# ラベルスタイル
LABEL_STYLE = {
    "fontWeight": "500",
    "color": COLORS["text"],
    "marginRight": "10px",
}

# グラフ表示エリア
GRAPH_CONTAINER_STYLE = {
    "margin": "20px",
    "background": COLORS["white"],
    "borderRadius": "10px",
    "padding": "10px",
    "boxShadow": "0 2px 10px rgba(0,0,0,0.1)",
}

GRAPH_STYLE = {
    "width": "100%",
    "height": "600px",
    "border": "1px solid #ddd",
    "borderRadius": "5px",
}
