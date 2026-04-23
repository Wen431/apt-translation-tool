"""
APT数据处理和翻译系统
功能：
1. CSV预览、过滤、自动分割、裁剪
2. 三种翻译模式：跳过翻译、原字段追加、新建列（_zh）
3. 集成NLLB翻译接口，多语言自动检测和翻译成中文
"""

import streamlit as st
import pandas as pd
import numpy as np
import os
import time
from datetime import datetime
import sys

# 添加当前目录到路径
sys.path.append(os.path.dirname(__file__))

# 导入NLLB翻译器
try:
    from nllb_translator import NLLBTranslator
    nllb_translator = NLLBTranslator()
    TRANSLATOR_AVAILABLE = True
except Exception as e:
    st.warning(f"翻译器初始化失败: {e}，将使用模拟翻译")
    TRANSLATOR_AVAILABLE = False
    nllb_translator = None

# 页面配置
st.set_page_config(
    page_title="APT数据翻译系统",
    page_icon="🌐",
    layout="wide"
)

# 标题
st.title("🌐 APT数据处理和翻译系统")
st.markdown("---")

# 侧边栏配置
st.sidebar.header("📁 文件配置")
file_path = st.sidebar.text_input(
    "CSV文件路径",
    value="APT 确定(腾蛟新增）-20260407_102248 (1).csv"
)

# 检查文件是否存在
if not os.path.exists(file_path):
    st.error(f"❌ 文件不存在: {file_path}")
    st.info("请确保CSV文件在正确的路径")
    st.stop()

file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
st.sidebar.info(f"📊 文件大小: {file_size:.2f} MB")

# 主界面
tab1, tab2, tab3, tab4 = st.tabs([
    "📖 数据预览", 
    "🔍 数据过滤", 
    "✂️ 数据处理",
    "🌐 翻译设置"
])

# ============ Tab 1: 数据预览 ============
with tab1:
    st.header("📖 CSV数据预览")
    
    # 预览设置
    col1, col2 = st.columns([3, 1])
    with col1:
        preview_rows = st.slider("预览行数", 10, 1000, 100, step=10)
    with col2:
        st.write("")  # 间距
    
    # 加载数据
    try:
        with st.spinner("正在加载数据..."):
            # 只读取前preview_rows行
            df_preview = pd.read_csv(file_path, nrows=preview_rows, encoding='utf-8')
        
        st.success(f"✅ 成功加载 {len(df_preview)} 行数据")
        
        # 显示数据
        st.dataframe(df_preview, use_container_width=True)
        
        # 显示列信息
