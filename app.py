import streamlit as st
import pandas as pd

# ======================
# Load CSV files
# ======================
@st.cache_data
def load_data():
    providers = pd.read_csv("providers_data.csv")
    receivers = pd.read_csv("receivers_data.csv")
    food_listings = pd.read_csv("food_listings_data.csv")
    claims = pd.read_csv("claims_data.csv")
    return providers, receivers, food_listings, claims

providers, receivers, food_listings, claims = load_data()

st.set_page_config(page_title="🍽️ Food Waste Management", layout="wide")
st.title("🍽️ Local Food Wastage Management System (CSV Version)")


# ======================
# Define analysis functions
# ======================
def providers_receivers_by_city():
    merged = pd.merge(providers, receivers, on="City", how="outer", suffixes=("_p", "_r"))
    result = merged.groupby("City").agg(
        providers_count=("Provider_ID", "nunique"),
        receivers_count=("Receiver_ID", "nunique")
    ).reset_index()
    return result

def provider_type_contributions():
    result = food_listings.groupby("Provider_Type").size().reset_index(name="total_contributions")
    return result.sort_values("total_contributions", ascending=False)

def contact_info_providers():
    return providers[["Name", "City", "Contact"]].sort_values("City")

def top_receivers_by_claims():
    result = claims.groupby("Receiver_ID").size().reset_index(name="total_claims")
    merged = pd.merge(result, receivers, on="Receiver_ID")
    return merged.sort_values("total_claims", ascending=False).head(10)

def total_food_quantity():
    return pd.DataFrame({"Total Food Available": [food_listings["Quantity"].sum()]})

def city_with_highest_listings():
    result = food_listings.groupby("Location").size().reset_index(name="listings")
    return result.sort_values("listings", ascending=False).head(1)

def most_common_food_types():
    result = food_listings.groupby("Food_Type").size().reset_index(name="frequency")
    return result.sort_values("frequency", ascending=False)

def claims_per_food_item():
    result = claims.groupby("Food_ID").size().reset_index(name="total_claims")
    merged = pd.merge(result, food_listings[["Food_ID", "Food_Name"]], on="Food_ID")
    return merged.sort_values("total_claims", ascending=False)

def provider_highest_successful_claims():
    successful = claims[claims["Status"] == "Completed"]
    merged = pd.merge(successful, food_listings, on="Food_ID")
    merged = pd.merge(merged, providers, on="Provider_ID")
    result = merged.groupby("Name").size().reset_index(name="successful_claims")
    return result.sort_values("successful_claims", ascending=False).head(1)

def claims_status_distribution():
    return claims["Status"].value_counts().reset_index().rename(columns={"index": "Status", "Status": "Total"})

def avg_quantity_claimed_per_receiver():
    merged = pd.merge(claims, food_listings, on="Food_ID")
    merged = pd.merge(merged, receivers, on="Receiver_ID")
    result = merged.groupby("Name")["Quantity"].mean().reset_index(name="avg_claim_quantity")
    return result.sort_values("avg_claim_quantity", ascending=False)

def most_claimed_meal_type():
    merged = pd.merge(claims, food_listings, on="Food_ID")
    result = merged.groupby("Meal_Type").size().reset_index(name="total_claims")
    return result.sort_values("total_claims", ascending=False)

def total_donated_per_provider():
    result = food_listings.groupby("Provider_ID")["Quantity"].sum().reset_index(name="total_donated")
    merged = pd.merge(result, providers, on="Provider_ID")
    return merged[["Name", "total_donated"]].sort_values("total_donated", ascending=False)

def expiring_soon():
    food_listings["Expiry_Date"] = pd.to_datetime(food_listings["Expiry_Date"])
    result = food_listings[food_listings["Expiry_Date"] < pd.Timestamp.now() + pd.Timedelta(days=3)]
    return result[["Food_Name", "Expiry_Date", "Location"]].sort_values("Expiry_Date")

def high_demand_locations():
    merged = pd.merge(claims, food_listings, on="Food_ID")
    result = merged.groupby("Location").size().reset_index(name="total_claims")
    return result.sort_values("total_claims", ascending=False)


# ======================
# Query Mapping
# ======================
analysis_functions = {
    "1. Providers & Receivers by City": providers_receivers_by_city,
    "2. Provider Type Contributing Most Food": provider_type_contributions,
    "3. Contact Info of Providers": contact_info_providers,
    "4. Top Receivers by Claims": top_receivers_by_claims,
    "5. Total Food Quantity Available": total_food_quantity,
    "6. City with Highest Food Listings": city_with_highest_listings,
    "7. Most Common Food Types": most_common_food_types,
    "8. Claims per Food Item": claims_per_food_item,
    "9. Provider with Highest Successful Claims": provider_highest_successful_claims,
    "10. Claims Status Distribution": claims_status_distribution,
    "11. Average Quantity Claimed per Receiver": avg_quantity_claimed_per_receiver,
    "12. Most Claimed Meal Type": most_claimed_meal_type,
    "13. Total Quantity Donated by Each Provider": total_donated_per_provider,
    "14. Food Listings Expiring Soon": expiring_soon,
    "15. High Demand Locations (based on claims)": high_demand_locations
}

# ======================
# Sidebar & Display
# ======================
st.sidebar.header("🔍 Explore Data")
query_name = st.sidebar.selectbox("Select analysis", list(analysis_functions.keys()))

# Run selected analysis
df = analysis_functions[query_name]()
st.subheader(query_name)
st.dataframe(df, use_container_width=True)

# Charts for specific queries
if query_name in ["2. Provider Type Contributing Most Food",
                  "7. Most Common Food Types",
                  "10. Claims Status Distribution",
                  "12. Most Claimed Meal Type",
                  "15. High Demand Locations (based on claims)"]:
    st.bar_chart(df.set_index(df.columns[0]))
