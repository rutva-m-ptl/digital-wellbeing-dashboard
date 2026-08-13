import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# Configuration & Page Setup
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Digital Wellbeing & Mental Health Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styling for metric cards, typography, and visual containers
st.markdown("""
    <style>
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 8px;
        padding: 15px;
        border-left: 5px solid #4e73df;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .metric-title {
        font-size: 0.85rem;
        color: #6c757d;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #2e384d;
    }
    .section-box {
        background-color: #ffffff;
        border: 1px solid #e9ecef;
        border-radius: 6px;
        padding: 20px;
        margin-bottom: 15px;
    }
    .sidebar-header {
        font-size: 1.1rem;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        color: #333333;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Data Loading & Caching
# -----------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("social_media_screentime_mental_health_2026.csv")
    df['gender'] = df['gender'].fillna('Not Specified')
    return df

try:
    df_raw = load_data()
except Exception as e:
    st.error("Error loading data file. Please ensure 'social_media_screentime_mental_health_2026.csv' is in the project root directory.")
    st.stop()

# -----------------------------------------------------------------------------
# Sidebar Navigation & Global Filters
# -----------------------------------------------------------------------------
st.sidebar.markdown("<div class='sidebar-header'>NAVIGATION</div>", unsafe_allow_html=True)
page = st.sidebar.radio(
    "Select View:",
    [
        "Executive Overview",
        "Habits & Screen Time",
        "Mental Health Deep-Dive",
        "Interventions & Insights",
        "Self-Assessment & Recommendations"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("<div class='sidebar-header'>FILTER DATASET</div>", unsafe_allow_html=True)

# Age Filter
min_age = int(df_raw['age'].min())
max_age = int(df_raw['age'].max())
selected_age = st.sidebar.slider("Age Range", min_age, max_age, (min_age, max_age))

# Region Filter
regions = ["All"] + sorted(list(df_raw['region'].dropna().unique()))
selected_region = st.sidebar.selectbox("Region", regions)

# Platform Filter
platforms = ["All"] + sorted(list(df_raw['most_used_platform'].dropna().unique()))
selected_platform = st.sidebar.selectbox("Primary Platform", platforms)

# Gender Filter
genders = ["All"] + sorted(list(df_raw['gender'].unique()))
selected_gender = st.sidebar.selectbox("Gender", genders)

# Wellbeing Band Filter
bands = ["All"] + sorted(list(df_raw['wellbeing_band'].dropna().unique()))
selected_band = st.sidebar.selectbox("Wellbeing Status", bands)

# Apply Filters
filtered_df = df_raw[
    (df_raw['age'] >= selected_age[0]) & 
    (df_raw['age'] <= selected_age[1])
]

if selected_region != "All":
    filtered_df = filtered_df[filtered_df['region'] == selected_region]

if selected_platform != "All":
    filtered_df = filtered_df[filtered_df['most_used_platform'] == selected_platform]

if selected_gender != "All":
    filtered_df = filtered_df[filtered_df['gender'] == selected_gender]

if selected_band != "All":
    filtered_df = filtered_df[filtered_df['wellbeing_band'] == selected_band]

# Sidebar Footer Counter
st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(filtered_df):,}** of **{len(df_raw):,}** records")


# -----------------------------------------------------------------------------
# Page 1: Executive Overview
# -----------------------------------------------------------------------------
if page == "Executive Overview":
    st.title("Executive Dashboard & Data Overview")
    st.caption("Comprehensive analysis of social media screen time, daily habits, and mental health metrics.")

    # Top KPI Metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Participants</div>
                <div class="metric-value">{:,}</div>
            </div>
        """.format(len(filtered_df)), unsafe_allow_html=True)

    with col2:
        avg_screen = filtered_df['daily_screen_hours'].mean() if not filtered_df.empty else 0
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Avg Daily Screen Time</div>
                <div class="metric-value">{:.1f} hrs</div>
            </div>
        """.format(avg_screen), unsafe_allow_html=True)

    with col3:
        avg_sleep = filtered_df['avg_sleep_hours'].mean() if not filtered_df.empty else 0
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Avg Sleep Duration</div>
                <div class="metric-value">{:.1f} hrs</div>
            </div>
        """.format(avg_sleep), unsafe_allow_html=True)

    with col4:
        avg_anxiety = filtered_df['anxiety_score_0to27'].mean() if not filtered_df.empty else 0
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Avg Anxiety Score</div>
                <div class="metric-value">{:.1f} / 27</div>
            </div>
        """.format(avg_anxiety), unsafe_allow_html=True)

    with col5:
        support_pct = (filtered_df['seeks_mental_health_support'] == 'Yes').mean() * 100 if not filtered_df.empty else 0
        st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Seeking Therapy/Support</div>
                <div class="metric-value">{:.1f}%</div>
            </div>
        """.format(support_pct), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts Row 1
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.subheader("Distribution of Most Used Platforms")
        if not filtered_df.empty:
            platform_counts = filtered_df['most_used_platform'].value_counts().reset_index()
            platform_counts.columns = ['Platform', 'Count']
            fig = px.bar(
                platform_counts, 
                x='Platform', 
                y='Count', 
                color='Platform',
                text='Count',
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig.update_layout(showlegend=False, height=350, margin=dict(l=20, r=20, t=20, b=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No data available for the selected filters.")

    with row1_col2:
        st.subheader("Wellbeing Band Distribution")
        if not filtered_df.empty:
            band_counts = filtered_df['wellbeing_band'].value_counts().reset_index()
            band_counts.columns = ['Wellbeing Band', 'Count']
            fig = px.pie(
                band_counts, 
                names='Wellbeing Band', 
                values='Count',
                hole=0.4,
                color='Wellbeing Band',
                color_discrete_map={'Good': '#2ecc71', 'Moderate': '#f1c40f', 'At-risk': '#e74c3c'}
            )
            fig.update_layout(height=350, margin=dict(l=20, r=20, t=20, b=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No data available for the selected filters.")

    # Data Preview & Summary Section
    st.subheader("Dataset Summary & Raw Explorer")
    tab1, tab2 = st.tabs(["Sample Data Table", "Column Summary Metrics"])

    with tab1:
        st.dataframe(filtered_df.head(100), use_container_width=True)

    with tab2:
        st.dataframe(filtered_df.describe().T, use_container_width=True)


# -----------------------------------------------------------------------------
# Page 2: Habits & Screen Time Analysis
# -----------------------------------------------------------------------------
elif page == "Habits & Screen Time":
    st.title("Screen Time & Usage Habits")
    st.caption("Analyze how device usage, notifications, and morning/night habits correlate.")

    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.subheader("Daily Screen Time vs. Sleep Hours")
        if not filtered_df.empty:
            try:
                fig = px.scatter(
                    filtered_df,
                    x='daily_screen_hours',
                    y='avg_sleep_hours',
                    color='night_time_use',
                    trendline='ols',
                    opacity=0.6,
                    labels={'daily_screen_hours': 'Daily Screen Hours', 'avg_sleep_hours': 'Avg Sleep Hours', 'night_time_use': 'Night Use'},
                    color_discrete_sequence=px.colors.qualitative.Bold
                )
            except Exception:
                fig = px.scatter(
                    filtered_df,
                    x='daily_screen_hours',
                    y='avg_sleep_hours',
                    color='night_time_use',
                    opacity=0.6,
                    labels={'daily_screen_hours': 'Daily Screen Hours', 'avg_sleep_hours': 'Avg Sleep Hours', 'night_time_use': 'Night Use'},
                    color_discrete_sequence=px.colors.qualitative.Bold
                )
            fig.update_layout(height=380)
            st.plotly_chart(fig, use_container_width=True)

    with row1_col2:
        st.subheader("Notifications vs. Screen Time by Purpose")
        if not filtered_df.empty:
            fig = px.box(
                filtered_df,
                x='primary_purpose',
                y='daily_notifications',
                color='primary_purpose',
                labels={'primary_purpose': 'Primary Purpose', 'daily_notifications': 'Daily Notifications'},
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig.update_layout(showlegend=False, height=380)
            st.plotly_chart(fig, use_container_width=True)

    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        st.subheader("Night-Time Screen Usage Breakdown")
        if not filtered_df.empty:
            night_df = filtered_df.groupby(['night_time_use', 'uses_screen_time_limits']).size().reset_index(name='Count')
            fig = px.bar(
                night_df,
                x='night_time_use',
                y='Count',
                color='uses_screen_time_limits',
                barmode='group',
                labels={'night_time_use': 'Night Time Usage Frequency', 'uses_screen_time_limits': 'Uses Screen Time Limits'}
            )
            fig.update_layout(height=380)
            st.plotly_chart(fig, use_container_width=True)

    with row2_col2:
        st.subheader("Minutes to First Check After Waking")
        if not filtered_df.empty:
            fig = px.histogram(
                filtered_df,
                x='minutes_to_first_check_after_waking',
                nbins=25,
                color='wellbeing_band',
                marginal='box',
                color_discrete_map={'Good': '#2ecc71', 'Moderate': '#f1c40f', 'At-risk': '#e74c3c'},
                labels={'minutes_to_first_check_after_waking': 'Minutes After Waking'}
            )
            fig.update_layout(height=380)
            st.plotly_chart(fig, use_container_width=True)


# -----------------------------------------------------------------------------
# Page 3: Mental Health Deep-Dive
# -----------------------------------------------------------------------------
elif page == "Mental Health Deep-Dive":
    st.title("Mental Health & Psychological Indicators")
    st.caption("Exploring anxiety scores, low mood, loneliness, FOMO, and social comparison.")

    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.subheader("Anxiety vs. Low Mood Score by Platform")
        if not filtered_df.empty:
            fig = px.scatter(
                filtered_df,
                x='anxiety_score_0to27',
                y='low_mood_score_0to27',
                color='most_used_platform',
                size='social_comparison_1to10',
                hover_data=['age', 'wellbeing_band'],
                labels={'anxiety_score_0to27': 'Anxiety (0-27)', 'low_mood_score_0to27': 'Low Mood (0-27)'}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

    with row1_col2:
        st.subheader("Psychological Metrics Correlation Matrix")
        if not filtered_df.empty:
            num_cols = [
                'daily_screen_hours', 'avg_sleep_hours', 'anxiety_score_0to27', 
                'low_mood_score_0to27', 'life_satisfaction_1to10', 'loneliness_1to10', 
                'self_esteem_1to10', 'fomo_1to10', 'social_comparison_1to10'
            ]
            corr_matrix = filtered_df[num_cols].corr().round(2)
            fig = px.imshow(
                corr_matrix,
                text_auto=True,
                color_continuous_scale='RdBu_r',
                zmin=-1, zmax=1
            )
            fig.update_layout(height=400, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Psychological Profiles Across Wellbeing Bands")
    if not filtered_df.empty:
        psych_cols = ['life_satisfaction_1to10', 'loneliness_1to10', 'self_esteem_1to10', 'fomo_1to10', 'social_comparison_1to10']
        radar_df = filtered_df.groupby('wellbeing_band')[psych_cols].mean().reset_index()
        
        fig = go.Figure()
        colors = {'Good': '#2ecc71', 'Moderate': '#f1c40f', 'At-risk': '#e74c3c'}
        
        for idx, row in radar_df.iterrows():
            band = row['wellbeing_band']
            values = row[psych_cols].tolist()
            values.append(values[0])
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=psych_cols + [psych_cols[0]],
                fill='toself',
                name=band,
                line_color=colors.get(band, '#333333')
            ))
            
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
            showlegend=True,
            height=420
        )
        st.plotly_chart(fig, use_container_width=True)


# -----------------------------------------------------------------------------
# Page 4: Interventions, Detox & Insights
# -----------------------------------------------------------------------------
elif page == "Interventions & Insights":
    st.title("Interventions, Detox & Impact Explorer")
    st.caption("Evaluating digital detox outcomes, screen time limits, physical activity, and seeking support.")

    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.subheader("Digital Detox Outcome vs. Anxiety Levels")
        if not filtered_df.empty:
            fig = px.box(
                filtered_df,
                x='attempted_digital_detox',
                y='anxiety_score_0to27',
                color='attempted_digital_detox',
                points="all",
                labels={'attempted_digital_detox': 'Attempted Digital Detox', 'anxiety_score_0to27': 'Anxiety Score (0-27)'},
                color_discrete_sequence=px.colors.qualitative.Set1
            )
            fig.update_layout(showlegend=False, height=380)
            st.plotly_chart(fig, use_container_width=True)

    with row1_col2:
        st.subheader("Physical Activity Days vs. Life Satisfaction")
        if not filtered_df.empty:
            act_df = filtered_df.groupby('physical_activity_days_per_week')[['life_satisfaction_1to10', 'avg_sleep_hours']].mean().reset_index()
            fig = px.line(
                act_df,
                x='physical_activity_days_per_week',
                y=['life_satisfaction_1to10', 'avg_sleep_hours'],
                markers=True,
                labels={
                    'physical_activity_days_per_week': 'Physical Activity Days / Week',
                    'value': 'Average Metric Score',
                    'variable': 'Metric'
                }
            )
            fig.update_layout(height=380)
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Key Takeaways & Actionable Insights")
    
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        st.markdown("""
        <div class="section-box">
            <h4>Screen Limits Impact</h4>
            <p>Users who utilize screen time limits consistently show lower late-night usage rates and report more consistent sleep schedules compared to non-limit users.</p>
        </div>
        """, unsafe_allow_html=True)

    with col_b:
        st.markdown("""
        <div class="section-box">
            <h4>Physical Activity Role</h4>
            <p>Engaging in physical activity for 4+ days per week shows a direct positive correlation with life satisfaction scores and reduces self-reported FOMO metrics.</p>
        </div>
        """, unsafe_allow_html=True)

    with col_c:
        st.markdown("""
        <div class="section-box">
            <h4>Detox Effectiveness</h4>
            <p>Successful digital detoxes are linked with lower anxiety scores. However, failed detox attempts often correlate with high notification loads and delayed sleep schedules.</p>
        </div>
        """, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Page 5: Self-Assessment & Personal Recommendations
# -----------------------------------------------------------------------------
elif page == "Self-Assessment & Recommendations":
    st.title("Personal Wellbeing Self-Assessment")
    st.caption("Fill out the form below to benchmark your daily digital habits against cohort averages and receive personalized actionable guidance.")

    with st.form("user_wellness_form"):
        st.subheader("1. Your Habits & Profile")
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            user_age = st.number_input("Age", min_value=10, max_value=100, value=25)
            user_screen = st.number_input("Daily Screen Time (Hours)", min_value=0.0, max_value=24.0, value=4.5, step=0.5)
        with col_f2:
            user_gender = st.selectbox("Gender", options=["Male", "Female", "Non-binary", "Prefer not to say"])
            user_sleep = st.number_input("Average Sleep (Hours/Night)", min_value=0.0, max_value=15.0, value=7.0, step=0.5)
        with col_f3:
            user_platform = st.selectbox("Primary Platform Used", options=sorted(list(df_raw['most_used_platform'].dropna().unique())))
            user_activity = st.slider("Physical Activity (Days/Week)", 0, 7, 3)

        st.subheader("2. Psychological Indicators")
        col_f4, col_f5, col_f6 = st.columns(3)
        with col_f4:
            user_anxiety = st.slider("Anxiety Score (GAD-7 Scale: 0-27)", 0, 27, 8)
        with col_f5:
            user_support = st.radio("Currently Seeking Therapy / Mental Support?", ["Yes", "No"])
        with col_f6:
            user_night_use = st.selectbox("Late Night Screen Usage", ["Never", "Rarely", "Often", "Always"])

        submit_btn = st.form_submit_button("Submit & Analyze My Profile", type="primary")

    if submit_btn:
        st.markdown("---")
        st.subheader("Your Benchmark Comparison")

        # Dataset Cohort Benchmarks
        cohort_avg_screen = filtered_df['daily_screen_hours'].mean() if not filtered_df.empty else df_raw['daily_screen_hours'].mean()
        cohort_avg_sleep = filtered_df['avg_sleep_hours'].mean() if not filtered_df.empty else df_raw['avg_sleep_hours'].mean()
        cohort_avg_anxiety = filtered_df['anxiety_score_0to27'].mean() if not filtered_df.empty else df_raw['anxiety_score_0to27'].mean()

        # Display Comparative Metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Your Screen Time", f"{user_screen:.1f} hrs", delta=f"{user_screen - cohort_avg_screen:.1f} hrs vs Avg", delta_color="inverse")
        m2.metric("Your Sleep Time", f"{user_sleep:.1f} hrs", delta=f"{user_sleep - cohort_avg_sleep:.1f} hrs vs Avg")
        m3.metric("Your Anxiety Score", f"{user_anxiety} / 27", delta=f"{user_anxiety - cohort_avg_anxiety:.1f} vs Avg", delta_color="inverse")
        m4.metric("Therapy Support", user_support)

        # Personalized Recommendations
        st.subheader("Actionable Recommendations")

        recs = []

        # Screen Time Guidance
        if user_screen > cohort_avg_screen:
            recs.append("🔴 **High Screen Time:** Your daily usage is higher than average. Consider enabling built-in device screen time limits or setting app usage quotas.")
        else:
            recs.append("🟢 **Healthy Screen Time:** Your screen time is below average. Keep maintaining balanced off-screen habits.")

        # Sleep & Night Usage Guidance
        if user_night_use in ["Often", "Always"] or user_sleep < 6.5:
            recs.append("🔴 **Sleep & Blue Light Impact:** Frequent night-time usage and lower sleep durations increase cognitive fatigue. Enable Bedtime mode 1 hour before sleep.")

        # Physical Activity
        if user_activity < 3:
            recs.append("🟡 **Low Physical Activity:** Increasing physical activity to at least 3-4 days a week shows strong correlations with improved mood scores.")

        # Anxiety & Support Guidance
        if user_anxiety >= 10:
            recs.append("⚠️ **Elevated Anxiety Score:** Your anxiety score indicates moderate to high levels. Consider speaking with a medical professional or counselor.")
            if user_support == "No":
                recs.append("💡 **Support Suggestion:** You indicated you are not currently seeking support. Professional counseling or mindfulness tools (e.g., CBT, meditation apps) can help manage symptoms effectively.")

        for rec in recs:
            st.info(rec)