# ============ Tab 1: 数据预览 ============
        col_info = []
        for col in df_preview.columns:
    
    preview_rows = st.slider("预览行数", 10, 1000, 100)
    
    try:
        with st.spinner("正在加载预览..."):
            df_preview = pd.read_csv(file_path, nrows=preview_rows, encoding='utf-8')
        
        st.success(f"✅ 加载 {len(df_preview)} 行")
        
        # 显示列
        st.subheader("📋 可用列")
        columns = df_preview.columns.tolist()
        
        # 推荐翻译列
        recommended = ['subject', 'content', 'from', 'rcpt', 'url']
        available_recommended = [col for col in recommended if col in columns]
        
        if available_recommended:
            st.info(f"推荐翻译列: {', '.join(available_recommended)}")
        
        # 列选择
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(df_preview.head(10), use_container_width=True)
        
        with col2:
            st.subheader("列信息")
            col_info = []
            for col in columns:
                dtype = str(df_preview[col].dtype)
                non_null = df_preview[col].notna().sum()
                sample = str(df_preview[col].iloc[0])[:50] if non_null > 0 else "N/A"
                col_info.append({
                    "列名": col,
                    "类型": dtype,
                    "非空": f"{non_null}/{preview_rows}",
                    "示例": sample
                })
            
            st.dataframe(pd.DataFrame(col_info), use_container_width=True)
        
    except Exception as e:
        st.error(f"❌ 加载失败: {e}")
        format_func=lambda x: x[1],
        index=0
    )
    
    st.info(f"当前模式: **{translation_mode[1]}**")
    
    # 选择要翻译的列
    st.subheader("🎯 选择要翻译的列")
    
    # 可翻译的列（文本列）
    translatable_columns = []
    if 'df_processed' in st.session_state:
        df = st.session_state['df_processed']
        translatable_columns = [col for col in df.columns 
                               if df[col].dtype == 'object']
    else:
        st.warning("请先在'数据处理'标签页中处理数据")
        st.stop()
    
    translation_columns = st.multiselect(
        "选择需要翻译的列",
        options=translatable_columns,
        default=[col for col in ['subject', 'content'] if col in translatable_columns]
    )
    
    st.write(f"将翻译 {len(translation_columns)} 列")
    
    # 翻译预览
    if translation_columns and st.checkbox("📖 显示翻译预览"):
        df = st.session_state['df_processed']
        
        st.subheader("翻译预览（前10条）")
        
        preview_data = []
        for idx in range(min(10, len(df))):
            row_data = {}
            for col in translation_columns:
                original = str(df[col].iloc[idx])[:100] if pd.notna(df[col].iloc[idx]) else ""
                
                # 检测语言
                if TRANSLATOR_AVAILABLE and nllb_translator:
                    if nllb_translator.is_chinese_text(original):
                        translated = "[已是中文]"
                    else:
                        # 这里简化处理，实际应该调用翻译API
                        translated = "[待翻译]"
                else:
                    translated = "[翻译器不可用]"
                
                row_data[col] = {
                    "原文": original,
                    "译文": translated
                }
            
            preview_data.append({
                "行号": idx + 1,
                "原文": "\n".join([f"{k}: {v['原文']}" for k, v in row_data.items()]),
                "译文": "\n".join([f"{k}: {v['译文']}" for k, v in row_data.items()])
            })
        
        preview_df = pd.DataFrame(preview_data)
        st.dataframe(preview_df, use_container_width=True)
    
    # 开始翻译
    st.subheader("🚀 开始翻译")
    
    if st.button("▶️ 开始翻译", type="primary", disabled=not translation_columns):
        if not translation_columns:
            st.warning("请先选择要翻译的列")
            st.stop()
        
        if not TRANSLATOR_AVAILABLE:
            st.error("翻译器不可用，请检查NLLB服务是否启动")
            st.stop()
        
        df = st.session_state['df_processed']
        
        with st.spinner("正在翻译（这可能需要很长时间）..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            total_rows = len(df)
            translated_count = 0
            
            # 翻译每一行
            for idx in range(total_rows):
                for col in translation_columns:
                    original = str(df[col].iloc[idx]) if pd.notna(df[col].iloc[idx]) else ""
                    
                    if not original or original == "nan":
                        continue
                    
                    # 检测是否需要翻译
                    if nllb_translator.is_chinese_text(original):
                        continue
                    
                    try:
                        # 翻译
                        if translation_mode[0] == "skip":
                            # 跳过模式
                            continue
                        elif translation_mode[0] == "append":
                            # 原字段追加模式
                            translated = nllb_translator.translate(original)
                            df.at[idx, col] = f"{original} [翻译: {translated}]"
                        elif translation_mode[0] == "new_column":
                            # 新建列模式
                            new_col_name = f"{col}_zh"
                            if new_col_name not in df.columns:
                                df[new_col_name] = ""
                            translated = nllb_translator.translate(original)
                            df.at[idx, new_col_name] = translated
                        
                        translated_count += 1
                        
                    except Exception as e:
                        st.warning(f"翻译失败 (行{idx}, 列{col}): {e}")
                
                # 更新进度
                if idx % 100 == 0:
                    progress = (idx + 1) / total_rows
                    progress_bar.progress(progress)
                    status_text.text(f"正在翻译: {idx + 1}/{total_rows} 行")
            
            progress_bar.progress(1.0)
            status_text.text("翻译完成！")
            
            # 保存翻译后的数据
            st.session_state['df_translated'] = df
            
            st.success(f"✅ 翻译完成！共翻译 {translated_count} 个字段")
            
            # 显示结果预览
            st.subheader("📖 翻译结果预览")
            st.dataframe(df.head(20), use_container_width=True)
    
    # 下载翻译结果
    if 'df_translated' in st.session_state:
        st.subheader("📥 下载翻译结果")
        
        csv = st.session_state['df_translated'].to_csv(index=False, encoding='utf-8')
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "📥 下载完整翻译结果 (CSV)",
                csv,
                f"translated_{timestamp}.csv",
                "text/csv",
                key='download_full_translated'
            )
        
        with col2:
            # 截取前10000行下载
            if len(st.session_state['df_translated']) > 10000:
                df_small = st.session_state['df_translated'].head(10000)
                csv_small = df_small.to_csv(index=False, encoding='utf-8')
                st.download_button(
                    "📥 下载前10000行 (CSV)",
                    csv_small,
                    f"translated_{timestamp}_10k.csv",
                    "text/csv",
                    key='download_partial_translated'
                )

# 页脚
st.markdown("---")
st.markdown(
    "🔧 **APT数据处理和翻译系统** | "
    f"翻译器状态: {'✅ 可用' if TRANSLATOR_AVAILABLE else '❌ 不可用'}"
)
