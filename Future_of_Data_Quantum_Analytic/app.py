import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Future of Data - Quantum Analytics", layout="wide")
st.title("⚛️ Future of Data: Quantum Analytics")
st.write("Interactive analysis of simulated quantum-vs-classical benchmark data.")

df = pd.read_csv("quantum_analytics_data.csv")

c1, c2, c3 = st.columns(3)
c1.metric("Average Speedup", f"{df.Speedup.mean():.2f}x")
c2.metric("Average Accuracy", f"{df.Accuracy.mean()*100:.2f}%")
c3.metric("Maximum Qubits", int(df.Qubits.max()))

st.subheader("Average Speedup by Algorithm")
algo = df.groupby("Algorithm", as_index=False).agg(
    Avg_Speedup=("Speedup", "mean"),
    Avg_Accuracy=("Accuracy", "mean")
)
st.plotly_chart(
    px.bar(algo, x="Algorithm", y="Avg_Speedup",
           title="Average Quantum Speedup by Algorithm"),
    use_container_width=True
)

st.subheader("Qubits vs Speedup")
st.plotly_chart(
    px.scatter(df, x="Qubits", y="Speedup", color="Algorithm",
               hover_data=["Accuracy"],
               title="Qubits vs Speedup"),
    use_container_width=True
)

st.subheader("Performance Summary")
st.dataframe(algo.sort_values("Avg_Speedup", ascending=False),
             use_container_width=True)

best = algo.sort_values("Avg_Speedup", ascending=False).iloc[0]
st.success(f"Best simulated algorithm by average speedup: {best.Algorithm} ({best.Avg_Speedup:.2f}x).")

st.info("Note: The dataset is synthetic and is intended for learning/portfolio demonstration. It does not claim real-world quantum advantage.")
