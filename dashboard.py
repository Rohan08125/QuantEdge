from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from edge.data import read_prices, returns
from edge.model import METHODS, Policy, contributions, frontier, moments, optimize, risk, stress
from edge.study import archive, backtest

st.set_page_config(page_title="QuantEdge | Portfolio lab", layout="wide")
colors = ["#00786B","#D28C28","#425CA3","#854877","#688C9B","#BC5854"]


def chart(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=5,r=12,b=5,t=10),
                      legend=dict(orientation="h",y=-.2), hovermode="x unified",
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    fig.update_yaxes(gridcolor="#DFE7EB")
    st.plotly_chart(fig, config={"displaylogo":False})


@st.cache_data(max_entries=8, show_spinner="Solving allocation and rolling portfolios…")
def research(x,b,p,window,step,fee):
    current = x.tail(window)
    w = optimize(current,p)
    return w, frontier(current,p), backtest(x,b,p,window,step,fee)


def main():
    with st.sidebar:
        st.title("QuantEdge")
        st.caption("PORTFOLIO RESEARCH   /   01")
        upload = st.file_uploader("Adjusted levels · CSV",type="csv")
        if upload is None:
            with Path("synthetic.csv").open() as f:
                prices = read_prices(f)
        else:
            prices = read_prices(upload,st.checkbox("Carry one missing quote forward"))
        benchmark = st.selectbox("Benchmark",list(prices), index=len(prices.columns)-1)
        options = [a for a in prices if a != benchmark]
        assets = st.multiselect("Universe",options,options)
        if len(assets) < 2:
            raise ValueError("Choose at least two assets.")
        method = st.selectbox("Objective",METHODS)
        fallback = method == METHODS[2] and st.checkbox(
            "Use minimum variance on infeasible Sharpe rebalances", value=True)
        window = st.number_input("Estimation sessions",20,1260,252)
        step = st.selectbox("Rebalance every (sessions)",[5,21,63,126],1)
        fee = st.number_input("Cost per traded dollar (bp)",0,500,10)
        with st.expander("Mandate & estimation",expanded=True):
            floor = st.slider("Weight floor (%)",-50,0,0)
            cap = st.slider("Weight ceiling (%)",5,100,max(45,int(np.ceil(100/len(assets)))))
            leverage = st.slider("Gross exposure limit",1.,2.,1.,.1)
            turn = st.slider("Gross trade limit (%)",0,400,50) if st.checkbox("Limit later trades") else None
            shrink = st.slider("Diagonal shrinkage (%)",0,100,25)
            rf = st.number_input("Annual risk-free rate (%)",-10.,30.,0.)
            penalty = st.number_input("Risk aversion",.1,100.,4.) if method == METHODS[1] else 4.
    p = Policy(method,floor/100,cap/100,leverage,None if turn is None else turn/100,
               shrink/100,rf/100,penalty,fallback)
    r = returns(prices)
    x,b = r[assets],r[benchmark]
    if len(r) < window + 3:
        raise ValueError(f"Need at least {window+4} price rows. Reduce estimation sessions or add history.")
    current = x.tail(window)
    st.caption(("SYNTHETIC DATA   /   OFFLINE STUDY" if upload is None else "USER DATA   /   VERIFY ADJUSTMENTS")
               + f"     •     {len(x):,} sessions     •     {prices.index[-1]:%d %b %Y}")
    st.title("Portfolio lab")
    st.write(f"**{method}**   ·   {len(assets)} assets   ·   Benchmark  /  {benchmark}")
    if prices.attrs["filled"]:
        st.warning(f"{prices.attrs['filled']} quotes carried forward. Check stale-price effects.")
    w, curve, (net, results, trades) = research(x,b,p,window,step,fee)
    count = trades.Objective.str.contains("fallback").sum()
    if count:
        st.warning(f"{count} rebalances used minimum variance. See the trade audit for dates.")
    st.caption(f"OUT OF SAMPLE    /    {net.index[0]:%d %b %Y} — {net.index[-1]:%d %b %Y}    /    NET OF COSTS")
    for col, key in zip(st.columns(4),["CAGR","Volatility","Sharpe","Drawdown"]):
        fmt = ".2f" if key == "Sharpe" else ".2%"
        col.metric(key,format(results.loc["Strategy",key],fmt),
                   help="Computed from strategy returns across the evaluation period.",border=True)
    perf,allocation,loss,data = st.tabs(["Performance","Allocation","Risk & stress","Data audit"])
    with perf:
        st.subheader("Growth of 100")
        wealth = pd.concat([pd.DataFrame(1.,index=[x.index[window]],columns=net.columns),
                            (1+net).cumprod()])
        chart(px.line(100*wealth,color_discrete_sequence=colors,labels={"value":"Wealth","index":"","variable":""}))
        st.dataframe(results.style.format({k:("{:.3f}" if k in ["Sharpe","Sortino","Beta","Traded"]
                                             else "{:.2%}") for k in results}))
        st.caption("Traded is cumulative absolute purchases plus sales per unit of capital, including entry. Benchmark is frictionless.")
        with st.expander("Drawdowns & trade audit"):
            chart(px.line(wealth/wealth.cummax()-1,color_discrete_sequence=colors).update_yaxes(tickformat=".0%"))
            st.dataframe(trades)
        c,d,e = st.columns(3)
        c.download_button("Daily returns ↓",net.to_csv(),"returns.csv")
        d.download_button("Trade ledger ↓",trades.to_csv(index=False),"trades.csv")
        if e.button("Save study to SQLite"):
            st.success(f"Saved study #{archive(x,b,p,window,step,fee,results)}")
    with allocation:
        st.caption(f"Latest {window} sessions · Fresh allocation and frontier exclude initial turnover limits.")
        mu,s = moments(current,p.shrink)
        c,d = st.columns(2)
        with c:
            st.subheader("Target weights")
            chart(px.bar(x=w,y=assets,orientation="h",color_discrete_sequence=colors,
                         labels={"x":"","y":""}).update_xaxes(tickformat=".0%"))
        with d:
            st.subheader("Efficient frontier")
            fig = px.line(curve,x="Volatility",y="Mean",color_discrete_sequence=colors)
            fig.add_scatter(x=[np.sqrt(w@s@w)],y=[mu@w],mode="markers",name="Target",
                            marker=dict(size=12,color=colors[1]))
            chart(fig.update_xaxes(tickformat=".1%").update_yaxes(tickformat=".1%"))
        st.dataframe(pd.DataFrame({"Weight":w,"Annual mean":mu,"Volatility contribution":contributions(s,w)},
                                  index=assets).style.format("{:.2%}"))
        for label,k in [("Sample",0),("Selected shrinkage",p.shrink)]:
            matrix = moments(current,k)[1]
            st.write(f"{label} · target volatility {np.sqrt(w@matrix@w):.2%} · condition number {np.linalg.cond(matrix):.2f}")
            with st.expander(label+" annual covariance"):
                st.dataframe(pd.DataFrame(matrix,index=assets,columns=assets))
    with loss:
        st.subheader("One-session loss estimates")
        a,h = st.columns(2)
        alpha = a.select_slider("Confidence", [90,95,97.5,99],95)
        horizon = h.slider("Projection sessions",5,252,63)
        table,ci,fan = risk(current,w,alpha/100,horizon=horizon,shrink=p.shrink)
        st.dataframe(table.style.format("{:.3%}"))
        st.caption(f"95% simulation interval for Monte Carlo VaR  /  {ci[0]:.3%} to {ci[1]:.3%} · Fixed parameters")
        st.subheader("Simulated wealth")
        fig = go.Figure()
        for name,color,fill in [("P05",colors[4],None),("P95",colors[4],"tonexty"),("Median",colors[0],None)]:
            fig.add_scatter(y=100*fan[name],name=name,line_color=color,fill=fill,fillcolor="rgba(0,120,107,.12)")
        chart(fig)
        st.caption("10,000 Gaussian paths · start 100 · pointwise 5th to 95th percentiles · constant weights")
        st.subheader("Instantaneous shocks")
        edits = st.data_editor(pd.DataFrame({"Asset":assets,"Shock (%)":-5.}),disabled=["Asset"],
                               column_config={"Shock (%)":st.column_config.NumberColumn(min_value=-100.,max_value=500.,required=True)})
        for col,(name,value) in zip(st.columns(3),stress(current,w,edits["Shock (%)"]/100).items()):
            col.metric(name,f"{value:.2%}")
    with data:
        st.subheader("Return correlations")
        chart(px.imshow(current.corr(),zmin=-1,zmax=1,color_continuous_scale=["#BC5854","#F5F7FA","#00786B"]),430)
        st.caption("Supplied sessions only · 252 sessions/year · inspect extreme moves for unadjusted events.")
        st.dataframe(pd.DataFrame({"Min return":r.min(),"Max return":r.max(),"Zero sessions":(r==0).sum()}))
        st.dataframe(prices)
        st.download_button("Input levels ↓",prices.to_csv(),"levels.csv")


try:
    main()
except (ValueError, UnicodeError) as error:
    st.error(str(error))
