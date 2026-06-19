import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

      
# CONFIG
      

st.set_page_config(
    page_title="Local Food Wastage Management System",
    page_icon=" ",
    layout="wide"
)

      
# CUSTOM CSS
      

st.markdown("""
<style>
.main {
    background-color: #f5f7fa;
}
.kpi {
    background: linear-gradient(135deg,#667eea,#764ba2);
    padding:15px;
    border-radius:15px;
    color:white;
    text-align:center;
    box-shadow:0px 4px 10px rgba(0,0,0,0.2);
}
</style>
""", unsafe_allow_html=True)

      
# DATABASE
      

conn = sqlite3.connect("food_wastage.db", check_same_thread=False)

      
# LOAD DATA
      

@st.cache_data
def load_data():
    providers = pd.read_csv("providers_cleaned.csv")
    receivers = pd.read_csv("receivers_cleaned.csv")
    foods = pd.read_csv("food_listings_cleaned.csv")
    claims = pd.read_csv("claims_cleaned.csv")
    return providers, receivers, foods, claims

providers, receivers, foods, claims = load_data()

providers.to_sql("providers", conn, if_exists="replace", index=False)
receivers.to_sql("receivers", conn, if_exists="replace", index=False)
foods.to_sql("food_listings", conn, if_exists="replace", index=False)
claims.to_sql("claims", conn, if_exists="replace", index=False)

      
# SIDEBAR
      

st.sidebar.title("Food Wastage Management")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Food Explorer",
        "Provider Lookup",
        "Receiver Lookup",
        "CRUD Operations",
        "SQL Analysis",
        "EDA Dashboard"
    ]
)

      
# DASHBOARD
      

