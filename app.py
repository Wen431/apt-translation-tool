import streamlit as st
import pandas as pd
import os
import time
from datetime import datetime
import tempfile
import shutil

# 导入核心处理逻辑
try:
    from subscription_filter import check_rules, extract_domain
    from csv_pipeline import ALL_COLUMNS, DEFAULT_COLUMNS, run_pipeline
except ImportError:
    st.error("核心模块导入失败，请确保 subscription_filter.py 和 csv_pipeline.py 在当前目录下")

# 页面配置
st.set_page_config(page_title="Pandas CSV 数据处理器", page_icon="🐼", layout="wide")

def init_state():
    if 'processed_df' not in st.session_state:
        st.session_state.processed_df = None
    if 'raw_df_preview' not in st.session_state:
        st.session_state.raw_df_preview = None
    if 'all_columns' not in st.session_state:
        st.session_state.all_columns = []
    if 'temp_file_path' not in st.session_state:
        st.session_state.temp_file_path = None

def save_uploaded_file(uploaded_file):
    """保存上传的文件到临时位置"""
    try:
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, uploaded_file.name)
        with open(temp_path, 'wb') as f:
            f.write(uploaded_file.getvalue())
        st.session_state.temp_file_path = temp_path
        return temp_path
    except Exception as e:
        st.warning(f"保存临时文件时出现警告: {e}")
        st.session_state.temp_file_path = None
        return None

def cleanup_temp_file():
    """清理临时文件"""
    if st.session_state.temp_file_path and os.path.exists(st.session_state.temp_file_path):
        try:
            temp_dir = os.path.dirname(st.session_state.temp_file_path)
            shutil.rmtree(temp_dir, ignore_errors=True)
            st.session_state.temp_file_path = None
        except Exception as e:
            st.warning(f"清理临时文件时出现警告: {e}")
        st.session_state.temp_file_path = None

