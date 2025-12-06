"""
اختبار بسيط لـ Dashboard
"""
import streamlit as st

st.title("Test Dashboard")
st.write("إذا رأيت هذه الرسالة، فـ Streamlit يعمل بشكل صحيح!")

if st.button("اختبار"):
    st.success("✓ يعمل!")