if page == "Dashboard":

    st.title("  Local Food Wastage Management System")
    st.markdown("### Food Redistribution & Waste Reduction Analytics")

     
    # KPI CALCULATIONS
     

    total_providers = len(providers)
    total_receivers = len(receivers)
    total_food = len(foods)
    total_claims = len(claims)

    total_quantity = foods["Quantity"].sum()

    completed_claims = len(
        claims[claims["Status"]=="Completed"]
    )

    pending_claims = len(
        claims[claims["Status"]=="Pending"]
    )

    cancelled_claims = len(
        claims[claims["Status"]=="Cancelled"]
    )

    cities = foods["Location"].nunique()

    avg_quantity = round(
        foods["Quantity"].mean(),2
    )

    max_quantity = foods["Quantity"].max()

    min_quantity = foods["Quantity"].min()

    completion_rate = round(
        (completed_claims/total_claims)*100,2
    ) if total_claims > 0 else 0

     
    # KPI ROW 1
     

    c1,c2,c3,c4,c5 = st.columns(5)

    c1.metric("Providers", total_providers)
    c2.metric("Receivers", total_receivers)
    c3.metric("Food Listings", total_food)
    c4.metric("Claims", total_claims)
    c5.metric("Food Quantity", total_quantity)

     
    # KPI ROW 2
     

    c1,c2,c3,c4,c5 = st.columns(5)

    c1.metric("Completed", completed_claims)
    c2.metric("Pending", pending_claims)
    c3.metric("Cancelled", cancelled_claims)
    c4.metric("Cities Covered", cities)
    c5.metric("Avg Qty", avg_quantity)

     
    # KPI ROW 3
     

    c1,c2,c3,c4,c5 = st.columns(5)

    c1.metric("Max Qty", max_quantity)
    c2.metric("Min Qty", min_quantity)
    c3.metric("Completion %", f"{completion_rate}%")
    c4.metric("Provider Types", providers["Type"].nunique())
    c5.metric("Receiver Types", receivers["Type"].nunique())

    st.markdown("---")

     
    # FOOD SEARCH
     

    st.subheader(" Quick Food Search")

    search_food = st.text_input(
        "Enter Food Name"
    )

    if search_food:

        search_result = foods[
            foods["Food_Name"]
            .astype(str)
            .str.contains(
                search_food,
                case=False,
                na=False
            )
        ]

        st.dataframe(
            search_result,
            use_container_width=True
        )

    st.markdown("---")

     
    # CHARTS ROW 1
     

    col1,col2 = st.columns(2)

    with col1:

        food_type = foods["Food_Type"].value_counts()

        fig = px.pie(
            values=food_type.values,
            names=food_type.index,
            hole=0.5,
            title="Food Type Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        claim_status = claims["Status"].value_counts()

        fig = px.pie(
            values=claim_status.values,
            names=claim_status.index,
            hole=0.6,
            title="Claim Status Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

     
    # CHARTS ROW 2
     

    col1,col2 = st.columns(2)

    with col1:

        city_food = foods["Location"].value_counts()

        fig = px.bar(
            x=city_food.index,
            y=city_food.values,
            title="Food Listings by City"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        meal_data = foods.groupby(
            "Meal_Type"
        )["Quantity"].sum().reset_index()

        fig = px.bar(
            meal_data,
            x="Meal_Type",
            y="Quantity",
            color="Meal_Type",
            title="Meal Type Quantity"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

     
    # SUPPLY VS DEMAND
     

    st.subheader("📈 Supply vs Demand")

    supply = foods.groupby(
        "Location"
    )["Quantity"].sum()

    demand = pd.merge(
        claims,
        foods,
        on="Food_ID"
    )

    demand = demand.groupby(
        "Location"
    ).size()

    comparison = pd.DataFrame({
        "Supply": supply,
        "Demand": demand
    }).fillna(0)

    comparison.reset_index(inplace=True)

    fig = px.bar(
        comparison,
        x="Location",
        y=["Supply","Demand"],
        barmode="group",
        title="Supply vs Demand by City"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

     
    # TOP PROVIDERS
     

    st.subheader("🏆 Top Providers")

    provider_rank = foods.groupby(
        "Provider_ID"
    )["Quantity"].sum().reset_index()

    provider_rank = provider_rank.sort_values(
        "Quantity",
        ascending=False
    ).head(10)

    st.dataframe(
        provider_rank,
        use_container_width=True
    )

     
    # TOP RECEIVERS
     

    st.subheader("🏆 Top Receivers")

    receiver_rank = claims.groupby(
        "Receiver_ID"
    ).size().reset_index(name="Claims")

    receiver_rank = receiver_rank.sort_values(
        "Claims",
        ascending=False
    ).head(10)

    st.dataframe(
        receiver_rank,
        use_container_width=True
    )

     
    # INSIGHTS BOX
     

    st.success(
        f"""
        📌 Total Food Quantity Available: {total_quantity}

        📌 Claim Completion Rate: {completion_rate}%

        📌 Active Cities: {cities}

        📌 Maximum Quantity in a Listing: {max_quantity}

        📌 Total Providers: {total_providers}

        📌 Total Receivers: {total_receivers}
        """
    )
    
      
# FOOD EXPLORER
      

elif page == "Food Explorer":

    st.title("Food Listings Explorer")

    city = st.selectbox(
        "City",
        ["All"] + list(foods["Location"].unique())
    )

    food_type = st.selectbox(
        "Food Type",
        ["All"] + list(foods["Food_Type"].unique())
    )

    meal_type = st.selectbox(
        "Meal Type",
        ["All"] + list(foods["Meal_Type"].unique())
    )

    df = foods.copy()

    if city != "All":
        df = df[df["Location"] == city]

    if food_type != "All":
        df = df[df["Food_Type"] == food_type]

    if meal_type != "All":
        df = df[df["Meal_Type"] == meal_type]

    st.dataframe(df, use_container_width=True)

      
# PROVIDER LOOKUP
      

elif page == "Provider Lookup":

    st.title("Provider Lookup")

    provider = st.selectbox(
        "Select Provider",
        providers["Name"]
    )

    result = providers[
        providers["Name"] == provider
    ]

    st.dataframe(result)

      
# RECEIVER LOOKUP
      

elif page == "Receiver Lookup":

    st.title("Receiver Lookup")

    receiver = st.selectbox(
        "Select Receiver",
        receivers["Name"]
    )

    result = receivers[
        receivers["Name"] == receiver
    ]

    st.dataframe(result)

      
# CRUD OPERATIONS
      

elif page == "CRUD Operations":

    st.title("Food Listing CRUD")

    tab1,tab2,tab3 = st.tabs(
        ["Add","Update","Delete"]
    )

    with tab1:

        st.subheader("Add Food Listing")

        food_id = st.number_input(
            "Food ID", step=1
        )

        food_name = st.text_input(
            "Food Name"
        )

        quantity = st.number_input(
            "Quantity"
        )

        if st.button("Add Food"):

            new_row = pd.DataFrame({
                "Food_ID":[food_id],
                "Food_Name":[food_name],
                "Quantity":[quantity]
            })

            new_row.to_sql(
                "food_listings",
                conn,
                if_exists="append",
                index=False
            )

            st.success("Food Added")

    with tab2:

        st.subheader("Update Quantity")

        foodid = st.number_input(
            "Food ID to Update",
            step=1
        )

        qty = st.number_input(
            "New Quantity"
        )

        if st.button("Update"):

            conn.execute(
                f"""
                UPDATE food_listings
                SET Quantity={qty}
                WHERE Food_ID={foodid}
                """
            )

            conn.commit()

            st.success("Updated")

    with tab3:

        st.subheader("Delete Food")

        foodid = st.number_input(
            "Food ID",
            step=1,
            key="delete"
        )

        if st.button("Delete"):

            conn.execute(
                f"""
                DELETE FROM food_listings
                WHERE Food_ID={foodid}
                """
            )

            conn.commit()

            st.success("Deleted")

      
# SQL ANALYSIS
      

elif page == "SQL Analysis":

    st.title("15 SQL Queries")

    queries = {

    "Q1 Providers by City":
    """
    SELECT City,
    COUNT(*) Total_Providers
    FROM providers
    GROUP BY City
    """,

    "Q2 Receivers by City":
    """
    SELECT City,
    COUNT(*) Total_Receivers
    FROM receivers
    GROUP BY City
    """,

    "Q3 Provider Type Contribution":
    """
    SELECT Provider_Type,
    SUM(Quantity) Total_Food
    FROM food_listings
    GROUP BY Provider_Type
    """,

    "Q4 Total Food Quantity":
    """
    SELECT SUM(Quantity)
    AS Total_Food
    FROM food_listings
    """,

    "Q5 Food Listings by City":
    """
    SELECT Location,
    COUNT(*) Listings
    FROM food_listings
    GROUP BY Location
    """,

    "Q6 Common Food Types":
    """
    SELECT Food_Type,
    COUNT(*) Count
    FROM food_listings
    GROUP BY Food_Type
    """,

    "Q7 Claims per Food":
    """
    SELECT Food_ID,
    COUNT(*) Claims
    FROM claims
    GROUP BY Food_ID
    """,

    "Q8 Claim Status":
    """
    SELECT Status,
    COUNT(*) Total
    FROM claims
    GROUP BY Status
    """,

    "Q9 Top Receivers":
    """
    SELECT Receiver_ID,
    COUNT(*) Total
    FROM claims
    GROUP BY Receiver_ID
    ORDER BY Total DESC
    """,

    "Q10 Completed Claims":
    """
    SELECT COUNT(*)
    FROM claims
    WHERE Status='Completed'
    """,

    "Q11 Pending Claims":
    """
    SELECT COUNT(*)
    FROM claims
    WHERE Status='Pending'
    """,

    "Q12 Cancelled Claims":
    """
    SELECT COUNT(*)
    FROM claims
    WHERE Status='Cancelled'
    """,

    "Q13 Meal Type Distribution":
    """
    SELECT Meal_Type,
    COUNT(*) Total
    FROM food_listings
    GROUP BY Meal_Type
    """,

    "Q14 Quantity by Provider":
    """
    SELECT Provider_ID,
    SUM(Quantity)
    FROM food_listings
    GROUP BY Provider_ID
    """,

    "Q15 Food Expiry":
    """
    SELECT *
    FROM food_listings
    ORDER BY Expiry_Date
    """
    }

    selected = st.selectbox(
        "Select Query",
        list(queries.keys())
    )

    result = pd.read_sql_query(
        queries[selected],
        conn
    )

    st.dataframe(result)

      
# EDA DASHBOARD
      

elif page == "EDA Dashboard":

    st.title(" Advanced EDA Dashboard")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Provider Analysis",
        "Receiver Analysis",
        "Food Analysis",
        "Claims Analysis"
    ])

 
    # PROVIDER ANALYSIS
 

    with tab1:

        st.subheader("Provider Type Distribution")

        provider_type = providers["Type"].value_counts()

        fig = px.bar(
            x=provider_type.index,
            y=provider_type.values,
            title="Provider Type Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Providers By City")

        city_provider = providers["City"].value_counts()

        fig = px.bar(
            x=city_provider.index,
            y=city_provider.values,
            title="Providers By City"
        )

        st.plotly_chart(fig, use_container_width=True)

 
    # RECEIVER ANALYSIS
 

    with tab2:

        st.subheader("Receiver Type Distribution")

        receiver_type = receivers["Type"].value_counts()

        fig = px.pie(
            values=receiver_type.values,
            names=receiver_type.index,
            hole=.4,
            title="Receiver Type Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Receivers By City")

        receiver_city = receivers["City"].value_counts()

        fig = px.bar(
            x=receiver_city.index,
            y=receiver_city.values,
            title="Receivers By City"
        )

        st.plotly_chart(fig, use_container_width=True)

 
    # FOOD ANALYSIS
 

    with tab3:

        st.subheader("Food Quantity Distribution")

        fig = px.histogram(
            foods,
            x="Quantity",
            nbins=20,
            title="Food Quantity Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Food Type Distribution")

        food_type = foods["Food_Type"].value_counts()

        fig = px.pie(
            values=food_type.values,
            names=food_type.index,
            hole=.4
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Meal Type Distribution")

        meal_type = foods["Meal_Type"].value_counts()

        fig = px.bar(
            x=meal_type.index,
            y=meal_type.values
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Food Listings By City")

        city_food = foods["Location"].value_counts()

        fig = px.bar(
            x=city_food.index,
            y=city_food.values
        )

        st.plotly_chart(fig, use_container_width=True)

        # TREEMAP

        st.subheader("Food Type Treemap")

        treemap = foods.groupby(
            ["Food_Type"]
        )["Quantity"].sum().reset_index()

        fig = px.treemap(
            treemap,
            path=["Food_Type"],
            values="Quantity"
        )

        st.plotly_chart(fig, use_container_width=True)

        # SUNBURST

        st.subheader("Food Type vs Meal Type")

        fig = px.sunburst(
            foods,
            path=["Food_Type", "Meal_Type"],
            values="Quantity"
        )

        st.plotly_chart(fig, use_container_width=True)

 
    # CLAIM ANALYSIS
 

    with tab4:

        st.subheader("Claim Status Distribution")

        claim_status = claims["Status"].value_counts()

        fig = px.pie(
            values=claim_status.values,
            names=claim_status.index,
            hole=.5
        )

        st.plotly_chart(fig, use_container_width=True)

        # Daily Trend

        claims["Timestamp"] = pd.to_datetime(
            claims["Timestamp"]
        )

        claims["Claim_Date"] = (
            claims["Timestamp"].dt.date
        )

        daily_claims = claims.groupby(
            "Claim_Date"
        ).size().reset_index(name="Claims")

        fig = px.line(
            daily_claims,
            x="Claim_Date",
            y="Claims",
            markers=True,
            title="Daily Claim Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Most Claimed Food

        food_claims = claims.groupby(
            "Food_ID"
        ).size().reset_index(name="Claims")

        top_food = food_claims.sort_values(
            "Claims",
            ascending=False
        ).head(10)

        fig = px.bar(
            top_food,
            x="Food_ID",
            y="Claims",
            title="Top 10 Claimed Foods"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Claim Status Bar

        fig = px.bar(
            x=claim_status.index,
            y=claim_status.values,
            title="Claim Status Count"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Supply vs Demand

        supply = foods.groupby(
            "Location"
        )["Quantity"].sum()

        demand = pd.merge(
            claims,
            foods,
            on="Food_ID"
        )

        demand = demand.groupby(
            "Location"
        ).size()

        comparison = pd.DataFrame({
            "Supply": supply,
            "Demand": demand
        }).fillna(0)

        comparison.reset_index(inplace=True)

        fig = px.bar(
            comparison,
            x="Location",
            y=["Supply", "Demand"],
            barmode="group",
            title="Supply Vs Demand"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Scatter

        fig = px.scatter(
            foods,
            x="Provider_ID",
            y="Quantity",
            color="Food_Type",
            size="Quantity",
            title="Provider vs Quantity"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Box Plot

        fig = px.box(
            foods,
            x="Meal_Type",
            y="Quantity",
            color="Meal_Type",
            title="Meal Type vs Quantity"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.title("EDA Dashboard")

    fig1 = px.histogram(
        foods,
        x="Food_Type",
        title="Food Types"
    )
    st.plotly_chart(fig1, use_container_width=True)

    fig2 = px.histogram(
        foods,
        x="Meal_Type",
        title="Meal Types"
    )
    st.plotly_chart(fig2, use_container_width=True)

    fig3 = px.pie(
        claims,
        names="Status",
        title="Claim Status"
    )
    st.plotly_chart(fig3, use_container_width=True)

    city_data = foods.groupby(
        "Location"
    ).size().reset_index(name="Count")

    fig4 = px.bar(
        city_data,
        x="Location",
        y="Count",
        title="Food Listings by City"
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    fig5 = px.scatter(
        foods,
        x="Quantity",
        y="Provider_ID",
        color="Food_Type",
        title="Provider vs Quantity"
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )