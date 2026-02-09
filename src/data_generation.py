"""
Data Generation Script for BrickView Real Estate Dataset
Generates 20,000 realistic listings with multiple cities, agents, sales, and buyers.
"""
import pandas as pd
import numpy as np
import json
import random
from datetime import datetime, timedelta
import os

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
NUM_LISTINGS = 20000
NUM_AGENTS = 500
NUM_BUYERS = 10000

# US Cities with realistic distributions
CITIES = {
    'Springfield': {'state': 'IL', 'weight': 0.05, 'base_price': 250000},
    'Chicago': {'state': 'IL', 'weight': 0.15, 'base_price': 450000},
    'Houston': {'state': 'TX', 'weight': 0.12, 'base_price': 320000},
    'Miami': {'state': 'FL', 'weight': 0.10, 'base_price': 380000},
    'Seattle': {'state': 'WA', 'weight': 0.08, 'base_price': 520000},
    'Denver': {'state': 'CO', 'weight': 0.07, 'base_price': 410000},
    'Phoenix': {'state': 'AZ', 'weight': 0.08, 'base_price': 340000},
    'Atlanta': {'state': 'GA', 'weight': 0.09, 'base_price': 290000},
    'Boston': {'state': 'MA', 'weight': 0.06, 'base_price': 580000},
    'Portland': {'state': 'OR', 'weight': 0.05, 'base_price': 470000},
    'Dallas': {'state': 'TX', 'weight': 0.10, 'base_price': 350000},
    'San Diego': {'state': 'CA', 'weight': 0.05, 'base_price': 650000},
}

PROPERTY_TYPES = [
    'Single Family Home',
    'Condo',
    'Townhouse',
    'Multi-Family Home',
    'Apartment',
    'Studio',
    'Duplex'
]

FURNISHING_STATUS = ['Furnished', 'Semi-Furnished', 'Unfurnished']

PAYMENT_MODES = ['Cash', 'Mortgage', 'Credit Card', 'Bank Transfer', 'Check']

BUYER_TYPES = ['Investor', 'End User', 'First Time Buyer', 'Relocator', 'Foreign Buyer']

METRO_CITIES = ['Chicago', 'Houston', 'Miami', 'Seattle', 'Denver', 'Atlanta', 'Boston', 'Dallas', 'San Diego']


def generate_address(city):
    """Generate a realistic street address."""
    streets = [
        'Main St', 'Oak Ave', 'Elm St', 'Maple Dr', 'Cedar Ln', 
        'Pine St', 'Washington Ave', 'Park Blvd', 'Lake Dr', 
        'River Rd', 'Hill St', 'Forest Ave', 'Sunset Blvd', 
        'Highland Dr', 'Valley Rd', 'Meadow Ln', 'Garden St'
    ]
    street = random.choice(streets)
    number = random.randint(100, 9999)
    return f"{number} {street}"


def generate_zip(city):
    """Generate a realistic ZIP code based on city."""
    city_zips = {
        'Springfield': ['62701', '62702', '62703', '62704', '62705'],
        'Chicago': ['60601', '60602', '60603', '60604', '60605', '60606', '60607', '60608', '60609', '60610'],
        'Houston': ['77001', '77002', '77003', '77004', '77005', '77006', '77007', '77008', '77009', '77010'],
        'Miami': ['33101', '33102', '33103', '33104', '33105', '33106', '33107', '33108', '33109', '33110'],
        'Seattle': ['98101', '98102', '98103', '98104', '98105', '98106', '98107', '98108', '98109', '98110'],
        'Denver': ['80201', '80202', '80203', '80204', '80205', '80206', '80207', '80208', '80209', '80210'],
        'Phoenix': ['85001', '85002', '85003', '85004', '85005', '85006', '85007', '85008', '85009', '85010'],
        'Atlanta': ['30301', '30302', '30303', '30304', '30305', '30306', '30307', '30308', '30309', '30310'],
        'Boston': ['02101', '02102', '02103', '02104', '02105', '02106', '02107', '02108', '02109', '02110'],
        'Portland': ['97201', '97202', '97203', '97204', '97205', '97206', '97207', '97208', '97209', '97210'],
        'Dallas': ['75201', '75202', '75203', '75204', '75205', '75206', '75207', '75208', '75209', '75210'],
        'San Diego': ['92101', '92102', '92103', '92104', '92105', '92106', '92107', '92108', '92109', '92110'],
    }
    return random.choice(city_zips.get(city, ['10001', '10002', '10003']))


