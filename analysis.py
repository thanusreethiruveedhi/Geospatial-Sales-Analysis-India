
import pandas as pd

# Load sales dataset
df = pd.read_csv("store_sales_india.csv")

# Display first 5 rows
print(df.head())

# Check dataset information
print("\nDataset Information:")
print(df.info())

# Check number of rows and columns
print("\nDataset Shape:")
print(df.shape)

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# State-wise sales analysis


# State-wise sales analysis

state_analysis = df.groupby("state").agg(
    Total_Sales=("sales_inr", "sum"),
    Total_Profit=("profit_inr", "sum"),
    Total_Orders=("order_id", "nunique"),
    Total_Customers=("customer_id", "nunique")
).reset_index()

# Sort by total sales
state_analysis = state_analysis.sort_values(
    by="Total_Sales",
    ascending=False
)

print("\nSTATE-WISE SALES ANALYSIS")
print(state_analysis.to_string(index=False))

# Save results
state_analysis.to_csv("state_analysis.csv", index=False)

print("\nState analysis saved successfully!")

# Demand and Presence Analysis

state_analysis["Sales_Per_Customer"] = (
    state_analysis["Total_Sales"] /
    state_analysis["Total_Customers"]
)

# Calculate median values
median_customers = state_analysis["Total_Customers"].median()
median_demand = state_analysis["Sales_Per_Customer"].median()

# Classify states
def classify_market(row):
    if (row["Total_Customers"] <= median_customers
            and row["Sales_Per_Customer"] > median_demand):
        return "High Demand - Low Presence"
    elif (row["Total_Customers"] > median_customers
          and row["Sales_Per_Customer"] > median_demand):
        return "High Demand - High Presence"
    elif row["Total_Customers"] <= median_customers:
        return "Low Demand - Low Presence"
    else:
        return "Low Demand - High Presence"

state_analysis["Market_Category"] = state_analysis.apply(
    classify_market, axis=1
)

print("\nDEMAND VS PRESENCE ANALYSIS")

print(state_analysis[
    ["state", "Total_Customers",
     "Total_Sales", "Sales_Per_Customer",
     "Market_Category"]
].to_string(index=False))

state_analysis.to_csv("state_analysis.csv", index=False)

# Convert order_date into datetime
df["order_date"] = pd.to_datetime(df["order_date"])

# Extract year
df["year"] = df["order_date"].dt.year

# Calculate year-wise sales by state
yearly_sales = df.pivot_table(
    index="state",
    columns="year",
    values="sales_inr",
    aggfunc="sum",
    fill_value=0
).reset_index()

# Calculate sales growth percentage
yearly_sales["Sales_Growth_Percentage"] = (
    (yearly_sales[2025] - yearly_sales[2024])
    / yearly_sales[2024]
) * 100

print("\nYEAR-WISE SALES GROWTH")
print(yearly_sales.to_string(index=False))

# Merge growth with state analysis
state_analysis = state_analysis.merge(
    yearly_sales[["state", "Sales_Growth_Percentage"]],
    on="state",
    how="left"
)

# Save final analysis
state_analysis.to_csv("state_analysis.csv", index=False)

print("\nSales growth analysis completed!")

# FINAL EXPANSION RECOMMENDATIONS

expansion_areas = state_analysis[
    (state_analysis["Market_Category"] == "High Demand - Low Presence") &
    (state_analysis["Sales_Growth_Percentage"] > 30) &
    (state_analysis["Total_Profit"] > 0)
].sort_values(
    by="Sales_Growth_Percentage",
    ascending=False
)

print("\nTOP 3 EXPANSION AREAS")

print(expansion_areas[
    ["state", "Total_Customers", "Total_Sales",
     "Sales_Per_Customer", "Sales_Growth_Percentage",
     "Total_Profit"]
].to_string(index=False))


# AREAS TO AVOID

avoid_areas = state_analysis[
    (state_analysis["Total_Profit"] < 0) &
    (state_analysis["Sales_Growth_Percentage"] < 0)
].sort_values(by="Total_Profit")

print("\nAREAS TO AVOID")

print(avoid_areas[
    ["state", "Total_Customers", "Total_Sales",
     "Sales_Per_Customer", "Sales_Growth_Percentage",
     "Total_Profit"]
].to_string(index=False))
# STEP 8: CHECK CITY COORDINATES

coords = pd.read_csv("city_coordinates.csv")

print("\nCITY COORDINATES DATA")
print(coords.head())

print("\nCOORDINATE COLUMN NAMES")
print(coords.columns)
# STEP 9: CITY-WISE SALES ANALYSIS

city_sales = df.groupby(["city", "state"]).agg(
    Total_Sales=("sales_inr", "sum"),
    Total_Profit=("profit_inr", "sum"),
    Total_Orders=("order_id", "nunique")
).reset_index()

print("\nCITY-WISE SALES")
print(city_sales.head())

# Merge sales data with city coordinates
map_data = city_sales.merge(
    coords,
    on=["city", "state"],
    how="left"
)

print("\nMAP DATA")
print(map_data.head())

print("\nMissing Coordinates:")
print(map_data[["latitude", "longitude"]].isnull().sum())
# STEP 10: CREATE INTERACTIVE INDIA SALES MAP

import plotly.express as px

fig = px.scatter_geo(
    map_data,
    lat="latitude",
    lon="longitude",
    size="Total_Sales",
    color="Total_Sales",
    hover_name="city",
    hover_data={
        "state": True,
        "Total_Sales": ":,.2f",
        "Total_Profit": ":,.2f",
        "Total_Orders": True,
        "latitude": False,
        "longitude": False
    },
    title="India - City-wise Sales Distribution",
    color_continuous_scale="YlOrRd",
    size_max=30
)

fig.update_geos(
    scope="asia",
    center={"lat": 22, "lon": 80},
    projection_scale=4.5,
    showland=True,
    landcolor="lightgray",
    showcountries=True
)

fig.update_layout(
    title_x=0.5,
    height=700,
    coloraxis_colorbar_title="Sales (₹)"
)

# Save interactive map
fig.write_html("india_sales_map.html")

fig.show()

print("\nIndia Sales Map created successfully!")
# STEP 11: OVERALL BUSINESS INSIGHTS

print("\n========== BUSINESS INSIGHTS ==========")

print("Total Sales: ₹", round(df["sales_inr"].sum(), 2))
print("Total Profit: ₹", round(df["profit_inr"].sum(), 2))
print("Total Orders:", df["order_id"].nunique())
print("Total Customers:", df["customer_id"].nunique())
print("Total Cities:", df["city"].nunique())
print("Total States:", df["state"].nunique())

print("\nHighest Sales State:")
print(state_analysis.loc[
    state_analysis["Total_Sales"].idxmax()
])

print("\nHighest Profit State:")
print(state_analysis.loc[
    state_analysis["Total_Profit"].idxmax()
])

print("\nHighest Growth State:")
print(state_analysis.loc[
    state_analysis["Sales_Growth_Percentage"].idxmax()
])

print("\nLowest Profit State:")
print(state_analysis.loc[
    state_analysis["Total_Profit"].idxmin()
])