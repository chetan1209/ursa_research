# Warehouse Edge Analytics

A Jupyter Notebook implementation for performing edge analytics on warehouse inventory data. This project analyzes warehouse data to identify stockout risks, reorder needs, picking inefficiencies, and other operational issues using real-time edge-style rules.

## Overview

This notebook implements an **edge analytics** approach to warehouse management, processing data locally to generate real-time insights and alerts. The system:

- Loads warehouse inventory data from a CSV file
- Applies edge-style analytical rules to detect issues
- Generates alerts for critical conditions
- Visualizes key metrics and alert distributions
- Publishes telemetry data to an MQTT broker for real-time monitoring

## Features

### Edge Analytics Rules

The notebook implements five key analytical rules:

1. **STOCKOUT_RISK**: Identifies items where forecasted demand exceeds current stock levels
2. **REORDER**: Flags items at or below reorder point
3. **CHRONIC_UNDERSTOCK**: Detects fast-moving items with recent stockouts
4. **LAYOUT_PICKING_ISSUE**: Identifies items with picking times above zone-specific thresholds
5. **EXCESS_CARRYING_COST**: Highlights slow-moving items with high holding costs

### Outputs

- **Alerts DataFrame**: Detailed list of all triggered alerts with item IDs, zones, and reasons
- **Visualizations**: 
  - Bar chart of alert counts by type
  - Histogram of stock level distribution
- **Summary Statistics**: Most frequent alert types and recommendations
- **MQTT Telemetry**: Full warehouse telemetry published to MQTT broker

## Requirements

### Python Dependencies

Install the required packages using:

```bash
pip install -r requirements.txt
```

The following packages are required:
- `pandas` - Data manipulation and analysis
- `numpy` - Numerical operations
- `matplotlib` - Data visualization
- `paho-mqtt` - MQTT client for publishing telemetry

### Data Requirements

Your CSV file must contain the following columns:

- `item_id` - Unique identifier for each item
- `category` - Item category
- `stock_level` - Current stock quantity
- `reorder_point` - Reorder threshold
- `reorder_frequency_days` - Days between reorders
- `lead_time_days` - Supplier lead time
- `daily_demand` - Average daily demand
- `demand_std_dev` - Standard deviation of demand
- `item_popularity_score` - Popularity metric (0-1)
- `storage_location_id` - Storage location identifier
- `zone` - Warehouse zone (A, B, C, D, etc.)
- `picking_time_seconds` - Time to pick item
- `handling_cost_per_unit` - Handling cost
- `unit_price` - Item unit price
- `holding_cost_per_unit_day` - Daily holding cost
- `stockout_count_last_month` - Stockout occurrences
- `order_fulfillment_rate` - Fulfillment rate (0-1)
- `total_orders_last_month` - Order count
- `turnover_ratio` - Inventory turnover ratio
- `layout_efficiency_score` - Layout efficiency (0-1)
- `last_restock_date` - Date of last restock (YYYY-MM-DD format)
- `forecasted_demand_next_7d` - 7-day demand forecast
- `KPI_score` - Overall KPI score (0-1)

## Setup

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Update the CSV path**:
   - Open `warehouse_edge_analysis.ipynb`
   - In the first code cell, update `CSV_PATH` to point to your dataset:
   ```python
   CSV_PATH = "/path/to/your/dataset.csv"
   ```

4. **Configure MQTT (optional)**:
   - If you want to publish telemetry, ensure an MQTT broker is running on `127.0.0.1:1883`
   - To use a different broker, modify the connection parameters in the MQTT publishing cell

## Usage

1. **Open the notebook**:
   ```bash
   jupyter notebook warehouse_edge_analysis.ipynb
   ```

2. **Run all cells** sequentially:
   - The notebook will load your data
   - Apply edge analytics rules
   - Generate alerts
   - Create visualizations
   - Publish telemetry (if MQTT broker is available)

3. **Review outputs**:
   - Check the alerts DataFrame for detailed alert information
   - View visualizations to understand alert distribution and stock levels
   - Read the summary for key insights and recommendations

## MQTT Telemetry

The notebook publishes full warehouse telemetry to an MQTT broker with the following structure:

```json
{
  "telemetry": [
    {
      "item_id": "ITM10000",
      "category": "Pharma",
      "stock_level": 283,
      ...
    }
  ],
  "total_items": 3204,
  "alert_summary": {
    "CHRONIC_UNDERSTOCK": 876,
    "STOCKOUT_RISK": 450,
    ...
  },
  "total_alerts": 3084
}
```

**Topic**: `warehouse/lab01/items/SKU101/telemetry`

**Broker**: `127.0.0.1:1883` (configurable)

## Alert Types and Recommendations

- **STOCKOUT_RISK** → Check forecasting vs. on-hand; consider safety stock
- **REORDER** → Validate reorder points and lead times
- **CHRONIC_UNDERSTOCK** → Persistent under-provisioning for fast movers
- **LAYOUT_PICKING_ISSUE** → Investigate placement and paths in the affected zone(s)
- **EXCESS_CARRYING_COST** → Reduce inventory or holding time for slow movers

## File Structure

```
.
├── warehouse_edge_analysis.ipynb  # Main analysis notebook
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── dataset.csv.csv                # Your warehouse data (update path in notebook)
```

## Notes

- The notebook automatically handles datetime serialization for JSON/MQTT publishing
- All datetime columns are converted to ISO format strings
- The MQTT client uses callback API version 1 (explicitly set to avoid deprecation warnings)
- Visualizations use matplotlib with default styling

## Troubleshooting

### Import Errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### File Not Found
- Verify the `CSV_PATH` in the notebook points to your dataset
- Check that the file exists and is readable

### MQTT Connection Errors
- Ensure an MQTT broker is running on the specified host/port
- Check firewall settings if using a remote broker
- The notebook will still complete analysis even if MQTT publishing fails

### JSON Serialization Errors
- The notebook handles datetime conversion automatically
- If you encounter other serialization issues, check for NaN values or unsupported data types

## License

This project is provided as-is for warehouse analytics and edge computing research.

## Author

Created for warehouse edge analytics research and development.

