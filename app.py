import streamlit as st
import pandas as pd
import json
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="RTI Study Dashboard", layout="wide")

# Load results
try:
    with open('dashboard_results.json', 'r') as f:
        results = json.load(f)
    amb_data = results['ambulance_study']
    ems_data = results['ems_night_study']
except:
    st.error("Run extract_results.py first to generate results")
    st.stop()

# Sidebar
with st.sidebar:
    st.title("Navigation")
    page = st.radio("Select Study", [
        "Overview",
        "Study 1: Ambulance Transport",
        "Study 2: Night vs Day EMS"
    ])

# OVERVIEW PAGE
if page == "Overview":
    st.title("Road Traffic Injury Studies Dashboard")
    st.markdown("### Delhi NCR Trauma Center Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("**Study 1: Ambulance Transport Effect**")
        st.markdown("Does ambulance transport improve survival after road traffic injury?")
        st.metric("Total Patients", f"{amb_data['total_population']:,}")
        st.metric("Ambulance Use", f"{amb_data['ambulance_count']/amb_data['total_population']*100:.1f}%")
    
    with col2:
        st.info("**Study 2: Night vs Day EMS**")
        st.markdown("Do trauma victims transported at night have higher mortality?")
        st.metric("Ambulance Arrivals", f"{ems_data['total_ambulance']:,}")
        st.metric("Night Arrivals", f"{ems_data['night_arrivals']/ems_data['total_ambulance']*100:.1f}%")
    
    st.markdown("---")
    st.markdown("### Key Questions")
    
    q1 = st.expander("Question 1: Ambulance vs Other Transport")
    with q1:
        st.markdown("**Research Question:** Do crash victims transported by ambulance have higher survival rates compared to those arriving by private or police vehicles?")
        st.markdown("**Population:** Adults (≥18 years) with road traffic injuries")
        st.markdown("**Design:** Case-control study")
    
    q2 = st.expander("Question 2: Nighttime EMS Impact")
    with q2:
        st.markdown("**Research Question:** Do trauma victims transported at night (8 PM–6 AM) have higher mortality than those transported during day?")
        st.markdown("**Population:** Patients transported by ambulance only")
        st.markdown("**Design:** Case-control study")

# STUDY 1 PAGE
elif page == "Study 1: Ambulance Transport":
    st.title("Study 1: Ambulance Transport Effect on Survival")
    st.markdown("**Question:** Does ambulance transport improve survival after road traffic injury?")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Patients", f"{amb_data['total_population']:,}")
    col2.metric("Cases (Died ≤24h)", amb_data['cases'])
    col3.metric("Controls (Survived)", amb_data['controls'])
    col4.metric("P-value", f"{amb_data['p_value']:.4f}")
    
    st.markdown("---")
    
    # Transport distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Transport Mode Distribution")
        fig = go.Figure(data=[go.Pie(
            labels=['Ambulance', 'Non-Ambulance'],
            values=[amb_data['ambulance_count'], amb_data['non_ambulance_count']],
            hole=0.4,
            marker_colors=['#2ecc71', '#e74c3c']
        )])
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Study Design")
        st.markdown(f"""
        - **Cases:** Patients who died ≤24 hours ({amb_data['cases']})
        - **Controls:** Patients who survived >24 hours ({amb_data['controls']})
        - **Exposure:** Non-ambulance vs Ambulance transport
        - **Confounders:** Age, sex, injury severity (NISS)
        """)
    
    st.markdown("---")
    
    # Results
    st.subheader("Key Results")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        or_val = amb_data['crude_or']
        st.metric(
            "Odds Ratio",
            f"{or_val:.3f}",
            delta=f"CI: [{amb_data['ci_lower']:.3f}, {amb_data['ci_upper']:.3f}]"
        )
        
        if amb_data['significant']:
            st.success("Statistically significant (p < 0.05)")
        else:
            st.warning("Not statistically significant (p >= 0.05)")
    
    with col2:
        # OR visualization
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=[amb_data['ci_lower'], amb_data['crude_or'], amb_data['ci_upper']],
            y=['Crude OR', 'Crude OR', 'Crude OR'],
            mode='markers+lines',
            marker=dict(size=[8, 12, 8], color='#e74c3c'),
            line=dict(color='#e74c3c', width=3),
            name='OR & 95% CI'
        ))
        fig.add_vline(x=1, line_dash="dash", line_color="gray", annotation_text="OR = 1 (no effect)")
        fig.update_xaxes(title="Odds Ratio", range=[0, max(2, amb_data['ci_upper'] + 0.5)])
        fig.update_yaxes(showticklabels=False)
        fig.update_layout(height=250, showlegend=False, title="Odds Ratio with 95% Confidence Interval")
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Interpretation
    st.subheader("Interpretation")
    
    if or_val > 1:
        interp = f"Non-ambulance transport is associated with **{or_val:.2f}x** higher odds of death within 24 hours compared to ambulance transport."
    else:
        interp = f"Ambulance transport is associated with **{1/or_val:.2f}x** higher odds of death within 24 hours compared to non-ambulance transport."
    
    st.markdown(interp)
    
    if not amb_data['significant']:
        st.info("The result is **not statistically significant** (p = {:.4f}). The observed difference could be due to chance. More patients may be needed to detect a true effect.".format(amb_data['p_value']))
    
    st.markdown("---")
    
    # Conclusions
    st.subheader("Conclusions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Strengths**")
        st.markdown("""
        - Well-defined case-control design with clear criteria
        - Adjustment for confounders (age, sex, injury severity)
        - Large sample from trauma registry
        """)
        
        st.markdown("**Clinical Implications**")
        st.markdown("""
        - Informs EMS investment decisions
        - Guides ambulance dispatch optimization
        - Supports public awareness campaigns
        - Helps allocate trauma system resources
        """)
    
    with col2:
        st.markdown("**Limitations**")
        st.markdown("""
        - Retrospective design limits causal inference
        - Unmeasured confounders (distance, pre-hospital care quality, crash severity)
        - Selection bias from single trauma center
        - No data on pre-hospital interventions
        """)
        
        st.markdown("**Future Directions**")
        st.markdown("""
        - Prospective studies with pre-hospital data
        - Analysis of specific pre-hospital interventions
        - Geographic analysis of ambulance coverage
        - Cost-effectiveness studies
        """)

