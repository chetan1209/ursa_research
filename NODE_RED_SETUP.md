# Node-RED Warehouse Dashboard Setup

## Prerequisites

1. **Install Node-RED** (if not already installed):
   ```bash
   npm install -g node-red
   ```

2. **Install required Node-RED nodes**:
   ```bash
   npm install -g node-red-dashboard
   ```

3. **Start Node-RED**:
   ```bash
   node-red
   ```
   Then open http://localhost:1880 in your browser

## Importing the Flow

1. Open Node-RED editor (http://localhost:1880)
2. Click the **☰ menu** (top right) → **Import**
3. Copy and paste the contents of `warehouse_dashboard_flow.json`
4. Click **Import**
5. Click **Deploy** (top right button)

## Dashboard Access

After deploying:
- Open http://localhost:1880/ui
- You'll see the "Warehouse Analytics" tab

## What the Dashboard Shows

### 📊 Summary Cards
- **Total Items**: Total number of warehouse items
- **Total Alerts**: Number of items with alerts
- **Alert Rate**: Percentage of items with alerts

### 📈 Charts
- **Zone Statistics**: Bar chart showing items and alerts by zone
- **Stock Level Distribution**: Line chart of stock levels
- **Alert Breakdown**: Pie chart showing distribution of alert types

### 📋 Recent Alerts Table
- List of items with alerts
- Shows Item ID, Zone, Stock Level, and Alert Types
- Color-coded alert badges

## Troubleshooting

### Messages not appearing?
1. Check mosquitto is running: `lsof -i :1883`
2. Verify Node-RED MQTT broker config:
   - Host: `localhost`
   - Port: `1883`
3. Check the topic subscription matches:
   - Topic: `warehouse/+/+/+/telemetry` or `warehouse/#`

### Dashboard not loading?
1. Make sure `node-red-dashboard` is installed
2. Restart Node-RED after installing dashboard nodes
3. Check browser console for errors

## Customization

The flow is fully customizable:
- Modify colors in the template nodes
- Adjust chart types and settings
- Add more metrics or visualizations
- Change the MQTT topic if needed