def process_large_file(target_file, selected_columns, use_filter, trim_length, do_translate, use_chunk, file_size_mb):
    """处理大文件的完整函数"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        if use_chunk:
            # 分块处理模式
            status_text.text("🔄 使用分块模式处理大文件...")
            
            chunk_size = 10000  # 每个分块的大小
            processed_chunks = []
            total_rows = 0
            
            # 第一次遍历：统计总行数
            with st.spinner("正在统计总行数..."):
                for chunk in pd.read_csv(target_file, usecols=selected_columns, chunksize=chunk_size, encoding='utf-8-sig'):
                    total_rows += len(chunk)
            
            st.info(f"📊 文件总行数: {total_rows:,}")
            
            # 第二次遍历：实际处理
            processed_count = 0
            for i, chunk in enumerate(pd.read_csv(target_file, usecols=selected_columns, chunksize=chunk_size, encoding='utf-8-sig')):
                progress = (i + 1) * chunk_size / total_rows
                progress_bar.progress(min(progress, 1.0))
                status_text.text(f"🔄 正在处理分块 {i+1}... ({processed_count:,} / {total_rows:,} 行)")
                
                # 应用过滤规则
                if use_filter:
                    if 'sender' in chunk.columns and 'subject' in chunk.columns:
                        mask = chunk.apply(
                            lambda row: not check_rules(
                                str(row.get('sender','')), 
                                str(row.get('subject','')), 
                                str(row.get('content',''))
                            ), 
                            axis=1
                        )
                        chunk = chunk[mask]
                
                # 应用裁剪
                if trim_length > 0 and 'content' in chunk.columns:
                    chunk['content'] = chunk['content'].astype(str).str.slice(0, trim_length)
                
                processed_chunks.append(chunk)
                processed_count += len(chunk)
            
            # 合并所有分块
            with st.spinner("正在合并处理结果..."):
                full_df = pd.concat(processed_chunks, ignore_index=True)
            
            progress_bar.progress(1.0)
            status_text.text("✅ 处理完成！")
            
        else:
            # 内存模式
            status_text.text("🔄 使用内存模式快速处理...")
            progress_bar.progress(0.3)
            
            # 1. 加载全量数据 (仅加载选中的列以节省内存)
            with st.spinner("正在加载数据..."):
                full_df = pd.read_csv(target_file, usecols=selected_columns, encoding='utf-8-sig')
            
            progress_bar.progress(0.5)
            total_rows = len(full_df)
            status_text.text(f"🔄 已加载 {total_rows:,} 行数据，正在处理...")
            
            # 2. 执行 Pandas 过滤逻辑
            if use_filter:
                with st.spinner("正在应用过滤规则..."):
                    if 'sender' in full_df.columns and 'subject' in full_df.columns:
                        mask = full_df.apply(
                            lambda row: not check_rules(
                                str(row.get('sender','')), 
                                str(row.get('subject','')), 
                                str(row.get('content',''))
                            ), 
                            axis=1
                        )
                        full_df = full_df[mask]
            
            progress_bar.progress(0.7)
            
            # 3. 裁剪
            if trim_length > 0 and 'content' in full_df.columns:
                with st.spinner("正在裁剪内容..."):
                    full_df['content'] = full_df['content'].astype(str).str.slice(0, trim_length)
            
            progress_bar.progress(1.0)
            status_text.text("✅ 处理完成！")
        
        # 保存结果到 session_state
        st.session_state.processed_df = full_df
        st.success(f"✅ 处理完成！总计 {total_rows:,} 行 -> 剩余 {len(full_df):,} 行")
        
    except Exception as e:
        st.error(f"全量处理出错: {e}")
        st.exception(e)
        return
    
    finally:
        progress_bar.progress(1.0)
        status_text.text("✅ 处理完成！")

def main():
    init_state()
    
    # 侧边栏信息
    with st.sidebar:
        st.header("📊 系统信息")
        st.info(f"🕒 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 内存使用情况
        try:
            import psutil
            mem = psutil.virtual_memory()
            st.info(f"💾 系统内存使用: {mem.percent:.1f}%")
        except ImportError:
            pass

    # --- 第一步：扫描全字段 ---
    st.header("1️⃣ 扫描全字段")
    
    # 支持文件上传和本地路径两种方式
    st.warning("🚨 **重要说明**: Streamlit上传限制为200MB，大文件请使用本地路径方式！")
    
    # 文件上传区域（仅支持小文件）
    uploaded_file = st.file_uploader(
        "📁 上传CSV文件 (最大200MB):", 
        type=['csv'],
        accept_multiple_files=False,
        help="📝 **支持格式**: CSV文件\n📊 **上传限制**: 200MB以内\n⚠️ **注意**: 大文件请使用下方本地路径方式"
    )
    
    st.error("❌ **重要**: 4GB大文件无法通过上传处理，请使用本地路径输入方式")
    
    # 本地路径输入（备选方案）
    st.info("💡 **或者** 输入本地文件路径:")
    path_input = st.text_input(
        "请输入 CSV 完整路径:", 
        placeholder="C:\\data\\4gb_file.csv",
        help="📝 **提示**: 手动输入完整路径，或从文件资源管理器中复制文件路径\n\n📋 **示例**: C:\\Users\\Core\\Desktop\\son_of_student_C\\APT 确定(腾蛟新增）-20260407_102248.csv"
    )
    
    # 快速输入按钮
    if st.button("🔧 快速输入目标文件路径"):
        target_path = r"C:\Users\Core\Desktop\son_of_student_C\APT 确定(腾蛟新增）-20260407_102248.csv"
        st.session_state.path_input = target_path
        st.rerun()
    
    target_file = None
    file_size_mb = 0
    
    # 处理上传的文件
    if uploaded_file is not None:
        file_size_mb = uploaded_file.size / (1024 * 1024)
        file_size_gb = file_size_mb / 1024
        
        st.warning(f"🚨 **注意**: 文件大小 {file_size_gb:.2f} GB，可能超过Streamlit上传限制")
        st.info(f"📁 文件大小: {file_size_mb:.2f} MB")
        
        # 检查文件大小，如果太大则提示使用本地路径
        if file_size_mb > 200:  # 大于200MB
            st.error(f"❌ **上传失败**: 文件大小超过200MB限制")
            st.error(f"💡 **解决方案**: 请使用本地路径输入方式")
            st.info(f"📋 **操作步骤**:")
            st.info(f"   1. 在下方输入框中输入文件完整路径")
            st.info(f"   2. 或点击快速输入按钮")
            st.info(f"   3. 文件路径: C:\\Users\\Core\\Desktop\\son_of_student_C\\APT 确定(腾蛟新增）-20260407_102248.csv")
            st.error("⛔ **无法处理上传的大文件，请使用本地路径方式")
            return
        
        # 如果文件大小在限制内，继续处理
        target_file = uploaded_file
        st.success(f"✅ **文件上传成功！**: {uploaded_file.name}")
        
        if file_size_mb > 1000:  # 大于1GB
            st.error(f"🚨 **检测到大文件**: {file_size_gb:.2f} GB")
            st.success(f"✅ 已上传文件，准备处理大文件...")
            st.info("💡 系统将自动使用分块处理模式")
        else:
            st.info(f"📁 文件大小: {file_size_mb:.2f} MB")
    
    # 处理本地路径
    elif path_input and os.path.exists(path_input):
        target_file = path_input
        file_size_mb = os.path.getsize(path_input) / (1024 * 1024)
        file_size_gb = file_size_mb / 1024
        
        if file_size_mb > 1000:  # 大于1GB
            st.error(f"🚨 **检测到大文件**: {file_size_gb:.2f} GB")
            st.success(f"✅ 已选择文件路径，准备处理大文件...")
            st.info("💡 系统将自动使用分块处理模式")
        else:
            st.info(f"📁 文件大小: {file_size_mb:.2f} MB")
    elif path_input:
        st.error(f"❌ 文件路径不存在: {path_input}")
    else:
        st.info("💡 请选择上传文件或输入CSV文件的完整路径")

    if target_file:
        try:
            # --- 第一步：扫描全字段 ---
            with st.spinner("🔍 正在扫描全字段..."):
                if isinstance(target_file, str):
                    # 本地文件 - 只读取表头获取字段名
                    header_df = pd.read_csv(target_file, nrows=0, encoding='utf-8-sig')
                else:
                    # 上传的文件 - 只读取表头获取字段名
                    header_df = pd.read_csv(target_file, nrows=0, encoding='utf-8-sig')
                
                st.session_state.all_columns = header_df.columns.tolist()
                
                # 显示扫描结果
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.success(f"✅ 成功扫描到 {len(st.session_state.all_columns)} 个字段")
                with col2:
                    if file_size_mb > 1000:
                        st.error(f"🚨 {file_size_gb:.1f}GB大文件")
                
                # 展示所有字段
                st.write("**📋 所有字段列表:**")
                cols_per_row = 3
                for i in range(0, len(st.session_state.all_columns), cols_per_row):
                    cols = st.columns(cols_per_row)
                    for j, col in enumerate(st.session_state.all_columns[i:i+cols_per_row]):
                        cols[j].write(f"• `{col}`")
                
        except Exception as e:
            st.error(f"❌ 扫描字段失败: {e}")
            return

        # --- 第二步：字段选择 ---
        st.markdown("---")
        st.header("2️⃣ 字段选择")
        
        # 字段搜索和筛选
        search_text = st.text_input("🔍 搜索字段名称:", placeholder="输入关键字快速筛选字段...")
        
        if search_text:
            filtered_columns = [col for col in st.session_state.all_columns if search_text.lower() in col.lower()]
            st.info(f"🔍 找到 {len(filtered_columns)} 个匹配字段")
        else:
            filtered_columns = st.session_state.all_columns
        
        # 多选组件让用户选择字段
        selected_columns = st.multiselect(
            "🎯 请勾选您需要的目标字段:",
            options=filtered_columns,
            default=filtered_columns[:min(3, len(filtered_columns))]  # 默认选择前3个
        )

        if not selected_columns:
            st.warning("⚠️ 请至少选择一个字段以继续")
            return

        st.success(f"✅ 已选择 {len(selected_columns)} 个字段")
        st.write("**📊 选择的字段:**")
        for i, col in enumerate(selected_columns):
            st.write(f"{i+1}. `{col}`")
        
        # 保存选择的字段到session state
        st.session_state.selected_columns = selected_columns

        # --- 第三步：预览部分数据 ---
        st.markdown("---")
        st.header("3️⃣ 预览部分数据 (前 10 行)")
        
        try:
            with st.spinner("📊 正在加载预览数据..."):
                # 针对大文件的优化预览
                if isinstance(target_file, str):
                    # 本地文件 - 使用分块读取优化
                    if file_size_mb > 1000:  # 大于1GB
                        st.info(f"🚀 大文件优化模式: 仅加载前10行数据，避免内存溢出")
                    
                    # 仅加载选中的字段和前 10 行
                    df_preview = pd.read_csv(target_file, usecols=selected_columns, nrows=10, encoding='utf-8-sig')
                else:
                    # 上传的文件 - 直接读取
                    df_preview = pd.read_csv(target_file, usecols=selected_columns, nrows=10, encoding='utf-8-sig')
                
                # 显示数据统计
                st.info(f"📈 数据预览: {len(selected_columns)} 个字段，前 10 行")
                
                # 交互式表格
                st.dataframe(
                    df_preview, 
                    use_container_width=True,
                    height=400,
                    hide_index=True,
                    column_config={
                        col: st.column_config.TextColumn(
                            col,
                            width="medium",
                            help=f"字段: {col}"
                        ) for col in selected_columns
                    }
                )
                
                # 数据质量检查
                st.write("**🔍 数据质量预览:**")
                for col in selected_columns:
                    null_count = df_preview[col].isnull().sum()
                    unique_count = df_preview[col].nunique()
                    st.write(f"• `{col}`: {null_count}个空值, {unique_count}个不同值")
                    
        except Exception as e:
            st.error(f"❌ 加载预览失败: {e}")
            st.error("💡 建议: 检查文件格式或使用本地路径方式")
            return

        # --- 第四步：全量数据处理 ---
        st.markdown("---")
        st.header("4️⃣ 全量数据处理")
        
        # 显示处理信息
        st.info(f"📋 **处理配置**:")
        st.write(f"• 📁 文件大小: {file_size_mb:.2f} MB ({file_size_gb:.2f} GB)")
        st.write(f"• 📊 字段数量: {len(selected_columns)}")
        st.write(f"• 🎯 处理字段: {', '.join(selected_columns[:3])}{'...' if len(selected_columns) > 3 else ''}")
        
        # 配置选项
        col1, col2, col3 = st.columns(3)
        with col1:
            use_filter = st.checkbox("🔍 启用过滤", value=True, help="过滤订阅/广告内容")
        with col2:
            trim_length = st.number_input("✂️ 裁剪长度", min_value=0, value=325, help="正文长度限制，0为不裁剪")
        with col3:
            do_translate = st.checkbox("🌐 启用翻译", value=False, help="使用AI翻译文本")
        
        # 大文件处理模式
        if file_size_mb > 1000:
            st.warning(f"🚨 **检测到大文件**: {file_size_mb:.2f} MB ({file_size_gb:.2f} GB)")
            
            # 自动选择处理模式
            process_mode = st.radio(
                "🔄 处理模式选择:",
                [
                    "⚡ 自动模式 (推荐) - 系统自动选择最佳处理方式",
                    "🧠 内存模式 - 速度快但占用内存多",
                    "🔧 分块模式 - 内存友好但速度较慢"
                ],
                index=0  # 默认自动模式
            )
            
            if process_mode == "⚡ 自动模式 (推荐)":
                use_chunk = file_size_mb > 2000  # 大于2GB自动使用分块
                st.info("🤖 系统将根据文件大小自动选择最佳处理模式")
            elif process_mode == "🧠 内存模式":
                use_chunk = False
                st.warning("⚠️ 内存模式可能导致内存不足，请确保系统有足够内存")
            else:
                use_chunk = True
                st.info("🔧 分块模式将逐步处理文件，内存使用更稳定")
        else:
            use_chunk = False
            st.success(f"✅ 小文件模式 ({file_size_mb:.2f} MB) - 使用内存模式")
        
        # 执行处理按钮
        if st.button("🚀 开始全量数据处理", type="primary", use_container_width=True):
            process_large_file(
                target_file=target_file,
                selected_columns=selected_columns,
                use_filter=use_filter,
                trim_length=trim_length,
                do_translate=do_translate,
                use_chunk=use_chunk,
                file_size_mb=file_size_mb
            )

    # --- 最终区：全量结果展示 ---
    if st.session_state.processed_df is not None:
        st.markdown("#### 📋 处理后的全量数据")
        
        # 数据统计
        result_df = st.session_state.processed_df
        st.info(f"📊 处理结果: {len(result_df):,} 行 × {len(result_df.columns)} 列")
        
        # 显示数据（分页显示以避免性能问题）
        st.dataframe(
            result_df, 
            use_container_width=True,
            height=600
        )
        
        # 下载按钮
        @st.cache_data
        def convert_df_to_csv(df):
            return df.to_csv(index=False, encoding='utf-8-sig')
        
        csv_data = convert_df_to_csv(result_df)
        st.download_button(
            label="📥 下载全量处理结果 (CSV)",
            data=csv_data,
            file_name=f"processed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime='text/csv'
        )
    else:
        st.info("💡 请先在上方上传或指定 CSV 文件路径")
    
    # 页面底部的清理提示
    if st.session_state.temp_file_path:
        st.caption(f"💾 临时文件已保存到: {st.session_state.temp_file_path}")

if __name__ == "__main__":
    main()