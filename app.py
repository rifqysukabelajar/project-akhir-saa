import time
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Knapsack: Greedy vs DP", layout="wide")
st.title("0/1 Knapsack: Greedy vs. Dynamic Programming")
st.caption("Strategi & Analisis Algoritma — Optimasi Pemilihan Barang")

DEFAULT_ITEMS = [
    {"Nama Barang": "Barang A", "Berat": 10, "Nilai": 60},
    {"Nama Barang": "Barang B", "Berat": 20, "Nilai": 100},
    {"Nama Barang": "Barang C", "Berat": 30, "Nilai": 120},
]


def solve_greedy(items: list[dict], capacity: int) -> dict:
    start = time.perf_counter()
    enriched = []
    for item in items:
        w = int(item["Berat"])
        v = int(item["Nilai"])
        raw_ratio = (v / w) if w > 0 else 0.0
        enriched.append({
            **item,
            "Berat": w,
            "Nilai": v,
            "_raw_ratio": raw_ratio,
            "Rasio (V/W)": round(raw_ratio, 4),
        })

    sorted_items = sorted(enriched, key=lambda x: x["_raw_ratio"], reverse=True)
    rem_cap = capacity
    total_weight = 0
    total_value = 0
    selected = []

    for it in sorted_items:
        if it["Berat"] <= rem_cap:
            selected.append(it)
            rem_cap -= it["Berat"]
            total_weight += it["Berat"]
            total_value += it["Nilai"]

    display_table = [
        {k: v for k, v in row.items() if k != "_raw_ratio"}
        for row in sorted_items
    ]

    elapsed_ms = (time.perf_counter() - start) * 1000
    return {
        "total_value": total_value,
        "total_weight": total_weight,
        "selected": selected,
        "sorted_table": display_table,
        "time_ms": elapsed_ms,
    }


def solve_dp(items: list[dict], capacity: int) -> dict:
    start = time.perf_counter()
    n = len(items)
    weights = [int(x["Berat"]) for x in items]
    values = [int(x["Nilai"]) for x in items]

    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wi, vi = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            if wi <= w:
                dp[i][w] = max(dp[i - 1][w], vi + dp[i - 1][w - wi])
            else:
                dp[i][w] = dp[i - 1][w]

    # Backtracking mencari item terpilih
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(items[i - 1])
            w -= weights[i - 1]
    selected.reverse()

    elapsed_ms = (time.perf_counter() - start) * 1000
    return {
        "total_value": dp[n][capacity],
        "total_weight": sum(int(x["Berat"]) for x in selected),
        "selected": selected,
        "dp_table": dp,
        "time_ms": elapsed_ms,
    }


# Sidebar: Kapasitas & Input Barang
st.sidebar.header("Pengaturan Knapsack")
capacity = st.sidebar.number_input("Kapasitas Maksimum (W)", min_value=1, max_value=500, value=50)

if "items_df" not in st.session_state:
    st.session_state.items_df = pd.DataFrame(DEFAULT_ITEMS)

if st.sidebar.button("Reset ke Kasus Greedy Gagal Optimal"):
    st.session_state.items_df = pd.DataFrame(DEFAULT_ITEMS)
    st.session_state.pop("knapsack_editor", None)
    st.rerun()

st.subheader("Daftar Barang")
edited_df = st.data_editor(
    st.session_state.items_df,
    num_rows="dynamic",
    use_container_width=True,
    key="knapsack_editor",
)

items_clean = []
if edited_df is not None and not edited_df.empty:
    for _, row in edited_df.iterrows():
        nama = row.get("Nama Barang")
        if pd.notna(nama) and str(nama).strip():
            berat_num = pd.to_numeric(row.get("Berat"), errors="coerce")
            nilai_num = pd.to_numeric(row.get("Nilai"), errors="coerce")
            berat_val = 0 if pd.isna(berat_num) else max(0, int(berat_num))
            nilai_val = 0 if pd.isna(nilai_num) else max(0, int(nilai_num))
            items_clean.append({
                "Nama Barang": str(nama).strip(),
                "Berat": berat_val,
                "Nilai": nilai_val,
            })

if st.button("Hitung & Bandingkan", type="primary"):
    if not items_clean:
        st.warning("Masukkan minimal satu barang dengan nama yang valid terlebih dahulu.")
    else:
        greedy_res = solve_greedy(items_clean, int(capacity))
        dp_res = solve_dp(items_clean, int(capacity))

        if dp_res["total_value"] > greedy_res["total_value"]:
            st.info(
                f"Pada kasus ini, **Dynamic Programming** menghasilkan nilai lebih optimal "
                f"(**{dp_res['total_value']}**) dibanding **Greedy** (**{greedy_res['total_value']}**)."
            )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Greedy (Rasio Nilai/Berat)")
            st.metric("Total Nilai", greedy_res["total_value"])
            st.metric("Total Berat", f"{greedy_res['total_weight']} / {capacity}")
            st.caption(f"Waktu eksekusi: {greedy_res['time_ms']:.4f} ms | Kompleksitas: O(n log n)")
            st.write("**Barang terpilih:**", [x["Nama Barang"] for x in greedy_res["selected"]] or "-")
            st.dataframe(pd.DataFrame(greedy_res["sorted_table"]), use_container_width=True)

        with col2:
            st.markdown("### Dynamic Programming (0/1 Optimal)")
            st.metric("Total Nilai", dp_res["total_value"])
            st.metric("Total Berat", f"{dp_res['total_weight']} / {capacity}")
            st.caption(f"Waktu eksekusi: {dp_res['time_ms']:.4f} ms | Kompleksitas: O(n × W)")
            st.write("**Barang terpilih:**", [x["Nama Barang"] for x in dp_res["selected"]] or "-")

            if capacity <= 40 and len(items_clean) <= 15:
                row_labels = ["0 (Awal)"] + [f"{i+1}. {it['Nama Barang']}" for i, it in enumerate(items_clean)]
                col_labels = [f"W={w}" for w in range(capacity + 1)]
                st.dataframe(pd.DataFrame(dp_res["dp_table"], index=row_labels, columns=col_labels), use_container_width=True)
            else:
                st.info("Tabel DP disembunyikan agar tampilan tetap ringkas (muncul otomatis saat kapasitas ≤ 40 dan jumlah barang ≤ 15).")