# STUDY 2 PAGE
elif page == "Study 2: Night vs Day EMS":
    st.title("Study 2: Night vs Day EMS Mortality")
    st.markdown("**Question:** Do trauma victims transported at night have higher mortality?")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ambulance Arrivals", f"{ems_data['total_ambulance']:,}")
    col2.metric("Cases (Died ≤24h)", ems_data['cases'])
    col3.metric("Controls (Survived >48h)", ems_data['controls'])
    col4.metric("P-value", f"{ems_data['p_value']:.4f}")
    
    st.markdown("---")
    
    # Time distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Arrival Time Distribution")
        fig = go.Figure(data=[go.Bar(
            x=['Night (8PM-6AM)', 'Day (6AM-8PM)'],
            y=[ems_data['night_arrivals'], ems_data['day_arrivals']],
            marker_color=['#34495e', '#f39c12'],
            text=[ems_data['night_arrivals'], ems_data['day_arrivals']],
            textposition='outside'
        )])
        fig.update_layout(height=350, yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Study Design")
        st.markdown(f"""
        - **Cases:** Patients who died ≤24 hours ({ems_data['cases']})
        - **Controls:** Patients who survived >48 hours ({ems_data['controls']})
        - **Exposure:** Night arrival (20:00-06:00) vs Day arrival (06:00-20:00)
        - **Confounder:** Injury severity (NISS)
        """)
    
    st.markdown("---")
    
    # Results
    st.subheader("Key Results")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        or_val = ems_data['odds_ratio']
        st.metric(
            "Odds Ratio",
            f"{or_val:.3f}",
            delta=f"CI: [{ems_data['ci_lower']:.3f}, {ems_data['ci_upper']:.3f}]"
        )
        
        if ems_data['significant']:
            st.success("Statistically significant (p < 0.05)")
        else:
            st.warning("Not statistically significant (p >= 0.05)")
    
    with col2:
        # OR visualization
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=[ems_data['ci_lower'], ems_data['odds_ratio'], ems_data['ci_upper']],
            y=['Crude OR', 'Crude OR', 'Crude OR'],
            mode='markers+lines',
            marker=dict(size=[8, 12, 8], color='#3498db'),
            line=dict(color='#3498db', width=3),
            name='OR & 95% CI'
        ))
        fig.add_vline(x=1, line_dash="dash", line_color="gray", annotation_text="OR = 1 (no effect)")
        fig.update_xaxes(title="Odds Ratio", range=[0, max(2, ems_data['ci_upper'] + 0.5)])
        fig.update_yaxes(showticklabels=False)
        fig.update_layout(height=250, showlegend=False, title="Odds Ratio with 95% Confidence Interval")
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Confounding
    st.subheader("Injury Severity (NISS) Comparison")
    
    col1, col2 = st.columns(2)
    
    with col1:
        df_niss = pd.DataFrame({
            'Period': ['Night', 'Day'],
            'Mean NISS': [ems_data['mean_niss_night'], ems_data['mean_niss_day']]
        })
        fig = px.bar(df_niss, x='Period', y='Mean NISS', text='Mean NISS',
                     color='Period', color_discrete_map={'Night': '#34495e', 'Day': '#f39c12'})
        fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown(f"""
        **NISS (New Injury Severity Score)**
        - Night arrivals: {ems_data['mean_niss_night']:.2f}
        - Day arrivals: {ems_data['mean_niss_day']:.2f}
        - Mann-Whitney p-value: {ems_data['p_value_niss']:.4f}
        """)
        if ems_data['p_value_niss'] < 0.05:
            st.warning("NISS differs between groups (potential confounder)")
        else:
            st.success("NISS balanced between groups")
    
    st.markdown("---")
    
    # Interpretation
    st.subheader("Interpretation")
    
    if or_val > 1:
        interp = f"Night arrivals have **{or_val:.2f}x** higher odds of death within 24 hours compared to day arrivals."
    else:
        interp = f"Day arrivals have **{1/or_val:.2f}x** higher odds of death within 24 hours compared to night arrivals."
    
    st.markdown(interp)
    
    if not ems_data['significant']:
        st.info("The result is **not statistically significant** (p = {:.4f}). There is no evidence that arrival time affects mortality.".format(ems_data['p_value']))
    
    st.markdown("---")
    
    # Conclusions
    st.subheader("Conclusions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Main Findings**")
        st.markdown("""
        - No significant difference in mortality between night and day arrivals
        - Injury severity (NISS) differs slightly between groups
        - OR close to 1.0 suggests similar risk
        """)
        
        st.markdown("**Clinical Implications**")
        st.markdown("""
        - Results inform EMS resource allocation
        - May guide quality improvement initiatives
        - Suggest areas for further investigation
        """)
    
    with col2:
        st.markdown("**Limitations**")
        st.markdown("""
        - Case-control design cannot establish causation
        - Unmeasured confounders (staffing levels, patient acuity)
        - Selection bias if missing data differs between groups
        - No data on pre-hospital response times
        """)
        
        st.markdown("**Study Design**")
        st.markdown("""
        - Ambulance arrivals only
        - Night: 20:00-06:00 vs Day: 06:00-20:00
        - Cases: died ≤24h, Controls: survived >48h
        """)