def generate_listings(num_listings):
    """Generate realistic listings data."""
    print(f"Generating {num_listings} listings...")
    
    # Create city weights list
    cities_list = []
    for city, data in CITIES.items():
        cities_list.extend([city] * int(data['weight'] * num_listings * 10))
    
    listings = []
    base_date = datetime(2020, 1, 1)
    
    for listing_id in range(1, num_listings + 1):
        city = random.choice(cities_list)
        city_data = CITIES[city]
        property_type = random.choice(PROPERTY_TYPES)
        
        # Generate realistic price based on property type and city
        price_multiplier = {
            'Single Family Home': 1.2,
            'Condo': 0.8,
            'Townhouse': 1.0,
            'Multi-Family Home': 1.3,
            'Apartment': 0.7,
            'Studio': 0.5,
            'Duplex': 1.1
        }.get(property_type, 1.0)
        
        base = city_data['base_price']
        price = int(base * price_multiplier * random.uniform(0.6, 1.5))
        
        # Generate area
        area_multiplier = {
            'Single Family Home': 1.3,
            'Condo': 0.8,
            'Townhouse': 1.0,
            'Multi-Family Home': 1.5,
            'Apartment': 0.7,
            'Studio': 0.4,
            'Duplex': 1.2
        }.get(property_type, 1.0)
        area = int(1200 * area_multiplier * random.uniform(0.7, 1.4))
        
        listed_date = (base_date + timedelta(days=random.randint(0, 1500))).strftime('%Y-%m-%d')
        
        listing = {
            'Listing_ID': listing_id,
            'Address': generate_address(city),
            'City': city,
            'State': city_data['state'],
            'Zip': generate_zip(city),
            'Property_Type': property_type,
            'Price': price,
            'Area_sqft': area,
            'Agent_ID': random.randint(1, NUM_AGENTS),
            'Listed_Date': listed_date
        }
        listings.append(listing)
    
    return listings


