"""
DRAFT Platform Dashboard
Streamlit frontend for the DRAFT platform
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

# Page configuration
st.set_page_config(
    page_title="DRAFT Platform",
    page_icon="🍺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API base URL
API_BASE_URL = "http://localhost:8000"

def main():
    """Main dashboard function"""
    
    # Sidebar
    st.sidebar.title("🍺 DRAFT Platform")
    st.sidebar.markdown("**Data-driven Regional Analytics & Field Trade Intelligence**")
    
    # Navigation
    page = st.sidebar.selectbox(
        "Navigation",
        ["Dashboard", "Outlets", "Pricing", "Events", "AI Queries", "Analytics"]
    )
    
    if page == "Dashboard":
        show_dashboard()
    elif page == "Outlets":
        show_outlets()
    elif page == "Pricing":
        show_pricing()
    elif page == "Events":
        show_events()
    elif page == "AI Queries":
        show_ai_queries()
    elif page == "Analytics":
        show_analytics()

def show_dashboard():
    """Show main dashboard"""
    st.title("🎯 DRAFT Platform Dashboard")
    st.markdown("**AB InBev Northeast India Operations**")
    
    try:
        # Get dashboard data
        response = requests.get(f"{API_BASE_URL}/api/v1/dashboard")
        if response.status_code == 200:
            data = response.json()
            
            # Summary metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Total Outlets",
                    data["summary"]["total_outlets"],
                    delta="+12 this week"
                )
            
            with col2:
                st.metric(
                    "Cities Covered",
                    data["summary"]["cities_covered"],
                    delta="7 cities"
                )
            
            with col3:
                st.metric(
                    "Data Freshness",
                    data["summary"]["data_freshness"],
                    delta="2 hours ago"
                )
            
            with col4:
                st.metric(
                    "Anomalies Detected",
                    data["summary"]["anomalies_detected"],
                    delta="+3 today"
                )
            
            # Pricing insights
            st.subheader("💰 Pricing Insights")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric(
                    "Corona Avg Price",
                    f"₹{data['pricing_insights']['corona_avg_price']}",
                    delta="₹5 vs last week"
                )
            
            with col2:
                st.metric(
                    "Hoegaarden Avg Price",
                    f"₹{data['pricing_insights']['hoegaarden_avg_price']}",
                    delta="₹8 vs last week"
                )
            
            # Price anomalies
            if data["pricing_insights"]["price_anomalies"]:
                st.subheader("⚠️ Recent Price Anomalies")
                anomalies_df = pd.DataFrame(data["pricing_insights"]["price_anomalies"])
                st.dataframe(anomalies_df)
            
            # Opportunities
            if data["opportunities"]:
                st.subheader("🎯 Top Opportunities")
                for opp in data["opportunities"]:
                    with st.expander(f"{opp['type'].title()}: {opp['venue']}"):
                        st.write(f"**City:** {opp['city']}")
                        st.write(f"**Potential:** {opp['potential']}")
                        st.write(f"**Reason:** {opp['reason']}")
            
            # Recent activity
            st.subheader("📊 Recent Activity")
            if data["recent_activity"]:
                activity_df = pd.DataFrame(data["recent_activity"])
                st.dataframe(activity_df)
                
        else:
            st.error("Failed to load dashboard data")
            
    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")
        st.info("Make sure the API server is running on http://localhost:8000")

def show_outlets():
    """Show outlets page"""
    st.title("🏪 Outlets Management")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        city_filter = st.selectbox(
            "Filter by City",
            ["All", "guwahati", "shillong", "imphal", "aizawl", "itanagar", "kohima", "agartala"]
        )
    
    with col2:
        brand_filter = st.selectbox(
            "Filter by Brand",
            ["All", "corona", "hoegaarden"]
        )
    
    with col3:
        limit = st.number_input("Limit Results", min_value=10, max_value=1000, value=100)
    
    try:
        # Build query parameters
        params = {"limit": limit}
        if city_filter != "All":
            params["city"] = city_filter
        if brand_filter != "All":
            params["brand"] = brand_filter
        
        # Get outlets data
        response = requests.get(f"{API_BASE_URL}/api/v1/outlets", params=params)
        if response.status_code == 200:
            data = response.json()
            
            st.metric("Total Outlets", data["total_count"])
            
            # Display outlets
            if data["outlets"]:
                outlets_df = pd.DataFrame(data["outlets"])
                st.dataframe(outlets_df)
            else:
                st.info("No outlets found with the current filters")
                
        else:
            st.error("Failed to load outlets data")
            
    except Exception as e:
        st.error(f"Error loading outlets: {str(e)}")

def show_pricing():
    """Show pricing page"""
    st.title("💰 Pricing Intelligence")
    
    # Tabs for different pricing views
    tab1, tab2, tab3, tab4 = st.tabs(["Anomalies", "Trends", "Competitive Analysis", "Recommendations"])
    
    with tab1:
        st.subheader("⚠️ Pricing Anomalies")
        
        col1, col2 = st.columns(2)
        with col1:
            anomaly_city = st.selectbox(
                "Filter by City",
                ["All", "guwahati", "shillong", "imphal", "aizawl", "itanagar", "kohima", "agartala"]
            )
        
        with col2:
            anomaly_brand = st.selectbox(
                "Filter by Brand",
                ["All", "corona", "hoegaarden"]
            )
        
        try:
            params = {}
            if anomaly_city != "All":
                params["city"] = anomaly_city
            if anomaly_brand != "All":
                params["brand"] = anomaly_brand
            
            response = requests.get(f"{API_BASE_URL}/api/v1/pricing/anomalies", params=params)
            if response.status_code == 200:
                data = response.json()
                
                if data["anomalies"]:
                    anomalies_df = pd.DataFrame(data["anomalies"])
                    st.dataframe(anomalies_df)
                else:
                    st.info("No pricing anomalies found")
            else:
                st.error("Failed to load anomalies data")
                
        except Exception as e:
            st.error(f"Error loading anomalies: {str(e)}")
    
    with tab2:
        st.subheader("📈 Pricing Trends")
        
        col1, col2 = st.columns(2)
        with col1:
            trend_city = st.selectbox(
                "City for Trends",
                ["All", "guwahati", "shillong", "imphal", "aizawl", "itanagar", "kohima", "agartala"]
            )
        
        with col2:
            trend_days = st.number_input("Analysis Period (days)", min_value=7, max_value=365, value=30)
        
        try:
            params = {"days": trend_days}
            if trend_city != "All":
                params["city"] = trend_city
            
            response = requests.get(f"{API_BASE_URL}/api/v1/pricing/trends", params=params)
            if response.status_code == 200:
                data = response.json()
                
                if data["trends"]:
                    # Create trend visualization
                    for brand, trend_data in data["trends"].items():
                        st.write(f"**{brand.title()} Trends**")
                        if "daily_averages" in trend_data:
                            df = pd.DataFrame(trend_data["daily_averages"])
                            fig = px.line(df, x="date", y="price", title=f"{brand.title()} Price Trends")
                            st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No trend data available")
            else:
                st.error("Failed to load trends data")
                
        except Exception as e:
            st.error(f"Error loading trends: {str(e)}")

def show_events():
    """Show events page"""
    st.title("🎉 Event Intelligence")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        event_city = st.selectbox(
            "Filter by City",
            ["All", "guwahati", "shillong", "imphal", "aizawl", "itanagar", "kohima", "agartala"]
        )
    
    with col2:
        event_category = st.selectbox(
            "Filter by Category",
            ["All", "Music", "Food", "Sports", "Cultural", "Business"]
        )
    
    with col3:
        event_days = st.number_input("Look Ahead (days)", min_value=7, max_value=365, value=30)
    
    try:
        # Get upcoming events
        params = {"days": event_days}
        if event_city != "All":
            params["city"] = event_city
        if event_category != "All":
            params["category"] = event_category
        
        response = requests.get(f"{API_BASE_URL}/api/v1/events/upcoming", params=params)
        if response.status_code == 200:
            data = response.json()
            
            st.metric("Upcoming Events", data["total_count"])
            
            if data["events"]:
                events_df = pd.DataFrame(data["events"])
                st.dataframe(events_df)
            else:
                st.info("No upcoming events found")
                
        else:
            st.error("Failed to load events data")
            
    except Exception as e:
        st.error(f"Error loading events: {str(e)}")

def show_ai_queries():
    """Show AI queries page"""
    st.title("🤖 AI Query Interface")
    
    st.markdown("Ask questions in natural language to get intelligent insights about your data.")
    
    # Query input
    query = st.text_area(
        "Enter your query:",
        placeholder="e.g., Show me Corona pricing anomalies in Guwahati"
    )
    
    if st.button("Submit Query"):
        if query:
            try:
                # Submit query to AI service
                response = requests.post(
                    f"{API_BASE_URL}/api/v1/query",
                    json={"query": query}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    st.success("Query processed successfully!")
                    
                    # Display response
                    st.subheader("🤖 AI Response")
                    st.write(f"**Confidence:** {result['confidence']:.2%}")
                    st.write(f"**Processing Time:** {result['processing_time']}s")
                    
                    if "response" in result and "insights" in result["response"]:
                        for insight in result["response"]["insights"]:
                            with st.expander(f"💡 {insight.get('title', 'Insight')}"):
                                st.write(f"**Description:** {insight.get('description', 'N/A')}")
                                st.write(f"**Recommendation:** {insight.get('recommendation', 'N/A')}")
                                st.write(f"**Impact:** {insight.get('impact', 'N/A')}")
                                st.write(f"**Confidence:** {insight.get('confidence', 0):.2%}")
                    
                    if "summary" in result["response"]:
                        st.write(f"**Summary:** {result['response']['summary']}")
                        
                else:
                    st.error("Failed to process query")
                    
            except Exception as e:
                st.error(f"Error processing query: {str(e)}")
        else:
            st.warning("Please enter a query")
    
    # Example queries
    st.subheader("💡 Example Queries")
    
    examples = [
        "Show me Corona pricing anomalies in Guwahati",
        "Find new partnership opportunities in Shillong",
        "What are the pricing trends for Hoegaarden?",
        "Show me upcoming events in Northeast India",
        "Find venues with high footfall but no premium beer"
    ]
    
    for example in examples:
        if st.button(example, key=example):
            st.text_area("Query:", value=example, key=f"example_{example}")

def show_analytics():
    """Show analytics page"""
    st.title("📊 Analytics & Insights")
    
    # Tabs for different analytics
    tab1, tab2, tab3 = st.tabs(["Market Coverage", "Performance KPIs", "Strategic Insights"])
    
    with tab1:
        st.subheader("🗺️ Market Coverage Analytics")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/insights/analytics/market-coverage")
            if response.status_code == 200:
                data = response.json()
                
                if "coverage_by_city" in data:
                    coverage_data = []
                    for city, stats in data["coverage_by_city"].items():
                        coverage_data.append({
                            "City": city.title(),
                            "Total Outlets": stats["total_outlets"],
                            "Pricing Outlets": stats["pricing_outlets"],
                            "Coverage %": stats["coverage_percentage"]
                        })
                    
                    coverage_df = pd.DataFrame(coverage_data)
                    
                    # Create visualization
                    fig = px.bar(
                        coverage_df,
                        x="City",
                        y="Coverage %",
                        title="Market Coverage by City",
                        color="Coverage %"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.dataframe(coverage_df)
                else:
                    st.info("No coverage data available")
            else:
                st.error("Failed to load coverage data")
                
        except Exception as e:
            st.error(f"Error loading coverage data: {str(e)}")
    
    with tab2:
        st.subheader("📈 Performance KPIs")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/insights/kpis")
            if response.status_code == 200:
                data = response.json()
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        "Data Coverage",
                        f"{data['data_coverage_percentage']}%"
                    )
                
                with col2:
                    st.metric(
                        "Pricing Accuracy",
                        f"{data['pricing_accuracy_percentage']}%"
                    )
                
                with col3:
                    st.metric(
                        "Anomalies Detected",
                        data["anomalies_detected"]
                    )
                
                with col4:
                    st.metric(
                        "User Engagement",
                        f"{data['user_engagement_score']}/10"
                    )
            else:
                st.error("Failed to load KPI data")
                
        except Exception as e:
            st.error(f"Error loading KPI data: {str(e)}")

if __name__ == "__main__":
    main()
