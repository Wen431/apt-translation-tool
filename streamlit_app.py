import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="CSV字段分析工具", page_icon="📊", layout="wide")

if "file_loaded" not in st.session_state:
    st.session_state.file_loaded = False
    st.session_state.file_path = None
    st.session_state.all_columns = []
    st.session_state.total_rows = 0
    st.session_state.encoding = None

def read_csv_safe(path, **kwargs):
    for enc in ["utf-8", "utf-8-sig", "gbk", "gb2312", "latin1"]:
        try:
            return pd.read_csv(path, encoding=enc, **kwargs)
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise ValueError(f"无法识别文件编码: {path}")

def scan_columns(path):
    df = read_csv_safe(path, nrows=0)
    return df.columns.tolist()

def count_rows(path):
    with open(path, "r", encoding=st.session_state.encoding or "utf-8", errors="ignore") as f:
        return sum(1 for _ in f) - 1

def get_file_size(path):
    return Path(path).stat().st_size

st.title("📊 CSV字段分析工具")
st.markdown("---")

current_dir = Path.cwd()
csv_files = sorted([f for f in current_dir.glob("*.csv") if f.is_file()])

if not csv_files:
    st.warning("⚠️ 当前目录下没有找到CSV文件")
    st.stop()

with st.sidebar:
    st.header("⚙️ 设置")
    preview_rows = st.slider("预览行数", 5, 200, 20, 5)

tab_scan, tab_preview, tab_full = st.tabs(["📁 扫描全字段", "👁️ 预览部分数据", "🚀 展示全量数据"])

with tab_scan:
    st.header("第1步：选择文件并扫描字段")

    file_options = {f.name: f for f in csv_files}
    selected_name = st.selectbox("选择CSV文件", list(file_options.keys()))

    if selected_name:
        fp = file_options[selected_name]
        size_mb = get_file_size(fp) / 1024 / 1024
        st.info(f"📄 **{selected_name}** | 大小: {size_mb:.2f} MB")

        if st.button("🔍 扫描字段", type="primary", key="scan_btn"):
            with st.spinner("正在扫描字段..."):
                try:
                    cols = scan_columns(fp)
                    st.session_state.file_loaded = True
                    st.session_state.file_path = str(fp)
                    st.session_state.all_columns = cols
                    st.session_state.total_rows = count_rows(fp)
                    st.session_state.encoding = "utf-8"
                    st.success(f"✅ 扫描完成！发现 **{len(cols)}** 个字段，共 **{st.session_state.total_rows}** 行数据")
                except Exception as e:
                    st.error(f"❌ 扫描失败: {e}")

    if st.session_state.file_loaded:
        st.subheader(f"📋 全部字段列表（共 {len(st.session_state.all_columns)} 个）")

        header_df = read_csv_safe(st.session_state.file_path, nrows=5)
        field_info = []
        for col in st.session_state.all_columns:
            dtype = str(header_df[col].dtype)
            sample = str(header_df[col].iloc[0]) if len(header_df) > 0 else ""
            field_info.append({"字段名": col, "数据类型": dtype, "示例值": sample[:80]})

        st.dataframe(pd.DataFrame(field_info), use_container_width=True, hide_index=True)

with tab_preview:
    if not st.session_state.file_loaded:
        st.warning("⚠️ 请先在「扫描全字段」标签页中选择文件并扫描")
        st.stop()

    st.header("第2步：选择字段并预览")

    selected_cols = st.multiselect(
        "选择要查看的字段",
        st.session_state.all_columns,
        default=st.session_state.all_columns[:10],
        key="preview_cols"
    )

    if not selected_cols:
        st.warning("⚠️ 请至少选择一个字段")
        st.stop()

    st.info(f"📌 已选 **{len(selected_cols)}** 个字段 | 预览前 **{preview_rows}** 行")

    if st.button("👁️ 加载预览数据", type="primary", key="preview_btn"):
        with st.spinner(f"正在加载前 {preview_rows} 行..."):
            try:
                preview_df = read_csv_safe(
                    st.session_state.file_path,
                    usecols=selected_cols,
                    nrows=preview_rows
                )
                st.session_state._preview_df = preview_df
                st.success(f"✅ 预览数据加载完成: {preview_df.shape[0]} 行 × {preview_df.shape[1]} 列")
            except Exception as e:
                st.error(f"❌ 加载失败: {e}")

    if "_preview_df" in st.session_state and st.session_state._preview_df is not None:
        pdf = st.session_state._preview_df
        st.dataframe(pdf, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("预览行数", len(pdf))
        col2.metric("选中字段数", len(pdf.columns))
        col3.metric("文件总行数", st.session_state.total_rows)

with tab_full:
    if not st.session_state.file_loaded:
        st.warning("⚠️ 请先在「扫描全字段」标签页中选择文件并扫描")
        st.stop()

    st.header("第3步：展示全量数据")

    full_cols = st.multiselect(
        "选择要展示的字段",
        st.session_state.all_columns,
        default=st.session_state.all_columns[:10],
        key="full_cols"
    )

    if not full_cols:
        st.warning("⚠️ 请至少选择一个字段")
        st.stop()

    st.warning(f"⚠️ 即将加载全量数据: **{st.session_state.total_rows}** 行 × **{len(full_cols)}** 字段")

    if st.button("🚀 加载全量数据", type="primary", key="full_btn"):
        with st.spinner("正在加载全量数据，请耐心等待..."):
            try:
                full_df = read_csv_safe(
                    st.session_state.file_path,
                    usecols=full_cols
                )
                st.session_state._full_df = full_df
                st.session_state._full_cols = full_cols
                st.success(f"✅ 全量数据加载完成: {full_df.shape[0]} 行 × {full_df.shape[1]} 列")
            except Exception as e:
                st.error(f"❌ 加载失败: {e}")

    if "_full_df" in st.session_state and st.session_state._full_df is not None:
        fdf = st.session_state._full_df
        fcols = st.session_state._full_cols

        st.dataframe(fdf, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("总行数", f"{len(fdf):,}")
        col2.metric("总字段数", len(fcols))
        col3.metric("文件大小", f"{get_file_size(st.session_state.file_path) / 1024 / 1024:.2f} MB")

        with st.expander("📊 数据统计摘要"):
            st.dataframe(fdf.describe(include="all"), use_container_width=True)

        st.subheader("💾 导出数据")
        file_name = Path(st.session_state.file_path).name

        dl_col1, dl_col2 = st.columns(2)
        with dl_col1:
            csv_bytes = fdf.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "📥 导出 CSV",
                data=csv_bytes,
                file_name=f"export_{file_name}",
                mime="text/csv"
            )
        with dl_col2:
            from io import BytesIO
            buf = BytesIO()
            fdf.to_excel(buf, index=False, engine="openpyxl")
            st.download_button(
                "📥 导出 Excel",
                data=buf.getvalue(),
                file_name=f"export_{file_name.replace('.csv', '.xlsx')}",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        if st.button("🔄 重置", key="reset_btn"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()
