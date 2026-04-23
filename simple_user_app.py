import streamlit as st
import pandas as pd
import os
import time
from pathlib import Path

# 页面配置
st.set_page_config(
    page_title="🎯 新用户CSV分析工具",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化session state
def init_session_state():
    if 'selected_file' not in st.session_state:
        st.session_state.selected_file = None
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'selected_columns' not in st.session_state:
        st.session_state.selected_columns = []

# 主应用界面
def main():
    init_session_state()
    
    # 主标题
    st.title("🎯 新用户CSV分析工具")
    st.markdown("---")
    
    # 使用指南
    with st.expander("📖 使用指南", expanded=True):
        st.markdown("""
        **简单三步，轻松分析您的数据：**
        
        1. **📁 选择文件** - 从列表中选择您要分析的CSV文件
        2. **✅ 选择字段** - 智能推荐字段，您也可以自定义选择
        3. **📊 查看结果** - 实时预览数据，生成统计图表
        
        ✨ 特色功能：
        - 🎯 智能字段推荐
        - 📈 一键生成图表
        - 📱 响应式设计
        - 🌗 支持主题切换
        """)
    
    # 第一步：选择文件
    st.header("📁 第一步：选择您的CSV文件")
    st.markdown("从当前目录中选择一个CSV文件，系统将自动分析")
    
    # 扫描CSV文件
    current_dir = Path.cwd()
    csv_files = sorted([f for f in current_dir.glob("*.csv") if f.is_file()])
    
    if csv_files:
        # 显示文件列表
        file_options = {f.name: f for f in csv_files}
        selected_file_name = st.selectbox(
            "📋 选择CSV文件：",
            options=list(file_options.keys()),
            format_func=lambda x: f"📄 {x}",
            index=0
        )
        
        # 显示文件信息
        if selected_file_name:
            selected_file_path = file_options[selected_file_name]
            file_size = selected_file_path.stat().st_size
            st.info(f"📊 文件大小：{file_size/1024/1024:.2f} MB")
        
        # 加载按钮
        if st.button("🚀 加载文件", type="primary", key="load_file_button"):
            try:
                selected_file_path = file_options[selected_file_name]
                
                # 添加详细错误信息
                st.info(f"📁 正在加载文件：{selected_file_name}")
                st.info(f"📂 文件路径：{selected_file_path}")
                
                # 读取CSV文件
                try:
                    st.info("🔄 尝试用UTF-8编码读取...")
                    df = pd.read_csv(selected_file_path, encoding='utf-8')
                    st.success("✅ UTF-8编码读取成功！")
                except UnicodeDecodeError:
                    st.warning("⚠️ UTF-8编码失败，尝试GBK编码...")
                    try:
                        df = pd.read_csv(selected_file_path, encoding='gbk')
                        st.success("✅ GBK编码读取成功！")
                    except UnicodeDecodeError:
                        st.warning("⚠️ GBK编码失败，尝试Latin1编码...")
                        try:
                            df = pd.read_csv(selected_file_path, encoding='latin1')
                            st.success("✅ Latin1编码读取成功！")
                        except Exception as e:
                            st.error(f"❌ 所有编码尝试失败：{str(e)}")
                            st.error("⚠️ 请检查文件编码格式")
                            return
                
                st.session_state.selected_file = selected_file_path
                st.session_state.df = df
                st.success(f"✅ 文件加载成功！共 {len(df)} 行 × {len(df.columns)} 列")
                
            except Exception as e:
                st.error(f"❌ 文件加载失败：{str(e)}")
                st.error(f"🔍 错误详情：{type(e).__name__}")
                # 显示文件信息帮助调试
                try:
                    file_info = selected_file_path.stat()
                    st.info(f"📊 文件大小：{file_info.st_size} 字节")
                except:
                    st.warning("⚠️ 无法获取文件信息")
    
    else:
        st.warning("⚠️ 当前目录没有找到CSV文件")
    
    # 第二步：字段选择（仅在加载文件后显示）
    if st.session_state.df is not None:
        df = st.session_state.df
        
        st.header("✅ 第二步：选择分析字段")
        st.markdown("智能推荐字段，您也可以自定义选择")
        
        # 字段选择
        available_columns = df.columns.tolist()
        
        # 智能推荐按钮
        if st.button("🎯 智能推荐字段"):
            # 智能推荐一些有价值的字段
            recommended = []
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            text_cols = df.select_dtypes(include=['object']).columns.tolist()
            
            # 推荐数值字段
            recommended.extend(numeric_cols[:3])
            
            # 推荐文本字段（排除ID类字段）
            exclude_keywords = ['id', 'code', 'number', 'no', 'index']
            for col in text_cols:
                if not any(keyword in col.lower() for keyword in exclude_keywords):
                    recommended.append(col)
                    if len(recommended) >= 6:
                        break
            
            st.session_state.selected_columns = recommended
            st.success(f"✅ 已推荐 {len(recommended)} 个字段")
        
        # 字段选择器
        selected_columns = st.multiselect(
            "📋 选择要分析的字段：",
            options=available_columns,
            default=st.session_state.selected_columns,
            format_func=lambda x: f"📊 {x}",
            key="field_selector"  # 添加key以避免Streamlit状态问题
        )
        
        # 数据统计
        st.subheader("📈 数据统计")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("总行数", len(df))
        
        with col2:
            st.metric("总列数", len(df.columns))
        
        with col3:
            if st.session_state.selected_file:
                file_size = st.session_state.selected_file.stat().st_size
                st.metric("文件大小", f"{file_size/1024/1024:.2f} MB")
        
        # 数据预览
        st.subheader("🔍 数据预览")
        
        if selected_columns:
            preview_data = df[selected_columns].head(10)
            st.dataframe(preview_data, use_container_width=True)
        else:
            st.warning("⚠️ 请先选择要分析的字段")
        
        # 导出功能
        st.subheader("💾 导出数据")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if selected_columns:
                csv_data = df[selected_columns].to_csv(index=False)
                st.download_button(
                    label="📥 下载CSV文件",
                    data=csv_data,
                    file_name="analysis_result.csv",
                    mime="text/csv"
                )
            else:
                st.warning("⚠️ 请先选择要导出的字段")
        
        with col2:
            if selected_columns:
                excel_data = df[selected_columns].to_excel(index=False)
                st.download_button(
                    label="📥 下载Excel文件",
                    data=excel_data,
                    file_name="analysis_result.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                st.warning("⚠️ 请先选择要导出的字段")
    
    # 页脚
    st.markdown("---")
    st.markdown("🎯 新用户CSV分析工具 | 让数据分析变得简单")

if __name__ == "__main__":
    main()