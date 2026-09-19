from __future__ import annotations

import streamlit as st

from .core import build_from_cache


def main() -> None:
    st.set_page_config(page_title="Customer 360", layout="wide")
    st.title("Retail Customer 360")
    path = st.text_input("Local cache", "data/online_retail.parquet")
    try:
        data = build_from_cache(path)
        st.metric("Customers", len(data))
        st.dataframe(data, use_container_width=True)
    except (FileNotFoundError, OSError, ValueError) as exc:
        st.info(f"Run `retail-c360` first: {exc}")

if __name__ == "__main__":
    main()
