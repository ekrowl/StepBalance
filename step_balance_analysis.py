import pandas as pd
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output

# --- Load data ---
df = pd.read_csv("MasterWorkload.csv")
df['Session Date'] = pd.to_datetime(df['Session Date'])

# --- Calculate Step Balance Difference ---
df['StepBalanceDiff'] = df['Step Balance (R)'] - df['Step Balance (L)']

# --- Create week ranges ---
df['WeekStart'] = df['Session Date'] - pd.to_timedelta(df['Session Date'].dt.weekday, unit='d')
df['WeekEnd'] = df['WeekStart'] + pd.Timedelta(days=6)
df['WeekLabel'] = df['WeekStart'].dt.strftime('%b %d') + " - " + df['WeekEnd'].dt.strftime('%b %d')

# Map each week label to a unique ID for dropdown
week_options = df[['WeekLabel', 'WeekStart']].drop_duplicates().sort_values('WeekStart')
week_options_list = [{"label": w, "value": w} for w in week_options['WeekLabel']]

# --- Dash App ---
app = Dash(__name__)

app.layout = html.Div([
    html.H1("Step Balance Dashboard by Week"),

    html.Label("Select Week:"),
    dcc.Dropdown(
        id="week-dropdown",
        options=week_options_list,
        value=week_options_list[0]['value'],
        clearable=False
    ),

    dcc.Graph(id="step-balance-chart")
])

@app.callback(
    Output("step-balance-chart", "figure"),
    Input("week-dropdown", "value")
)
def update_chart(selected_week):
    # Filter dataframe to selected week
    week_df = df[df['WeekLabel'] == selected_week]

    # Aggregate by player (average for that week)
    player_df = week_df.groupby("Player Name")['StepBalanceDiff'].mean().reset_index()

    # Determine fixed x-axis range across all weeks
    x_min = df['StepBalanceDiff'].min() - 5
    x_max = df['StepBalanceDiff'].max() + 5

    # Bar colors
    bar_colors = player_df['StepBalanceDiff'].apply(
        lambda x: "grey" if abs(x) < 5 else ("blue" if x > 0 else "red")
    )

    # Hover text
    hover_texts = [
        f"<b>{name}</b><br>Step Balance (R-L): {diff:.1f}"
        for name, diff in zip(player_df["Player Name"], player_df["StepBalanceDiff"])
    ]

    # Create figure
    fig = go.Figure(go.Bar(
        y=player_df["Player Name"],
        x=player_df["StepBalanceDiff"],
        orientation="h",
        marker_color=bar_colors,
        hovertext=hover_texts,
        hoverinfo="text",
        opacity=0.8
    ))

    fig.update_layout(
        title=f"Step Balance (R-L) — {selected_week}",
        xaxis_title="Step Balance Difference (R - L)",
        yaxis_title="Player",
        template="plotly_white",
        height=700,
        showlegend=False,
        xaxis=dict(range=[x_min, x_max])  # Fixed scale
    )

    return fig

if __name__ == "__main__":
    app.run(debug=True)
