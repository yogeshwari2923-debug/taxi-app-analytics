import boto3, time, pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

athena = boto3.client('athena', region_name='ap-south-1')
S3_OUTPUT = 's3://taxi-datalake-yogi/athena-results/'

def run_query(sql):
    response = athena.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={'Database': 'taxi_db'},
        ResultConfiguration={'OutputLocation': S3_OUTPUT}
    )
    qid = response['QueryExecutionId']
    while True:
        status = athena.get_query_execution(QueryExecutionId=qid)
        state = status['QueryExecution']['Status']['State']
        if state in ['SUCCEEDED', 'FAILED']:
            break
        time.sleep(2)
    results = athena.get_query_results(QueryExecutionId=qid)
    rows = results['ResultSet']['Rows']
    headers = [c['VarCharValue'] for c in rows[0]['Data']]
    data = [[c.get('VarCharValue', '') for c in row['Data']] for row in rows[1:]]
    return pd.DataFrame(data, columns=headers)

print("Fetching data from Athena...")

# Query 1 — Revenue by city
df_city = run_query("""
    SELECT city,
           COUNT(*) AS total_rides,
           ROUND(SUM(fare), 2) AS total_revenue,
           ROUND(AVG(fare), 2) AS avg_fare
    FROM taxi_db.rides
    GROUP BY city
    ORDER BY total_revenue DESC
""")
df_city['total_revenue'] = df_city['total_revenue'].astype(float)
df_city['total_rides']   = df_city['total_rides'].astype(int)
df_city['avg_fare']      = df_city['avg_fare'].astype(float)

# Query 2 — Fare category split
df_cat = run_query("""
    SELECT farecategory,
           COUNT(*) AS rides,
           ROUND(SUM(fare), 2) AS revenue
    FROM taxi_db.rides
    GROUP BY farecategory
    ORDER BY revenue DESC
""")
df_cat['revenue'] = df_cat['revenue'].astype(float)
df_cat['rides']   = df_cat['rides'].astype(int)

# Query 3 — Surge multiplier by city
df_surge = run_query("""
    SELECT city,
           ROUND(AVG(surgemultiplier), 2) AS avg_surge,
           COUNT(*) AS surge_rides
    FROM taxi_db.rides
    WHERE surgemultiplier >= 1.5
    GROUP BY city
    ORDER BY avg_surge DESC
""")
df_surge['avg_surge']   = df_surge['avg_surge'].astype(float)
df_surge['surge_rides'] = df_surge['surge_rides'].astype(int)

# Query 4 — Event type distribution
df_event = run_query("""
    SELECT eventtype,
           COUNT(*) AS total
    FROM taxi_db.rides
    GROUP BY eventtype
    ORDER BY total DESC
""")
df_event['total'] = df_event['total'].astype(int)

# Query 5 — Top drivers by revenue
df_driver = run_query("""
    SELECT driverid,
           COUNT(*) AS rides,
           ROUND(SUM(fare), 2) AS revenue
    FROM taxi_db.rides
    GROUP BY driverid
    ORDER BY revenue DESC
    LIMIT 10
""")
df_driver['revenue'] = df_driver['revenue'].astype(float)
df_driver['rides']   = df_driver['rides'].astype(int)

print("Building dashboard...")

# Layout — 3 rows, 2 columns + 1 wide bottom
fig = plt.figure(figsize=(16, 18))
fig.suptitle('🚖 Taxi Ride Analytics Dashboard', fontsize=18, fontweight='bold', y=0.98)
gs = gridspec.GridSpec(3, 2, figure=fig, hspace=0.45, wspace=0.35)

# Chart 1 — Revenue by city (bar)
ax1 = fig.add_subplot(gs[0, 0])
bars = ax1.bar(df_city['city'], df_city['total_revenue'], color='steelblue', edgecolor='white')
ax1.set_title('Total Revenue by City (₹)', fontweight='bold')
ax1.set_xlabel('City')
ax1.set_ylabel('Revenue (₹)')
ax1.tick_params(axis='x', rotation=30)
for bar, val in zip(bars, df_city['total_revenue']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20,
             f'₹{val:.0f}', ha='center', va='bottom', fontsize=8)

# Chart 2 — Total rides by city (horizontal bar)
ax2 = fig.add_subplot(gs[0, 1])
ax2.barh(df_city['city'], df_city['total_rides'], color='coral', edgecolor='white')
ax2.set_title('Total Rides by City', fontweight='bold')
ax2.set_xlabel('Number of Rides')
for i, val in enumerate(df_city['total_rides']):
    ax2.text(val + 0.5, i, str(val), va='center', fontsize=9)

# Chart 3 — Fare category pie chart
ax3 = fig.add_subplot(gs[1, 0])
colors = ['#2196F3', '#FF9800', '#4CAF50']
wedges, texts, autotexts = ax3.pie(
    df_cat['revenue'],
    labels=df_cat['farecategory'],
    autopct='%1.1f%%',
    colors=colors,
    startangle=90
)
ax3.set_title('Revenue by Fare Category', fontweight='bold')

# Chart 4 — Surge by city (bar)
ax4 = fig.add_subplot(gs[1, 1])
ax4.bar(df_surge['city'], df_surge['avg_surge'], color='mediumpurple', edgecolor='white')
ax4.set_title('Avg Surge Multiplier by City', fontweight='bold')
ax4.set_xlabel('City')
ax4.set_ylabel('Avg Surge (x)')
ax4.axhline(y=1.5, color='red', linestyle='--', linewidth=1, label='Surge threshold (1.5x)')
ax4.legend(fontsize=8)
ax4.tick_params(axis='x', rotation=30)

# Chart 5 — Event type donut
ax5 = fig.add_subplot(gs[2, 0])
colors2 = ['#26A69A', '#EF5350', '#FFA726']
wedges2, texts2, autotexts2 = ax5.pie(
    df_event['total'],
    labels=df_event['eventtype'],
    autopct='%1.1f%%',
    colors=colors2,
    startangle=90,
    wedgeprops=dict(width=0.6)
)
ax5.set_title('Event Type Distribution', fontweight='bold')

# Chart 6 — Top 10 drivers by revenue
ax6 = fig.add_subplot(gs[2, 1])
ax6.barh(df_driver['driverid'], df_driver['revenue'], color='teal', edgecolor='white')
ax6.set_title('Top 10 Drivers by Revenue (₹)', fontweight='bold')
ax6.set_xlabel('Revenue (₹)')
ax6.tick_params(axis='y', labelsize=8)

plt.savefig('taxi_dashboard.png', dpi=150, bbox_inches='tight')
plt.show()
print("✅ Dashboard saved as taxi_dashboard.png")