def generate_agents(num_agents):
    """Generate agents data."""
    print(f"Generating {num_agents} agents...")
    
    first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Lisa', 'William', 'Jennifer',
                   'James', 'Ashley', 'Charles', 'Jessica', 'Thomas', 'Amanda', 'Daniel', 'Nicole', 'Matthew', 'Stephanie']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
                   'Wilson', 'Anderson', 'Taylor', 'Thomas', 'Moore', 'Jackson', 'Martin', 'Lee', 'Thompson', 'White']
    
    agents = []
    cities_list = list(CITIES.keys())
    
    for agent_id in range(1, num_agents + 1):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        city = random.choice(cities_list)
        
        agent = {
            'Agent_ID': agent_id,
            'Name': f"{first_name} {last_name}",
            'City': city,
            'Contact': f"555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        }
        agents.append(agent)
    
    return agents


def generate_agents_enhanced(agents):
    """Generate enhanced agent data."""
    print(f"Generating enhanced agent data...")
    
    enhanced = []
    for agent in agents:
        enhanced.append({
            'Agent_ID': agent['Agent_ID'],
            'Commission_Rate': round(random.uniform(2.0, 6.0), 2),
            'Deals_Closed': random.randint(5, 200),
            'Rating': round(random.uniform(3.0, 5.0), 1),
            'Experience_Years': random.randint(1, 30),
            'Avg_Closing_Days': random.randint(15, 90)
        })
    
    return enhanced


def generate_property_attributes(listings):
    """Generate property attributes data."""
    print(f"Generating property attributes...")
    
    attributes = []
    for listing in listings:
        bedrooms = random.choice([1, 2, 3, 4, 5])
        bathrooms = random.choice([1, 1.5, 2, 2.5, 3, 3.5, 4])
        year_built = random.randint(1960, 2024)
        total_floors = random.randint(1, 50) if listing['Property_Type'] in ['Apartment', 'Condo'] else random.randint(1, 3)
        floor_number = random.randint(1, total_floors) if listing['Property_Type'] in ['Apartment', 'Condo'] else random.randint(1, total_floors)
        
        furnishing = random.choice(FURNISHING_STATUS)
        
        # Metro distance for metro cities
        metro_distance = round(random.uniform(0.5, 15.0), 1) if listing['City'] in METRO_CITIES else round(random.uniform(2.0, 30.0), 1)
        
        attribute = {
            'Attribute_ID': listing['Listing_ID'],
            'Listing_ID': listing['Listing_ID'],
            'Bedrooms': bedrooms,
            'Bathrooms': bathrooms,
            'Floor_Number': floor_number,
            'Total_Floors': total_floors,
            'Year_Built': year_built,
            'Is_Rented': random.choice([True, False, False, False]),  # 25% chance of being rented
            'Tenant_Count': random.randint(0, 5) if random.random() < 0.25 else 0,
            'Furnishing_Status': furnishing,
            'Metro_Distance_Km': metro_distance,
            'Parking_Available': random.choice([True, True, False]),  # 66% chance
            'Power_Backup': random.choice([True, False, False])  # 33% chance
        }
        attributes.append(attribute)
    
    return attributes


def generate_sales(listings, num_sales=None):
    """Generate sales data. Not all listings will have sales."""
    print(f"Generating sales data...")
    
    # About 70% of listings have sales
    if num_sales is None:
        num_sales = int(len(listings) * 0.7)
    
    sales = []
    sale_id = 1
    base_date = datetime(2020, 1, 1)
    
    # Randomly select listings that have sales
    sold_listings = random.sample(listings, num_sales)
    
    for listing in sold_listings:
        listed_date = datetime.strptime(listing['Listed_Date'], '%Y-%m-%d')
        sale_date = listed_date + timedelta(days=random.randint(7, 180))
        
        # Sale price is usually within 5% of listing price
        sale_price = int(listing['Price'] * random.uniform(0.95, 1.05))
        
        days_on_market = (sale_date - listed_date).days
        
        sale = {
            'Sale_ID': sale_id,
            'Listing_ID': listing['Listing_ID'],
            'Sale_Date': sale_date.strftime('%Y-%m-%d'),
            'Sale_Price': sale_price,
            'Days_On_Market': days_on_market
        }
        sales.append(sale)
        sale_id += 1
    
    return sales


def generate_buyers(sales, num_buyers=None):
    """Generate buyers data."""
    print(f"Generating buyers data...")
    
    if num_buyers is None:
        num_buyers = len(sales)
    
    buyers = []
    loan_providers = ['Bank of America', 'Wells Fargo', 'Chase', 'Quicken Loans', 'US Bank', 'Local Credit Union', 'Other']
    
    for i in range(num_buyers):
        sale = sales[i % len(sales)]
        buyer_type = random.choice(BUYER_TYPES)
        loan_taken = random.choice([True, False, False, False])  # 25% chance
        
        buyer = {
            'Buyer_ID': i + 1,
            'Sale_ID': sale['Sale_ID'],
            'Buyer_Type': buyer_type,
            'Payment_Mode': random.choice(PAYMENT_MODES),
            'Loan_Taken': loan_taken,
            'Loan_Provider': random.choice(loan_providers) if loan_taken else None,
            'Loan_Amount': random.randint(50000, 500000) if loan_taken else None
        }
        buyers.append(buyer)
    
    return buyers


def save_json(data, filename):
    """Save data to JSON file."""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Saved {filename}")


def main():
    """Main function to generate all data."""
    print("=" * 60)
    print("BrickView Data Generation Script")
    print("=" * 60)
    
    # Generate all data
    listings = generate_listings(NUM_LISTINGS)
    agents = generate_agents(NUM_AGENTS)
    agents_enhanced = generate_agents_enhanced(agents)
    property_attributes = generate_property_attributes(listings)
    sales = generate_sales(listings)
    buyers = generate_buyers(sales, NUM_BUYERS)
    
    # Save JSON files
    os.makedirs('data', exist_ok=True)
    
    save_json(listings, 'data/listings_20k.json')
    save_json(agents, 'data/agents_20k.json')
    save_json(agents_enhanced, 'data/agents_enhanced_20k.json')
    save_json(property_attributes, 'data/property_attributes_20k.json')
    save_json(buyers, 'data/buyers_20k.json')
    
    # Save sales as CSV (as per original format)
    sales_df = pd.DataFrame(sales)
    sales_df.to_csv('data/sales_20k.csv', index=False)
    print("Saved data/sales_20k.csv")
    
    # Print summary
    print("\n" + "=" * 60)
    print("DATA GENERATION SUMMARY")
    print("=" * 60)
    print(f"Listings: {len(listings)}")
    print(f"Agents: {len(agents)}")
    print(f"Sales: {len(sales)}")
    print(f"Buyers: {len(buyers)}")
    print(f"Property Attributes: {len(property_attributes)}")
    
    listings_df = pd.DataFrame(listings)
    print(f"\nCity Distribution:")
    print(listings_df['City'].value_counts())
    
    print(f"\nProperty Type Distribution:")
    print(listings_df['Property_Type'].value_counts())
    
    print("\n" + "=" * 60)
    print("Data generation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()

