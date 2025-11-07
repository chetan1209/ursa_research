"""
Warehouse Edge Analytics System - Real-time Inventory Monitoring
Simulates edge device logic for smart warehouse operations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import serial
import time
import threading

# Set style for better visualizations
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# ============================================================================
# ARDUINO COMMUNICATION SETUP
# ============================================================================
class ArduinoController:
    def __init__(self, port='/dev/ttyUSB0', baudrate=9600):
        """
        Initialize Arduino communication
        Adjust port based on your system:
        - Windows: 'COM3', 'COM4', etc.
        - Mac/Linux: '/dev/ttyUSB0', '/dev/ttyACM0', etc.
        """
        self.port = port
        self.baudrate = baudrate
        self.arduino = None
        self.connected = False
        
        # Alert type mappings
        self.alert_types = {
            'STOCKOUT_RISK': 1,
            'REORDER_NEEDED': 2,
            'OVERSTOCK': 3,
            'LOW_KPI': 4,
            'SLOW_MOVING': 5
        }
        
        # Severity mappings
        self.severity_levels = {
            'HIGH': 3,
            'MEDIUM': 2,
            'LOW': 1
        }
        
        # Zone mappings
        self.zone_mapping = {
            'Zone_A': 0,
            'Zone_B': 45,
            'Zone_C': 90,
            'Zone_D': 135
        }
    
    def connect(self):
        """Establish connection with Arduino"""
        try:
            self.arduino = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2)  # Wait for Arduino to initialize
            self.connected = True
            print(f"✓ Connected to Arduino on {self.port}")
            return True
        except Exception as e:
            print(f"✗ Failed to connect to Arduino: {e}")
            print("Make sure Arduino is connected and port is correct")
            self.connected = False
            return False
    
    def disconnect(self):
        """Close Arduino connection"""
        if self.arduino and self.arduino.is_open:
            self.arduino.close()
            self.connected = False
            print("✓ Arduino connection closed")
    
    def send_alert(self, alert_type, severity, zone):
        """Send alert command to Arduino"""
        if not self.connected:
            print("⚠ Arduino not connected - cannot send alert")
            return False
        
        try:
            # Format: "ALERT:type:severity:zone"
            alert_code = self.alert_types.get(alert_type, 1)
            severity_code = self.severity_levels.get(severity, 1)
            zone_code = self.zone_mapping.get(zone, 0)
            
            command = f"ALERT:{alert_code}:{severity_code}:{zone_code}\n"
            self.arduino.write(command.encode())
            
            print(f"📡 Sent to Arduino: {alert_type} ({severity}) in {zone}")
            return True
        except Exception as e:
            print(f"✗ Failed to send alert to Arduino: {e}")
            return False
    
    def clear_alerts(self):
        """Clear all alerts on Arduino"""
        if not self.connected:
            return False
        
        try:
            self.arduino.write(b"CLEAR\n")
            print("📡 Cleared all Arduino alerts")
            return True
        except Exception as e:
            print(f"✗ Failed to clear alerts: {e}")
            return False
    
    def get_status(self):
        """Request status from Arduino"""
        if not self.connected:
            return False
        
        try:
            self.arduino.write(b"STATUS\n")
            time.sleep(0.1)
            if self.arduino.in_waiting > 0:
                response = self.arduino.readline().decode().strip()
                print(f"📡 Arduino Status: {response}")
                return response
        except Exception as e:
            print(f"✗ Failed to get Arduino status: {e}")
        return None
    
    def test_connection(self):
        """Test Arduino connection"""
        if not self.connected:
            return False
        
        try:
            self.arduino.write(b"TEST\n")
            print("📡 Sent test command to Arduino")
            return True
        except Exception as e:
            print(f"✗ Failed to send test command: {e}")
            return False

# Initialize Arduino controller
arduino_controller = ArduinoController()

print("=" * 60)
print("WAREHOUSE EDGE ANALYTICS SYSTEM")
print("=" * 60)
print()

# ============================================================================
# ARDUINO CONNECTION SETUP
# ============================================================================
print("STEP 0: Connecting to Arduino Hardware...")
print("-" * 60)

# Try to connect to Arduino (comment out if no Arduino connected)
try:
    arduino_controller.connect()
    if arduino_controller.connected:
        print("✓ Arduino hardware connected and ready")
        arduino_controller.test_connection()
    else:
        print("⚠ Arduino not connected - running in software-only mode")
except Exception as e:
    print(f"⚠ Arduino connection failed: {e}")
    print("⚠ Running in software-only mode")

print()

# ============================================================================
# STEP 1: LOAD DATASET
# ============================================================================
print("STEP 1: Loading Dataset...")
print("-" * 60)

# For demonstration, create a sample dataset
# REPLACE THIS with: df = pd.read_csv('your_warehouse_data.csv')

np.random.seed(42)
n_items = 100

sample_data = {
    'item_id': [f'ITEM_{i:04d}' for i in range(1, n_items + 1)],
    'item_name': [f'Product_{i}' for i in range(1, n_items + 1)],
    'warehouse_zone': np.random.choice(['Zone_A', 'Zone_B', 'Zone_C', 'Zone_D'], n_items),
    'stock_level': np.random.randint(0, 500, n_items),
    'forecasted_demand_next_7d': np.random.randint(50, 600, n_items),
    'reorder_point': np.random.randint(50, 150, n_items),
    'max_capacity': np.random.randint(400, 1000, n_items),
    'KPI_score': np.random.uniform(0.3, 1.0, n_items).round(2),
    'pick_rate_per_hour': np.random.randint(5, 50, n_items),
    'days_since_last_restock': np.random.randint(0, 30, n_items)
}

df = pd.DataFrame(sample_data)

print(f"✓ Dataset loaded: {len(df)} items")
print(f"✓ Zones: {df['warehouse_zone'].nunique()} zones")
print(f"✓ Columns: {list(df.columns)}")
print()
print("Sample Data:")
print(df.head())
print()

# ============================================================================
# STEP 2: EDGE ANALYTICS - DEFINE ALERT RULES
# ============================================================================
print("=" * 60)
print("STEP 2: Edge Analytics - Applying Real-Time Rules")
print("-" * 60)

# Initialize alerts dataframe
alerts = []

# Rule 1: STOCKOUT RISK
# Condition: Forecasted demand > Current stock level
stockout_items = df[df['forecasted_demand_next_7d'] > df['stock_level']]
for idx, row in stockout_items.iterrows():
    shortage = row['forecasted_demand_next_7d'] - row['stock_level']
    alerts.append({
        'item_id': row['item_id'],
        'item_name': row['item_name'],
        'zone': row['warehouse_zone'],
        'alert_type': 'STOCKOUT_RISK',
        'severity': 'HIGH',
        'message': f"Demand ({row['forecasted_demand_next_7d']}) exceeds stock ({row['stock_level']}) by {shortage} units",
        'stock_level': row['stock_level'],
        'demand': row['forecasted_demand_next_7d']
    })

# Rule 2: REORDER NEEDED
# Condition: Stock level below reorder point
reorder_items = df[df['stock_level'] < df['reorder_point']]
for idx, row in reorder_items.iterrows():
    alerts.append({
        'item_id': row['item_id'],
        'item_name': row['item_name'],
        'zone': row['warehouse_zone'],
        'alert_type': 'REORDER_NEEDED',
        'severity': 'MEDIUM',
        'message': f"Stock ({row['stock_level']}) below reorder point ({row['reorder_point']})",
        'stock_level': row['stock_level'],
        'demand': row['forecasted_demand_next_7d']
    })

# Rule 3: OVERSTOCK
# Condition: Stock level > 80% of max capacity AND low forecasted demand
df['stock_percentage'] = (df['stock_level'] / df['max_capacity']) * 100
overstock_items = df[(df['stock_percentage'] > 80) & 
                      (df['forecasted_demand_next_7d'] < df['stock_level'] * 0.3)]
for idx, row in overstock_items.iterrows():
    alerts.append({
        'item_id': row['item_id'],
        'item_name': row['item_name'],
        'zone': row['warehouse_zone'],
        'alert_type': 'OVERSTOCK',
        'severity': 'LOW',
        'message': f"High stock ({row['stock_level']}, {row['stock_percentage']:.1f}% capacity) with low demand ({row['forecasted_demand_next_7d']})",
        'stock_level': row['stock_level'],
        'demand': row['forecasted_demand_next_7d']
    })

# Rule 4: LOW KPI PERFORMANCE
# Condition: KPI score < 0.5
low_kpi_items = df[df['KPI_score'] < 0.5]
for idx, row in low_kpi_items.iterrows():
    alerts.append({
        'item_id': row['item_id'],
        'item_name': row['item_name'],
        'zone': row['warehouse_zone'],
        'alert_type': 'LOW_KPI',
        'severity': 'MEDIUM',
        'message': f"KPI score ({row['KPI_score']}) below threshold (0.5)",
        'stock_level': row['stock_level'],
        'demand': row['forecasted_demand_next_7d']
    })

# Rule 5: SLOW MOVING INVENTORY
# Condition: Low pick rate AND high days since last restock
slow_moving = df[(df['pick_rate_per_hour'] < 10) & 
                  (df['days_since_last_restock'] > 20)]
for idx, row in slow_moving.iterrows():
    alerts.append({
        'item_id': row['item_id'],
        'item_name': row['item_name'],
        'zone': row['warehouse_zone'],
        'alert_type': 'SLOW_MOVING',
        'severity': 'LOW',
        'message': f"Low pick rate ({row['pick_rate_per_hour']}/hr) and {row['days_since_last_restock']} days since restock",
        'stock_level': row['stock_level'],
        'demand': row['forecasted_demand_next_7d']
    })

# Create alerts dataframe
alerts_df = pd.DataFrame(alerts)

print(f"✓ Total alerts generated: {len(alerts_df)}")
print()

# ============================================================================
# SEND ALERTS TO ARDUINO HARDWARE
# ============================================================================
if len(alerts_df) > 0 and arduino_controller.connected:
    print("STEP 2.5: Sending Alerts to Arduino Hardware...")
    print("-" * 60)
    
    # Send each alert to Arduino
    for idx, alert in alerts_df.iterrows():
        arduino_controller.send_alert(
            alert['alert_type'], 
            alert['severity'], 
            alert['zone']
        )
        time.sleep(0.5)  # Small delay between alerts
    
    print("✓ All alerts sent to Arduino hardware")
    print()
elif len(alerts_df) > 0:
    print("⚠ Alerts generated but Arduino not connected - hardware alerts skipped")
    print()

if len(alerts_df) > 0:
    print("Alert Summary by Type:")
    print(alerts_df['alert_type'].value_counts())
    print()
    print("Alert Summary by Zone:")
    print(alerts_df['zone'].value_counts())
    print()
    print("Sample Alerts:")
    print(alerts_df[['item_id', 'zone', 'alert_type', 'severity']].head(10))
else:
    print("⚠ No alerts detected - warehouse operating normally!")
    # Clear any existing alerts on Arduino
    if arduino_controller.connected:
        arduino_controller.clear_alerts()

# ============================================================================
# STEP 3: VISUALIZATIONS
# ============================================================================
print()
print("=" * 60)
print("STEP 3: Generating Visualizations")
print("-" * 60)

if len(alerts_df) > 0:
    # Visualization 1: Alerts by Type
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Chart 1: Alert Count by Type
    alert_counts = alerts_df['alert_type'].value_counts()
    axes[0, 0].bar(range(len(alert_counts)), alert_counts.values, color='#FF6B6B')
    axes[0, 0].set_xticks(range(len(alert_counts)))
    axes[0, 0].set_xticklabels(alert_counts.index, rotation=45, ha='right')
    axes[0, 0].set_title('Alerts by Type', fontsize=14, fontweight='bold')
    axes[0, 0].set_ylabel('Count')
    axes[0, 0].grid(axis='y', alpha=0.3)
    
    # Chart 2: Alerts by Zone
    zone_counts = alerts_df['zone'].value_counts()
    colors = ['#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
    axes[0, 1].bar(zone_counts.index, zone_counts.values, color=colors[:len(zone_counts)])
    axes[0, 1].set_title('Alerts by Warehouse Zone', fontsize=14, fontweight='bold')
    axes[0, 1].set_ylabel('Count')
    axes[0, 1].grid(axis='y', alpha=0.3)
    
    # Chart 3: Severity Distribution
    severity_counts = alerts_df['severity'].value_counts()
    severity_colors = {'HIGH': '#FF4444', 'MEDIUM': '#FFA500', 'LOW': '#FFD700'}
    colors_ordered = [severity_colors[sev] for sev in severity_counts.index]
    axes[1, 0].pie(severity_counts.values, labels=severity_counts.index, 
                    autopct='%1.1f%%', colors=colors_ordered, startangle=90)
    axes[1, 0].set_title('Alert Severity Distribution', fontsize=14, fontweight='bold')
    
    # Chart 4: Stock Level vs Demand for Critical Items
    critical = alerts_df[alerts_df['severity'] == 'HIGH'].head(10)
    if len(critical) > 0:
        x = np.arange(len(critical))
        width = 0.35
        axes[1, 1].bar(x - width/2, critical['stock_level'], width, 
                       label='Stock Level', color='#4ECDC4')
        axes[1, 1].bar(x + width/2, critical['demand'], width, 
                       label='Forecasted Demand', color='#FF6B6B')
        axes[1, 1].set_xlabel('Item ID')
        axes[1, 1].set_ylabel('Units')
        axes[1, 1].set_title('Critical Items: Stock vs Demand', fontsize=14, fontweight='bold')
        axes[1, 1].set_xticks(x)
        axes[1, 1].set_xticklabels([item[:8] for item in critical['item_id']], 
                                    rotation=45, ha='right')
        axes[1, 1].legend()
        axes[1, 1].grid(axis='y', alpha=0.3)
    else:
        axes[1, 1].text(0.5, 0.5, 'No High Severity Alerts', 
                        ha='center', va='center', fontsize=12)
        axes[1, 1].set_title('Critical Items: Stock vs Demand', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('warehouse_alerts_dashboard.png', dpi=300, bbox_inches='tight')
    print("✓ Dashboard saved as 'warehouse_alerts_dashboard.png'")
    plt.show()
    
    # Additional Visualization: Zone Health Heatmap
    fig, ax = plt.subplots(figsize=(10, 6))
    zone_alert_matrix = pd.crosstab(alerts_df['zone'], alerts_df['alert_type'])
    sns.heatmap(zone_alert_matrix, annot=True, fmt='d', cmap='YlOrRd', 
                cbar_kws={'label': 'Alert Count'}, ax=ax)
    ax.set_title('Warehouse Zone Health Matrix', fontsize=14, fontweight='bold')
    ax.set_xlabel('Alert Type')
    ax.set_ylabel('Warehouse Zone')
    plt.tight_layout()
    plt.savefig('zone_health_heatmap.png', dpi=300, bbox_inches='tight')
    print("✓ Heatmap saved as 'zone_health_heatmap.png'")
    plt.show()

# ============================================================================
# STEP 4: SUMMARY REPORT
# ============================================================================
print()
print("=" * 60)
print("STEP 4: Summary Report")
print("=" * 60)
print()
print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()
print("WAREHOUSE HEALTH OVERVIEW")
print("-" * 60)
print(f"Total Items Monitored: {len(df)}")
print(f"Total Alerts Triggered: {len(alerts_df)}")
print(f"Alert Rate: {(len(alerts_df) / len(df) * 100):.1f}%")
print()

if len(alerts_df) > 0:
    print("MOST FREQUENT ALERT:")
    most_common = alerts_df['alert_type'].value_counts().iloc[0]
    print(f"  → {alerts_df['alert_type'].value_counts().index[0]}: {most_common} occurrences")
    print()
    
    print("MOST AFFECTED ZONE:")
    worst_zone = alerts_df['zone'].value_counts().iloc[0]
    print(f"  → {alerts_df['zone'].value_counts().index[0]}: {worst_zone} alerts")
    print()
    
    print("CRITICAL ITEMS (HIGH SEVERITY):")
    high_severity = alerts_df[alerts_df['severity'] == 'HIGH']
    if len(high_severity) > 0:
        for idx, alert in high_severity.head(5).iterrows():
            print(f"  • {alert['item_id']} ({alert['zone']}): {alert['alert_type']}")
    else:
        print("  ✓ No critical items")
    print()
    
    print("INSIGHTS:")
    print("-" * 60)
    
    # Insight 1: Stockout risk
    stockout_count = len(alerts_df[alerts_df['alert_type'] == 'STOCKOUT_RISK'])
    if stockout_count > 0:
        print(f"⚠ {stockout_count} items at risk of stockout - immediate restocking required")
    
    # Insight 2: KPI issues
    kpi_count = len(alerts_df[alerts_df['alert_type'] == 'LOW_KPI'])
    if kpi_count > 0:
        print(f"⚠ {kpi_count} items with poor performance metrics - review operations")
    
    # Insight 3: Zone concentration
    zone_concentration = (alerts_df['zone'].value_counts().iloc[0] / len(alerts_df) * 100)
    if zone_concentration > 40:
        print(f"⚠ {zone_concentration:.0f}% of alerts concentrated in one zone - investigate {alerts_df['zone'].value_counts().index[0]}")
    
    # Save detailed report
    alerts_df.to_csv('warehouse_alerts_detailed.csv', index=False)
    print()
    print("✓ Detailed alert report saved as 'warehouse_alerts_detailed.csv'")
else:
    print("✓ All warehouse operations within normal parameters")

print()
print("=" * 60)
print("EDGE ANALYTICS COMPLETE")
print("=" * 60)
print()
print("NEXT STEPS:")
print("1. Review critical alerts and take immediate action")
print("2. Schedule restocking for items below reorder point")
print("3. Investigate zones with high alert concentration")
print("4. Update forecasting models based on patterns")
print("=" * 60)

# ============================================================================
# CLEANUP AND DISCONNECT
# ============================================================================
print()
print("Cleaning up Arduino connection...")
if arduino_controller.connected:
    arduino_controller.clear_alerts()
    arduino_controller.disconnect()
    print("✓ Arduino disconnected safely")
else:
    print("✓ No Arduino connection to clean up")

print()
print("System shutdown complete!")