"""Alert boxes like the ones in the sketch. Shows the alerts Prolog computes (prolog/alerts/).

Usage in any page:
    from config.screen.alerts_ui import show_alerts
    show_alerts(year, month)                                  # all of them
    show_alerts(year, month, ["pending", "deficit"])          # only those
"""
import streamlit as st
import puente_prolog as pl

STYLES = {  # background, text, icon
    "error": ("#FCE6E4", "#A12720", "⛔"),
    "warn": ("#FCEBDD", "#7A3608", "⚠️"),
    "ok": ("#DDF4EA", "#0A6B49", "✅"),
}


def box(text, level="warn"):
    """Draw one colored alert box."""
    bg, fg, icon = STYLES.get(level, STYLES["warn"])
    st.markdown(f'<div role="alert" style="background:{bg};color:{fg};padding:12px 14px;border-radius:10px;'
                f'font-size:14px;line-height:1.5;margin-bottom:8px">{icon}&nbsp; {text}</div>',
                unsafe_allow_html=True)


def show_alerts(year, month, types=None, empty=None):
    """Draw the month's alerts. Returns True if there was any. `empty`: text shown when there are none."""
    alerts = pl.alerts(year, month, types)
    for a in alerts:
        box(a["message"], "error" if a["level"] == "error" else "warn")
    if not alerts and empty:
        st.caption(empty)
    return bool(alerts)
