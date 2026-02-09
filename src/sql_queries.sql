-- Average listing price by city
SELECT City, AVG(Price) AS Average_Listing_Price
FROM listings
GROUP BY City;

-- Average price per sqft by property type
SELECT Property_Type, AVG(Price / Area_sqft) AS Average_Price_per_Sqft
FROM listings
GROUP BY Property_Type;

-- Furnishing status vs price
SELECT Furnishing_Status, AVG(Price) AS Average_Price
FROM property_attributes
JOIN listings ON property_attributes.Listing_ID = listings.Listing_ID
GROUP BY Furnishing_Status;

-- Metro distance vs price
SELECT Metro_Distance_Km, AVG(Price) AS Average_Price
FROM property_attributes
JOIN listings ON property_attributes.Listing_ID = listings.Listing_ID
GROUP BY Metro_Distance_Km;

-- Rented vs non-rented price comparison
SELECT Is_Rented, AVG(Price) AS Average_Price
FROM property_attributes
JOIN listings ON property_attributes.Listing_ID = listings.Listing_ID
GROUP BY Is_Rented;

-- Bedrooms/Bathrooms vs price
SELECT Bedrooms, Bathrooms, AVG(Price) AS Average_Price
FROM property_attributes
JOIN listings ON property_attributes.Listing_ID = listings.Listing_ID
GROUP BY Bedrooms, Bathrooms;

-- Parking/Power backup vs price
SELECT Parking_Available, Power_Backup, AVG(Price) AS Average_Price
FROM property_attributes
JOIN listings ON property_attributes.Listing_ID = listings.Listing_ID
GROUP BY Parking_Available, Power_Backup;

-- Year built vs price
SELECT Year_Built, AVG(Price) AS Average_Price
FROM property_attributes
JOIN listings ON property_attributes.Listing_ID = listings.Listing_ID
GROUP BY Year_Built;

-- Median price by city (using AVG as approximation since SQLite doesn't have MEDIAN)
SELECT City, AVG(Price) AS Avg_Price
FROM listings
GROUP BY City;

-- Price bucket distribution
SELECT 
    CASE 
        WHEN Price < 100000 THEN 'Under 100k'
        WHEN Price BETWEEN 100000 AND 300000 THEN '100k - 300k'
        WHEN Price BETWEEN 300000 AND 500000 THEN '300k - 500k'
        ELSE 'Above 500k'
    END AS Price_Bucket,
    COUNT(*) AS Count
FROM listings
GROUP BY Price_Bucket;

-- Average days on market by city
SELECT City, AVG(Days_On_Market) AS Average_Days_On_Market
FROM sales
JOIN listings ON sales.Listing_ID = listings.Listing_ID
GROUP BY City;

-- Fastest selling property type
SELECT Property_Type, AVG(Days_On_Market) AS Average_Days_On_Market
FROM sales
JOIN listings ON sales.Listing_ID = listings.Listing_ID
GROUP BY Property_Type
ORDER BY Average_Days_On_Market ASC
LIMIT 1;

-- % sold above listing price
SELECT 
    (SUM(CASE WHEN Sale_Price > Price THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) AS Percent_Sold_Above_Listing_Price
FROM sales
JOIN listings ON sales.Listing_ID = listings.Listing_ID;

-- Sale-to-list price ratio by city
SELECT City, AVG(Sale_Price / Price) AS Sale_to_List_Price_Ratio
FROM sales
JOIN listings ON sales.Listing_ID = listings.Listing_ID
GROUP BY City;

-- Listings taking more than 90 days
SELECT COUNT(*) AS Listings_Taking_Over_90_Days
FROM sales
WHERE Days_On_Market > 90;

-- Monthly sales trend
SELECT strftime('%Y-%m', Sale_Date) AS Month, COUNT(*) AS Sales_Count
FROM sales
GROUP BY Month;

-- Unsold listings
SELECT COUNT(*) AS Unsold_Listings
FROM listings
WHERE Listing_ID NOT IN (SELECT Listing_ID FROM sales);

-- Top agents by deals closed
SELECT l.Agent_ID, COUNT(s.Sale_ID) AS Deals_Closed
FROM listings l
JOIN sales s ON l.Listing_ID = s.Listing_ID
GROUP BY l.Agent_ID
ORDER BY Deals_Closed DESC
LIMIT 10;

-- Top agents by total revenue
SELECT Agent_ID, SUM(Sale_Price) AS Total_Revenue
FROM sales
JOIN listings ON sales.Listing_ID = listings.Listing_ID
GROUP BY Agent_ID
ORDER BY Total_Revenue DESC
LIMIT 10;

-- Fastest closing agents
SELECT l.Agent_ID, AVG(s.Days_On_Market) AS Average_Closing_Days
FROM listings l
JOIN sales s ON l.Listing_ID = s.Listing_ID
GROUP BY l.Agent_ID
ORDER BY Average_Closing_Days ASC
LIMIT 10;

-- Experience vs deals correlation
SELECT Experience_Years, COUNT(*) AS Deals_Closed
FROM agents_enhanced
JOIN sales ON agents_enhanced.Agent_ID = sales.Agent_ID
GROUP BY Experience_Years;

-- Rating vs closing speed
SELECT ae.Rating, AVG(s.Days_On_Market) AS Average_Closing_Days
FROM agents_enhanced ae
JOIN listings l ON ae.Agent_ID = l.Agent_ID
JOIN sales s ON l.Listing_ID = s.Listing_ID
GROUP BY ae.Rating;

-- Agents with most active listings
SELECT Agent_ID, COUNT(*) AS Active_Listings
FROM listings
GROUP BY Agent_ID
ORDER BY Active_Listings DESC
LIMIT 10;

-- Average commission earned by agent
SELECT ae.Agent_ID, AVG(ae.Commission_Rate) AS Average_Commission
FROM agents_enhanced ae
JOIN listings l ON ae.Agent_ID = l.Agent_ID
JOIN sales s ON l.Listing_ID = s.Listing_ID
GROUP BY ae.Agent_ID;

-- Investor vs End User %
SELECT Buyer_Type, COUNT(*) * 100.0 / (SELECT COUNT(*) FROM buyers) AS Percentage
FROM buyers
GROUP BY Buyer_Type;

-- City-wise loan uptake rate
SELECT l.City, COUNT(b.Buyer_ID) * 100.0 / (SELECT COUNT(*) FROM buyers) AS Loan_Uptake_Rate
FROM buyers b
JOIN sales s ON b.Sale_ID = s.Sale_ID
JOIN listings l ON s.Listing_ID = l.Listing_ID
WHERE b.Loan_Taken = 1
GROUP BY l.City;

-- Average loan amount by buyer type
SELECT Buyer_Type, AVG(Loan_Amount) AS Average_Loan_Amount
FROM buyers
GROUP BY Buyer_Type;

-- Most used payment mode
SELECT Payment_Mode, COUNT(*) AS Count
FROM buyers
GROUP BY Payment_Mode
ORDER BY Count DESC
LIMIT 1;

-- Loan-backed vs non-loan closing time
SELECT Loan_Taken, AVG(Days_On_Market) AS Average_Closing_Time
FROM buyers
JOIN sales ON buyers.Sale_ID = sales.Sale_ID
GROUP BY Loan_Taken;