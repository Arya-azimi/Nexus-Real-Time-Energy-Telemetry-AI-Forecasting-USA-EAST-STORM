import dash
from dash import dcc, html, Input, Output, State, ctx
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import pandas as pd
import joblib
import os

EXTERNAL_STYLESHEETS = [
    dbc.themes.CYBORG,
    "https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Roboto+Mono:wght@400;700&display=swap"
]

app = dash.Dash(
    __name__,
    external_stylesheets=EXTERNAL_STYLESHEETS,
    suppress_callback_exceptions=True
)
app.title = "Smart Grid Nexus"

app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body { font-family: 'Rajdhani', sans-serif; background-color: #050505; color: #fff; margin: 0; padding: 0; overflow-x: hidden; }

            /* Custom Scrollbar */
            ::-webkit-scrollbar { width: 8px; background: #050505; }
            ::-webkit-scrollbar-thumb { background: #222; border-radius: 4px; }
            ::-webkit-scrollbar-thumb:hover { background: #00F0FF; }

            /* Typography & Neon FX */
            .neon-text-info { color: #00F0FF; text-shadow: 0 0 10px rgba(0, 240, 255, 0.4); font-family: 'Roboto Mono', monospace; }
            .neon-text-success { color: #39FF14; text-shadow: 0 0 10px rgba(57, 255, 20, 0.4); font-family: 'Roboto Mono', monospace; }
            .neon-text-danger { color: #FF003C; text-shadow: 0 0 10px rgba(255, 0, 60, 0.4); font-family: 'Roboto Mono', monospace; }

            /* Glassmorphism Cards */
            .glass-card {
                background: rgba(15, 15, 15, 0.6);
                border: 1px solid rgba(255, 255, 255, 0.03);
                border-radius: 12px;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
                backdrop-filter: blur(8px);
                padding: 20px;
                transition: transform 0.3s ease, border-color 0.3s ease;
            }
            .glass-card:hover { border-color: rgba(0, 240, 255, 0.2); transform: translateY(-3px); }

            /* Sidebar & Labels */
            .sidebar-panel { background: #080808; border-right: 1px solid #1a1a1a; height: 100vh; padding: 30px 25px; }
            .kpi-label { font-size: 11px; letter-spacing: 2.5px; color: #666; font-weight: 700; margin-bottom: 8px; text-transform: uppercase; }

            /* Select Input Override */
            .form-select { background-color: #111 !important; color: #fff !important; border: 1px solid #333 !important; font-family: 'Roboto Mono', monospace; font-size: 14px; box-shadow: none !important; }
            .form-select:focus { border-color: #00F0FF !important; box-shadow: 0 0 10px rgba(0,240,255,0.2) !important; }

            /* Dash Slider Overrides */
            .rc-slider-track { background-color: #00F0FF !important; }
            .rc-slider-rail { background-color: #222 !important; }
            .rc-slider-handle { border: 2px solid #00F0FF !important; background-color: #050505 !important; box-shadow: 0 0 10px rgba(0,240,255,0.5) !important; margin-top: -4px !important; }
            .rc-slider-handle:active { box-shadow: 0 0 15px rgba(0,240,255,0.8) !important; }
            .rc-slider-mark-text { color: #555 !important; font-family: 'Roboto Mono', monospace; font-size: 10px; margin-top: 5px; }
            .rc-slider-tooltip-inner { background-color: #0a0a0a !important; border: 1px solid #00F0FF !important; color: #00F0FF !important; font-family: 'Roboto Mono', monospace; font-size: 12px; box-shadow: 0 0 15px rgba(0,240,255,0.3) !important; border-radius: 6px; padding: 4px 8px; }
            .rc-slider-tooltip-arrow { border-top-color: #00F0FF !important; }

            /* Action Buttons */
            .btn-action { background: transparent; border: 1px solid #333; color: #aaa; transition: all 0.3s ease; border-radius: 8px; font-weight: 600; letter-spacing: 1px; }
            .btn-action:hover { border-color: #fff; color: #fff; }
            .btn-play { border-color: #39FF14; color: #39FF14; }
            .btn-play:hover { background: rgba(57, 255, 20, 0.1); box-shadow: 0 0 15px rgba(57, 255, 20, 0.3); color: #39FF14; border-color: #39FF14; }
            .btn-pause { border-color: #FFB300; color: #FFB300; }
            .btn-pause:hover { background: rgba(255, 179, 0, 0.1); box-shadow: 0 0 15px rgba(255, 179, 0, 0.3); color: #FFB300; border-color: #FFB300; }
            .btn-reset { border-color: #FF003C; color: #FF003C; }
            .btn-reset:hover { background: rgba(255, 0, 60, 0.1); box-shadow: 0 0 15px rgba(255, 0, 60, 0.3); color: #FF003C; border-color: #FF003C; }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

AVAILABLE_REGIONS = ["PJM_Load", "AEP", "COMED", "DAYTON", "DEOK", "DOM", "DUQ", "EKPC", "FE", "NI", "PJME", "PJMW"]
CACHE = {}


def load_assets(region):
    if region in CACHE:
        return CACHE[region]["df"], CACHE[region]["model"]

    model_path = f"../models/{region}_forecast.pkl"
    data_path = f"../outputs/{region}_processed.csv"

    model = joblib.load(model_path) if os.path.exists(model_path) else None

    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
        df["Datetime"] = pd.to_datetime(df["Datetime"])
        df = df.sort_values("Datetime").reset_index(drop=True)
        if model is not None:
            df["Prediction"] = model.predict(df.drop(["Datetime", "Load"], axis=1))
        CACHE[region] = {"df": df, "model": model}
        return df, model
    return None, None


sidebar = html.Div([
    html.Div([
        html.H2([html.Span("⚡ GRID", style={"color": "#00F0FF"}), " NEXUS"],
                className="fw-bold mb-0",
                style={"letterSpacing": "2px", "fontSize": "28px"})
    ], className="mb-4"),

    html.Hr(style={"borderColor": "#222", "marginBottom": "40px"}),

    html.Div("OPERATING REGION", className="kpi-label"),
    dbc.Select(
        id="region-selector",
        options=[{"label": r, "value": r} for r in AVAILABLE_REGIONS],
        value="PJM_Load",
        className="mb-5"
    ),

    html.Div("CHART WINDOW (HOURS)", className="kpi-label"),
    html.Div(
        dcc.Slider(
            id="window-slider", min=50, max=500, step=50, value=150,
            marks={50: '50', 250: '250', 500: '500'},
            tooltip={"placement": "top", "always_visible": True}
        ),
        className="mb-5 px-2"
    ),

    html.Div("REFRESH RATE (MS)", className="kpi-label"),
    html.Div(
        dcc.Slider(
            id="speed-slider", min=100, max=2000, step=100, value=500,
            marks={100: '100', 1000: '1K', 2000: '2K'},
            tooltip={"placement": "top", "always_visible": True}
        ),
        className="mb-5 px-2"
    ),

    html.Div([
        dbc.Button("⏸ PAUSE STREAM", id="play-pause-btn", n_clicks=0, className="w-100 btn-action btn-pause mb-3"),
        dbc.Button("🔄 RESET SYSTEM", id="reset-btn", n_clicks=0, className="w-100 btn-action btn-reset")
    ], style={"marginTop": "60px"})
], className="sidebar-panel")

content = html.Div([
    dbc.Row([
        dbc.Col(html.Div([
            html.Div("SYSTEM TIMESTAMP", className="kpi-label"),
            html.Div(id="kpi-time", className="fs-4 fw-bold",
                     style={"fontFamily": "'Roboto Mono', monospace", "color": "#eee"})
        ], className="glass-card"), width=3),

        dbc.Col(html.Div([
            html.Div("ACTUAL DEMAND", className="kpi-label"),
            html.Div(id="kpi-actual", className="fs-4 fw-bold neon-text-info")
        ], className="glass-card"), width=3),

        dbc.Col(html.Div([
            html.Div("AI FORECAST", className="kpi-label"),
            html.Div(id="kpi-pred", className="fs-4 fw-bold neon-text-success")
        ], className="glass-card"), width=3),

        dbc.Col(html.Div([
            html.Div("GRID STATUS", className="kpi-label"),
            html.Div(id="kpi-status", className="fs-4 fw-bold")
        ], className="glass-card"), width=3),
    ], className="mb-4 gx-4"),

    dbc.Row([
        dbc.Col(html.Div([
            dcc.Graph(id="live-graph", style={"height": "70vh"}, config={'displayModeBar': False, 'scrollZoom': True})
        ], className="glass-card", style={"padding": "15px"}), width=12)
    ]),

    dcc.Interval(id="clock", interval=500, n_intervals=0, disabled=False),
    dcc.Store(id="stream-index", data=0)
], style={"padding": "30px 40px", "backgroundColor": "#050505", "minHeight": "100vh"})

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col(sidebar, width=2, className="p-0"),
        dbc.Col(content, width=10, className="p-0")
    ])
], fluid=True, className="p-0")


@app.callback(
    Output("clock", "interval"),
    Input("speed-slider", "value")
)
def update_speed(speed):
    return speed


@app.callback(
    [Output("clock", "disabled"),
     Output("play-pause-btn", "children"),
     Output("play-pause-btn", "className")],
    Input("play-pause-btn", "n_clicks"),
    State("clock", "disabled")
)
def toggle_play_state(n_clicks, is_disabled):
    if n_clicks > 0:
        if is_disabled:
            return False, "⏸ PAUSE STREAM", "w-100 btn-action btn-pause mb-3"
        else:
            return True, "▶ RESUME STREAM", "w-100 btn-action btn-play mb-3"
    return False, "⏸ PAUSE STREAM", "w-100 btn-action btn-pause mb-3"


@app.callback(
    Output("stream-index", "data"),
    [Input("clock", "n_intervals"),
     Input("reset-btn", "n_clicks"),
     Input("region-selector", "value")],
    State("stream-index", "data")
)
def update_index(n_intervals, reset_clicks, region, current_index):
    trigger = ctx.triggered_id
    if trigger in ["reset-btn", "region-selector"]:
        return 0
    elif trigger == "clock":
        return current_index + 1
    return current_index


@app.callback(
    [Output("kpi-time", "children"),
     Output("kpi-actual", "children"),
     Output("kpi-pred", "children"),
     Output("kpi-status", "children"),
     Output("kpi-status", "className"),
     Output("live-graph", "figure")],
    Input("stream-index", "data"),
    [State("region-selector", "value"),
     State("window-slider", "value")]
)
def render_dashboard(current_step, region, window_size):
    df, _ = load_assets(region)
    if df is None:
        empty_fig = go.Figure().update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)',
                                              paper_bgcolor='rgba(0,0,0,0)')
        return "-", "-", "-", "ERROR", "fs-4 fw-bold neon-text-danger", empty_fig

    total_rows = len(df)
    start_point = max(0, total_rows - 2000)

    target_idx = start_point + current_step
    if target_idx >= total_rows:
        target_idx = total_rows - 1

    window_start = max(0, target_idx - window_size)
    window_df = df.iloc[window_start: target_idx + 1]
    latest = window_df.iloc[-1]

    actual = latest["Load"]
    pred = latest["Prediction"]
    time_str = latest["Datetime"].strftime("%Y-%m-%d %H:%00")

    max_load = df["Load"].max()
    is_critical = actual > max_load * 0.85
    status_text = "CRITICAL" if is_critical else "OPTIMAL"
    status_class = "fs-4 fw-bold neon-text-danger" if is_critical else "fs-4 fw-bold neon-text-success"

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=window_df["Datetime"], y=window_df["Load"],
        mode='lines', name='ACTUAL',
        line=dict(color='#00F0FF', width=2.5),
        fill='tozeroy', fillcolor='rgba(0, 240, 255, 0.05)'
    ))

    fig.add_trace(go.Scatter(
        x=window_df["Datetime"], y=window_df["Prediction"],
        mode='lines', name='FORECAST',
        line=dict(color='#39FF14', width=2, dash='solid'),
        opacity=0.9
    ))

    fig.update_layout(
        template="plotly_dark",
        margin=dict(l=5, r=5, t=10, b=5),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(color="#888", family="Roboto Mono", size=11)),
        xaxis=dict(showgrid=False, title="", color="#555", tickfont=dict(family="Roboto Mono")),
        yaxis=dict(showgrid=True, gridcolor='rgba(255, 255, 255, 0.03)', title="", color="#555",
                   tickfont=dict(family="Roboto Mono")),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        uirevision='constant_string_id',
        hovermode="x unified"
    )

    return time_str, f"{actual:,.0f} MW", f"{pred:,.0f} MW", status_text, status_class, fig


if __name__ == "__main__":
    app.run(debug=True, port=8050)