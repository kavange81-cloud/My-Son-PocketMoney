from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="용돈 기입장", page_icon="💸", layout="wide")

CSV_COLUMNS = ["date", "item", "amount", "category"]
DEFAULT_CATEGORIES = ["식비", "교통", "쇼핑", "문화", "저축", "기타"]
DATA_DIR = Path(__file__).parent / "data"
DB_FILE = DATA_DIR / "ledger.db"


@st.cache_resource
def get_db_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    connection = sqlite3.connect(DB_FILE, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    ensure_table(connection)
    return connection


def ensure_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            item TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()


def load_entries() -> pd.DataFrame:
    try:
        connection = get_db_connection()
    except Exception as exc:
        st.error(f"데이터베이스 연결 실패: {exc}")
        return pd.DataFrame(columns=CSV_COLUMNS)

    query = "SELECT date, item, amount, category FROM ledger ORDER BY date DESC, id DESC"
    data = pd.read_sql_query(query, connection)
    if data.empty:
        return pd.DataFrame(columns=CSV_COLUMNS)

    data["date"] = pd.to_datetime(data["date"])
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce").fillna(0)
    return data.sort_values("date", ascending=False)


def save_entry(entry_date, item: str, amount: float, category: str) -> None:
    connection = get_db_connection()
    connection.execute(
        "INSERT INTO ledger (date, item, amount, category) VALUES (?, ?, ?, ?)",
        (
            pd.to_datetime(entry_date).strftime("%Y-%m-%d"),
            item.strip(),
            float(amount),
            category.strip(),
        ),
    )
    connection.commit()


def format_currency(value: float) -> str:
    return f"{int(value):,}원"


def render_summary(data: pd.DataFrame) -> None:
    total_amount = int(data["amount"].sum()) if not data.empty else 0
    total_count = len(data)
    latest_date = data["date"].max().strftime("%Y-%m-%d") if not data.empty else "-"

    col1, col2, col3 = st.columns(3)
    col1.metric("총 지출", format_currency(total_amount))
    col2.metric("저장 건수", f"{total_count}건")
    col3.metric("최근 입력일", latest_date)


def render_table(data: pd.DataFrame) -> None:
    if data.empty:
        st.info("아직 저장된 내역이 없습니다.")
        return

    table_data = data.copy()
    table_data["date"] = table_data["date"].dt.strftime("%Y-%m-%d")
    table_data["amount"] = table_data["amount"].map(format_currency)
    table_data = table_data.rename(
        columns={
            "date": "날짜",
            "item": "항목",
            "amount": "금액",
            "category": "카테고리",
        }
    )
    st.dataframe(table_data, use_container_width=True, hide_index=True)


def render_pie_chart(data: pd.DataFrame) -> None:
    if data.empty:
        st.info("차트로 표시할 내역이 없습니다.")
        return

    chart_data = data.groupby("category", as_index=False)["amount"].sum()
    fig = px.pie(
        chart_data,
        names="category",
        values="amount",
        hole=0.35,
        title="카테고리별 지출 비중",
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig, use_container_width=True)


def main() -> None:
    st.title("용돈 기입장")
    st.caption("날짜, 항목, 금액, 카테고리를 입력하고 SQLite에 저장하는 앱입니다.")

    st.subheader("내역 입력")
    input_col1, input_col2 = st.columns(2)
    with input_col1:
        entry_date = st.date_input("날짜")
        item = st.text_input("항목", placeholder="예: 점심, 버스비")
    with input_col2:
        amount = st.number_input("금액", min_value=0, step=1000)
        category = st.selectbox("카테고리", DEFAULT_CATEGORIES)

    submitted = st.button("저장", type="primary", use_container_width=True)

    if submitted:
        if not item.strip():
            st.error("항목을 입력해 주세요.")
        elif amount <= 0:
            st.error("금액은 0보다 커야 합니다.")
        else:
            save_entry(entry_date, item, amount, category)
            st.success("내역이 데이터베이스에 저장되었습니다.")

    data = load_entries()
    render_summary(data)

    st.sidebar.header("조회 필터")
    if data.empty:
        filtered_data = data
    else:
        min_date = data["date"].min().date()
        max_date = data["date"].max().date()
        filter_dates = st.sidebar.date_input(
            "조회 기간",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )

        if isinstance(filter_dates, tuple) and len(filter_dates) == 2:
            start_date, end_date = filter_dates
        else:
            start_date = end_date = filter_dates

        filtered_data = data[
            (data["date"].dt.date >= start_date) & (data["date"].dt.date <= end_date)
        ]

    left_col, right_col = st.columns([1.2, 1])
    with left_col:
        st.subheader("저장된 내역")
        render_table(filtered_data)
    with right_col:
        st.subheader("지출 분석")
        render_pie_chart(filtered_data)


if __name__ == "__main__":
    main()