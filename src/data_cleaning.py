import pandas as pd
import json
import os

def load_json(file_path):
    with open(file_path, 'r') as file:
        return json.load(file)

def clean_listings(data):
    df = pd.json_normalize(data)
    df['Listed_Date'] = pd.to_datetime(df['Listed_Date'], errors='coerce')
    df['Price'] = pd.to_numeric(df['Price'], errors='coerce')
    df['Area_sqft'] = pd.to_numeric(df['Area_sqft'], errors='coerce')
    df['City'] = df['City'].str.strip().str.title()
    df['Property_Type'] = df['Property_Type'].str.strip().str.title()
    return df

def clean_property_attributes(data):
    df = pd.json_normalize(data)
    df['Year_Built'] = pd.to_numeric(df['Year_Built'], errors='coerce')
    df['Bedrooms'] = pd.to_numeric(df['Bedrooms'], errors='coerce')
    df['Bathrooms'] = pd.to_numeric(df['Bathrooms'], errors='coerce')
    return df

def clean_agents(data):
    df = pd.json_normalize(data)
    df['Name'] = df['Name'].str.strip().str.title()
    return df

def clean_agents_enhanced(data):
    df = pd.json_normalize(data)
    df['Commission_Rate'] = pd.to_numeric(df['Commission_Rate'], errors='coerce')
    df['Deals_Closed'] = pd.to_numeric(df['Deals_Closed'], errors='coerce')
    return df

def clean_sales(data):
    df = pd.read_csv(data)
    df['Sale_Date'] = pd.to_datetime(df['Sale_Date'], errors='coerce')
    df['Sale_Price'] = pd.to_numeric(df['Sale_Price'], errors='coerce')
    df['Days_On_Market'] = pd.to_numeric(df['Days_On_Market'], errors='coerce')
    return df

def clean_buyers(data):
    df = pd.json_normalize(data)
    df['Loan_Amount'] = pd.to_numeric(df['Loan_Amount'], errors='coerce')
    return df

def main():
    listings = load_json('../data/listings_20k.json')
    property_attributes = load_json('../data/property_attributes_20k.json')
    agents = load_json('../data/agents_20k.json')
    agents_enhanced = load_json('../data/agents_enhanced_20k.json')
    sales = '../data/sales_20k.csv'
    buyers_data = load_json('../data/buyers_20k.json')
    buyers = buyers_data['buyers'] if 'buyers' in buyers_data else buyers_data

    listings_clean = clean_listings(listings)
    property_attributes_clean = clean_property_attributes(property_attributes)
    agents_clean = clean_agents(agents)
    agents_enhanced_clean = clean_agents_enhanced(agents_enhanced)
    sales_clean = clean_sales(sales)
    buyers_clean = clean_buyers(buyers)

    listings_clean.to_csv('../data/listings_clean.csv', index=False)
    property_attributes_clean.to_csv('../data/property_attributes_clean.csv', index=False)
    agents_clean.to_csv('../data/agents_clean.csv', index=False)
    agents_enhanced_clean.to_csv('../data/agents_enhanced_clean.csv', index=False)
    sales_clean.to_csv('../data/sales_clean.csv', index=False)
    buyers_clean.to_csv('../data/buyers_clean.csv', index=False)

if __name__ == "__main__":
    main()