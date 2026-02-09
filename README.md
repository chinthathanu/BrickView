# BrickView: Real Estate Analytics Platform

## Overview
BrickView is a comprehensive Real Estate Analytics Dashboard designed to provide insights into property listings, pricing trends, sales performance, agent performance, and buyer behavior. The application utilizes Python, SQL, and Streamlit to deliver an interactive and user-friendly experience.

## Project Structure
```
BrickView
├── data
│   ├── listings_20k.json
│   ├── property_attributes_20k.json
│   ├── agents_20k.json
│   ├── agents_enhanced_20k.json
│   ├── sales_20k.csv
│   └── buyers_20k.json
├── db
│   └── brickview.db
├── src
│   ├── data_cleaning.py
│   ├── db_setup.py
│   ├── sql_queries.sql
│   └── app.py
├── requirements.txt
└── README.md
```

## Data Sources
- **listings_20k.json**: Contains property listing data including address, price, and property type.
- **property_attributes_20k.json**: Includes additional attributes for properties such as bedrooms, bathrooms, and features.
- **agents_20k.json**: Information about real estate agents including names and contact details.
- **agents_enhanced_20k.json**: Enhanced details about agents including commission rates and performance metrics.
- **sales_20k.csv**: Sales data detailing transactions including sale prices and dates.
- **buyers_20k.json**: Information about buyers including buyer type and financing details.

## Database
The project uses a SQLite or MySQL database (`brickview.db`) to store normalized tables and relationships for efficient data retrieval and analysis.

## Scripts
- **data_cleaning.py**: Handles data ingestion and cleaning, processing the JSON and CSV files, and exporting cleaned datasets to CSV.
- **db_setup.py**: Creates the database schema, including tables and relationships, and sets up indexes and views for performance.
- **sql_queries.sql**: Contains SQL queries for analyzing property listings, sales performance, agent performance, and buyer behavior.
- **app.py**: The main Streamlit application file that builds the dashboard with sidebar filters, visualizations, and different pages for insights.

## Requirements
To run this project, you need to install the required Python packages. You can do this by running:
```
pip install -r requirements.txt
```

## Running the Application
To start the Streamlit application, navigate to the `src` directory and run:
```
streamlit run app.py
```

## Contribution
Feel free to contribute to this project by submitting issues or pull requests. Your feedback and suggestions are welcome!

## License
This project is licensed under the MIT License.