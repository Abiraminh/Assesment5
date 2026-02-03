import streamlit as st
import requests

st.title("Healthcare Clinical Assistant")

name = st.text_input("Patient Name")
question = st.text_input("Ask a question")

if st.button("Submit"):
    res = requests.get(
        "http://127.0.0.1:8000/ask",
        params={"name": name, "question": question}
    )

    data = res.json()
    # st.write("RAW RESPONSE:", data)

    if "answer" in data:
        st.subheader("Answer")
        st.write(data["answer"])
        st.subheader("Hospital Policy Used")
        for p in data["policies"]:
            st.write("•", p)


        # st.subheader("Patient Record")
        # st.write(data["patient"])
    else:
        st.error(data.get("error", "Unknown error"))
