import sqlite3
import pandas as pd
import json
import os

# Get the absolute path to the project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(BASE_DIR, 'db', 'brickview.db')

def create_database(db_name):
    """Create all tables, indexes, and views in the database."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    # Drop existing tables to ensure clean state
    cursor.execute('DROP TABLE IF EXISTS buyers')
    cursor.execute('DROP TABLE IF EXISTS sales')
    cursor.execute('DROP TABLE IF EXISTS property_attributes')
    cursor.execute('DROP TABLE IF EXISTS agents_enhanced')
    cursor.execute('DROP TABLE IF EXISTS listings')
    cursor.execute('DROP TABLE IF EXISTS agents')
    
    # Create listings table
    cursor.execute('''
        CREATE TABLE listings (
            Listing_ID INTEGER PRIMARY KEY,
            Address TEXT,
            City TEXT,
            State TEXT,
            Zip TEXT,
            Property_Type TEXT,
            Price REAL,
            Area_sqft REAL,
            Agent_ID INTEGER,
            Listed_Date DATE,
            FOREIGN KEY (Agent_ID) REFERENCES agents(Agent_ID)
        )
    ''')

    # Create property_attributes table
    cursor.execute('''
        CREATE TABLE property_attributes (
            Attribute_ID INTEGER PRIMARY KEY,
            Listing_ID INTEGER,
            Bedrooms INTEGER,
            Bathrooms INTEGER,
            Floor_Number INTEGER,
            Total_Floors INTEGER,
            Year_Built INTEGER,
            Is_Rented INTEGER,
            Tenant_Count INTEGER,
            Furnishing_Status TEXT,
            Metro_Distance_Km REAL,
            Parking_Available INTEGER,
            Power_Backup INTEGER,
            FOREIGN KEY (Listing_ID) REFERENCES listings(Listing_ID)
        )
    ''')

    # Create agents table
    cursor.execute('''
        CREATE TABLE agents (
            Agent_ID INTEGER PRIMARY KEY,
            Name TEXT,
            City TEXT,
            Contact TEXT
        )
    ''')

    # Create agents_enhanced table
    cursor.execute('''
        CREATE TABLE agents_enhanced (
            Agent_ID INTEGER PRIMARY KEY,
            Commission_Rate REAL,
            Deals_Closed INTEGER,
            Rating REAL,
            Experience_Years INTEGER,
            Avg_Closing_Days INTEGER,
            FOREIGN KEY (Agent_ID) REFERENCES agents(Agent_ID)
        )
    ''')

    # Create sales table
    cursor.execute('''
        CREATE TABLE sales (
            Sale_ID INTEGER PRIMARY KEY,
            Listing_ID INTEGER,
            Sale_Date DATE,
            Sale_Price REAL,
            Days_On_Market INTEGER,
            FOREIGN KEY (Listing_ID) REFERENCES listings(Listing_ID)
        )
    ''')

    # Create buyers table
    cursor.execute('''
        CREATE TABLE buyers (
            Buyer_ID INTEGER PRIMARY KEY,
            Sale_ID INTEGER,
            Buyer_Type TEXT,
            Payment_Mode TEXT,
            Loan_Taken INTEGER,
            Loan_Provider TEXT,
            Loan_Amount REAL,
            FOREIGN KEY (Sale_ID) REFERENCES sales(Sale_ID)
        )
    ''')

    # Create indexes
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_city ON listings (City)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_agent ON listings (Agent_ID)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_listing ON sales (Listing_ID)')

    # Create views
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS city_price_view AS
        SELECT City, AVG(Price) AS Average_Price
        FROM listings
        GROUP BY City
    ''')

    cursor.execute('''
        CREATE VIEW IF NOT EXISTS agent_sales_view AS
        SELECT a.Agent_ID, a.Name, COUNT(s.Sale_ID) AS Total_Sales, SUM(s.Sale_Price) AS Total_Revenue
        FROM agents a
        LEFT JOIN listings l ON a.Agent_ID = l.Agent_ID
        LEFT JOIN sales s ON l.Listing_ID = s.Listing_ID
        GROUP BY a.Agent_ID
    ''')

    conn.commit()
    conn.close()

def clean_data(df):
    """Clean and format dataframe before inserting."""
    # Strip and title case string columns
    string_cols = df.select_dtypes(include=['object']).columns
    for col in string_cols:
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str).str.strip().str.title()
    
    # Convert boolean columns to integers
    bool_cols = ['Is_Rented', 'Parking_Available', 'Power_Backup', 'Loan_Taken']
    for col in bool_cols:
        if col in df.columns:
            df[col] = df[col].astype(int)
    
    return df

def load_json(file_path):
    """Load JSON file and return as DataFrame."""
    with open(file_path, 'r') as f:
        data = json.load(f)
    return pd.DataFrame(data)

def insert_data(db_name):
    """Insert data from JSON files into the database."""
    conn = sqlite3.connect(db_name)
    
    # Load and insert agents
    agents_df = load_json(os.path.join(DATA_DIR, 'agents_20k.json'))
    agents_df = clean_data(agents_df)
    agents_df.to_sql('agents', conn, if_exists='replace', index=False)
    print(f"Inserted {len(agents_df)} agents")

    # Load and insert agents_enhanced
    agents_enhanced_df = load_json(os.path.join(DATA_DIR, 'agents_enhanced_20k.json'))
    agents_enhanced_df = clean_data(agents_enhanced_df)
    agents_enhanced_df.to_sql('agents_enhanced', conn, if_exists='replace', index=False)
    print(f"Inserted {len(agents_enhanced_df)} agent records")

    # Load and insert listings
    listings_df = load_json(os.path.join(DATA_DIR, 'listings_20k.json'))
    listings_df = clean_data(listings_df)
    listings_df.to_sql('listings', conn, if_exists='replace', index=False)
    print(f"Inserted {len(listings_df)} listings")

    # Load and insert property_attributes
    property_attributes_df = load_json(os.path.join(DATA_DIR, 'property_attributes_20k.json'))
    property_attributes_df = clean_data(property_attributes_df)
    property_attributes_df.to_sql('property_attributes', conn, if_exists='replace', index=False)
    print(f"Inserted {len(property_attributes_df)} property attributes")

    # Load and insert sales (CSV format)
    sales_df = pd.read_csv(os.path.join(DATA_DIR, 'sales_20k.csv'))
    sales_df = clean_data(sales_df)
    sales_df.to_sql('sales', conn, if_exists='replace', index=False)
    print(f"Inserted {len(sales_df)} sales")

    # Load and insert buyers
    buyers_df = load_json(os.path.join(DATA_DIR, 'buyers_20k.json'))
    buyers_df = clean_data(buyers_df)
    buyers_df.to_sql('buyers', conn, if_exists='replace', index=False)
    print(f"Inserted {len(buyers_df)} buyers")

    conn.commit()
    conn.close()

def verify_data(db_name):
    """Verify data was inserted correctly."""
    conn = sqlite3.connect(db_name)
    
    # Check listings
    listings_check = pd.read_sql_query('SELECT COUNT(*) as total, COUNT(DISTINCT City) as unique_cities FROM listings', conn)
    print(f"\n=== LISTINGS VERIFICATION ===")
    print(f"Total listings: {listings_check.iloc[0, 0]}")
    print(f"Unique cities: {listings_check.iloc[0, 1]}")
    
    # Check city distribution
    city_counts = pd.read_sql_query('SELECT City, COUNT(*) as count FROM listings GROUP BY City ORDER BY count DESC LIMIT 10', conn)
    print(f"\n=== TOP 10 CITIES ===")
    print(city_counts)
    
    conn.close()

if __name__ == "__main__":
    print("Creating database...")
    create_database(DB_PATH)
    
    print("\nInserting data...")
    insert_data(DB_PATH)
    
    print("\nVerifying data...")
    verify_data(DB_PATH)
    
    print("\nDatabase setup complete!")
