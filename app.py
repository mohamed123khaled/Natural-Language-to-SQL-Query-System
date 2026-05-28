import streamlit as st
import pandas as pd
import plotly.express as px

from sql_agent import generate_sql
from db import run_query
from analyzer_agent import generate_insight
from cache import save_cache, get_cache
from audit import log_event  

st.set_page_config(
    page_title="ShopTalk AI",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 ShopTalk AI - Multi Agent System")

if "history" not in st.session_state:
    st.session_state.history = []

question = st.chat_input("Ask anything about your data...")

if question:
    # ===== CACHE =====
    cached_result = get_cache(question)

    if cached_result is not None:
        df = cached_result
        sql = "Loaded From Cache"
    else:
        sql = generate_sql(question)
        df = run_query(sql)
        save_cache(question, df)

    # ===== INSIGHT =====
    insight = generate_insight(df)

    # ===== SAVE TO SESSION HISTORY =====
    st.session_state.history.append({
        "question": question,
        "sql": sql,
        "df": df,
        "insight": insight
    })
    
    log_event("SUCCESS", question, sql, insight) 

# ===== DISPLAY CHAT & DASHBOARDS =====
for i, chat in enumerate(st.session_state.history):
    
    with st.chat_message("user"):
        st.write(chat["question"])

    with st.chat_message("assistant"):
        df = chat["df"]
        
        if df is not None:
            # 1. عرض الـ SQL المولد في مكان جانبي أو مجمع
            with st.expander("🔍 View Generated SQL", expanded=False):
                st.code(chat["sql"], language="sql")

            st.write("### 📊 Data Dashboard Summary")
            
            # 2. استخراج الأعمدة الرقمية لعمل حسابات ذكية لكروت الـ KPIs
            numeric_cols = df.select_dtypes(include="number").columns

            if len(numeric_cols) > 0:
                target_col = numeric_cols[0]
                
                # إنشاء 3 كروت إحصائية سريعة بشكل ديناميكي من البيانات
                kpi1, kpi2, kpi3 = st.columns(3)
                with kpi1:
                    st.metric(label=f"🔢 Total Records", value=len(df))
                with kpi2:
                    # حساب المجموع الكلي للعمود الرقمي الأول
                    total_val = df[target_col].sum()
                    st.metric(label=f"💰 Total {target_col}", value=f"{total_val:,.2f}" if total_val > 1000 else f"{total_val}")
                with kpi3:
                    # حساب المتوسط
                    avg_val = df[target_col].mean()
                    st.metric(label=f"📈 Average {target_col}", value=f"{avg_val:,.2f}" if avg_val > 1000 else f"{avg_val:.2f}")
                
                st.write("---")

            # 3. تقسيم الشاشة لنصفين: النصف الأيمن للشارت، والنصف الأيسر للـ AI Insight والجدول
            col_chart, col_data = st.columns([5, 5])

            with col_chart:
                st.subheader("💡 Visual Insights")
                if len(numeric_cols) > 0:
                    # اختيار نوع الشارت
                    chart_type = st.selectbox(
                        "Choose Chart Type",
                        ["bar", "line", "pie", "scatter", "histogram"],
                        key=f"chart_type_{i}" 
                    )

                    x_col = df.columns[0]
                    y_col = numeric_cols[0]

                    if chart_type == "bar":
                        fig = px.bar(df, x=x_col, y=y_col, color=x_col)
                    elif chart_type == "line":
                        fig = px.line(df, x=x_col, y=y_col, markers=True)
                    elif chart_type == "pie":
                        fig = px.pie(df, names=x_col, values=y_col)
                    elif chart_type == "scatter":
                        fig = px.scatter(df, x=x_col, y=y_col, color=x_col)
                    elif chart_type == "histogram":
                        fig = px.histogram(df, x=x_col)

                    # عرض الشارت ليمتد على كامل مساحة العمود
                    st.plotly_chart(fig, use_container_width=True, key=f"plotly_chart_{i}")
                else:
                    st.info("No numeric data found to build visual charts.")

            with col_data:
                # عرض الـ AI Insight في كارت ملون ومنفصل
                st.subheader("🧠 AI Executive Insight")
                st.info(chat["insight"])
                
                # عرض جدول البيانات التفصيلي تحت الـ Insight
                st.subheader("📋 Query Results Data")
                st.dataframe(df, use_container_width=True)
                
            st.write("---")