from flask import Flask, render_template_string, jsonify, request
import random
import datetime
import math
import json
from geopy.distance import geodesic

app = Flask(__name__)

# Tamil Nadu districts coordinates
TAMIL_NADU_DISTRICTS = {
    "Chennai": (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Madurai": (9.9252, 78.1198),
    "Tiruchirappalli": (10.7905, 78.7047),
    "Salem": (11.6643, 78.1460),
    "Tirunelveli": (8.7139, 77.7567),
    "Tiruppur": (11.1085, 77.3411),
    "Erode": (11.3410, 77.7172),
    "Vellore": (12.9165, 79.1325),
    "Thoothukudi": (8.7642, 78.1348),
    "Dindigul": (10.3623, 77.9695),
    "Thanjavur": (10.7870, 79.1378),
    "Kanchipuram": (12.8333, 79.7000),
    "Kanyakumari": (8.0883, 77.5385),
    "Karur": (10.9603, 78.0767),
    "Krishnagiri": (12.5186, 78.2137),
    "Namakkal": (11.2200, 78.1700),
    "Nagapattinam": (10.7667, 79.8417),
    "Dharmapuri": (12.1270, 78.1560),
    "Ramanathapuram": (9.3767, 78.8300),
    "Pudukkottai": (10.3833, 78.8167),
    "Sivaganga": (9.8567, 78.4767),
    "Theni": (10.0100, 77.4772),
    "Tiruvannamalai": (12.2253, 79.0744),
    "Virudhunagar": (9.5833, 77.9500),
    "Cuddalore": (11.7500, 79.7500),
    "Nilgiris": (11.4000, 76.7000),
    "Perambalur": (11.2333, 78.8833),
    "Ariyalur": (11.1333, 79.0833),
    "Kallakurichi": (11.7333, 78.9667),
    "Ranipet": (12.9333, 79.3333),
    "Tenkasi": (8.9556, 77.3153),
    "Chengalpattu": (12.7000, 79.9833)
}

# Alert thresholds
ALERT_THRESHOLDS = {
    "air_quality": {"poor": 100, "moderate": 50},
    "water_turbidity": {"poor": 8.0, "moderate": 5.0},
    "co2_levels": {"poor": 420, "moderate": 400},
    "energy_renewable": {"poor": 30, "moderate": 40}
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ECOLENS - Tamil Nadu Environmental Monitoring</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        body {
            background: linear-gradient(135deg, #e8f5e9, #c8e6c9);
            color: #2e7d32;
            min-height: 100vh;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }

        header {
            background: rgba(76, 175, 80, 0.95);
            color: white;
            padding: 20px 0;
            text-align: center;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
            animation: fadeInDown 1s ease;
        }

        header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
        }

        header p {
            font-size: 1.2rem;
            opacity: 0.9;
        }

        .alert-banner {
            background: linear-gradient(135deg, #ff6b6b, #ee5a52);
            color: white;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            display: none;
            animation: pulse 2s infinite;
        }

        .alert-banner.show {
            display: block;
        }

        .dashboard {
            display: grid;
            grid-template-columns: 1fr 400px;
            gap: 20px;
            margin-bottom: 20px;
        }

        .map-container {
            background: white;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
            height: 600px;
        }

        #tamilNaduMap {
            height: 100%;
            width: 100%;
            border-radius: 15px;
        }

        .sidebar {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        .card {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease;
        }

        .card:hover {
            transform: translateY(-5px);
        }

        .card h2 {
            color: #388e3c;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 1.3rem;
        }

        .metrics-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
        }

        .metric {
            text-align: center;
            padding: 10px;
            border-radius: 10px;
            background: #f8f9fa;
        }

        .metric-value {
            font-size: 1.4rem;
            font-weight: bold;
            margin: 5px 0;
        }

        .metric-label {
            font-size: 0.9rem;
            color: #666;
        }

        .status-good { background: #d4edda; color: #155724; }
        .status-moderate { background: #fff3cd; color: #856404; }
        .status-poor { background: #f8d7da; color: #721c24; }

        .district-list {
            max-height: 300px;
            overflow-y: auto;
        }

        .district-item {
            padding: 10px;
            border-bottom: 1px solid #eee;
            cursor: pointer;
            transition: background 0.3s ease;
        }

        .district-item:hover {
            background: #f0f0f0;
        }

        .district-item.active {
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
        }

        .charts-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }

        .chart-card {
            background: white;
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }

        .chart-container {
            height: 250px;
            margin-top: 15px;
        }

        .prediction-section {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }

        .prediction-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }

        .prediction-card {
            background: linear-gradient(135deg, #a5d6a7, #81c784);
            border-radius: 10px;
            padding: 15px;
            color: white;
            text-align: center;
        }

        .prediction-value {
            font-size: 1.5rem;
            font-weight: bold;
            margin: 10px 0;
        }

        .controls {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }

        .control-btn {
            padding: 10px 20px;
            background: #4caf50;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            transition: background 0.3s ease;
        }

        .control-btn:hover {
            background: #388e3c;
        }

        @keyframes fadeInDown {
            from { opacity: 0; transform: translateY(-20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.02); }
            100% { transform: scale(1); }
        }

        .marker-cluster {
            background: rgba(76, 175, 80, 0.6);
            border-radius: 50%;
            text-align: center;
            color: white;
            font-weight: bold;
            border: 3px solid rgba(255, 255, 255, 0.8);
        }

        .legend {
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 0 15px rgba(0, 0, 0, 0.2);
        }

        .legend-item {
            display: flex;
            align-items: center;
            margin: 5px 0;
        }

        .legend-color {
            width: 20px;
            height: 20px;
            border-radius: 50%;
            margin-right: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1><i class="fas fa-leaf"></i> ECOLENS - Tamil Nadu Environmental Monitor</h1>
            <p>Real-time Environmental Monitoring & Predictive Analytics Across Tamil Nadu</p>
        </header>

        <div class="alert-banner" id="alertBanner">
            <i class="fas fa-exclamation-triangle"></i>
            <span id="alertMessage">Alert: Environmental parameters exceeding safe limits in multiple districts</span>
        </div>

        <div class="controls">
            <button class="control-btn" onclick="toggleAutoRefresh()">
                <i class="fas fa-sync-alt"></i> <span id="refreshText">Auto Refresh: ON</span>
            </button>
            <button class="control-btn" onclick="refreshData()">
                <i class="fas fa-redo"></i> Refresh Now
            </button>
            <button class="control-btn" onclick="toggleAlerts()">
                <i class="fas fa-bell"></i> <span id="alertsText">Alerts: ON</span>
            </button>
        </div>

        <div class="dashboard">
            <div class="map-container">
                <div id="tamilNaduMap"></div>
            </div>
            
            <div class="sidebar">
                <div class="card">
                    <h2><i class="fas fa-info-circle"></i> Selected District</h2>
                    <div id="districtInfo">
                        <p>Click on a district marker to view details</p>
                    </div>
                </div>

                <div class="card">
                    <h2><i class="fas fa-chart-bar"></i> Quick Stats</h2>
                    <div class="metrics-grid" id="quickStats">
                        <!-- Dynamic content will be loaded here -->
                    </div>
                </div>

                <div class="card">
                    <h2><i class="fas fa-list"></i> Districts Overview</h2>
                    <div class="district-list" id="districtList">
                        <!-- Dynamic content will be loaded here -->
                    </div>
                </div>
            </div>
        </div>

        <div class="charts-container">
            <div class="chart-card">
                <h2><i class="fas fa-smog"></i> Air Quality Trends</h2>
                <div class="chart-container">
                    <canvas id="airChart"></canvas>
                </div>
            </div>
            <div class="chart-card">
                <h2><i class="fas fa-tint"></i> Water Quality Trends</h2>
                <div class="chart-container">
                    <canvas id="waterChart"></canvas>
                </div>
            </div>
            <div class="chart-card">
                <h2><i class="fas fa-industry"></i> CO2 Emissions</h2>
                <div class="chart-container">
                    <canvas id="co2Chart"></canvas>
                </div>
            </div>
            <div class="chart-card">
                <h2><i class="fas fa-bolt"></i> Energy Resources</h2>
                <div class="chart-container">
                    <canvas id="energyChart"></canvas>
                </div>
            </div>
        </div>

        <div class="prediction-section">
            <h2><i class="fas fa-chart-line"></i> Predictive Analytics & Future Trends</h2>
            <div class="prediction-grid">
                <div class="prediction-card">
                    <h3>Air Quality Forecast</h3>
                    <div class="prediction-value" id="airPrediction">--</div>
                    <div class="prediction-trend" id="airTrend">--</div>
                </div>
                <div class="prediction-card">
                    <h3>Water Clarity Forecast</h3>
                    <div class="prediction-value" id="waterPrediction">--</div>
                    <div class="prediction-trend" id="waterTrend">--</div>
                </div>
                <div class="prediction-card">
                    <h3>CO2 Emissions Forecast</h3>
                    <div class="prediction-value" id="co2Prediction">--</div>
                    <div class="prediction-trend" id="co2Trend">--</div>
                </div>
                <div class="prediction-card">
                    <h3>Energy Transition</h3>
                    <div class="prediction-value" id="energyPrediction">--</div>
                    <div class="prediction-trend" id="energyTrend">--</div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>
    <script>
        // Global variables
        let map;
        let markers = {};
        let autoRefresh = true;
        let alertsEnabled = true;
        let refreshInterval;
        let currentData = {};

        // Initialize map
        function initMap() {
            // Tamil Nadu approximate center
            map = L.map('tamilNaduMap').setView([10.9412, 78.7012], 7);

            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap contributors'
            }).addTo(map);

            // Add legend
            const legend = L.control({position: 'bottomright'});
            legend.onAdd = function(map) {
                const div = L.DomUtil.create('div', 'legend');
                div.innerHTML = `
                    <h4>Status Legend</h4>
                    <div class="legend-item">
                        <div class="legend-color" style="background-color: #4caf50"></div>
                        <span>Good</span>
                    </div>
                    <div class="legend-item">
                        <div class="legend-color" style="background-color: #ff9800"></div>
                        <span>Moderate</span>
                    </div>
                    <div class="legend-item">
                        <div class="legend-color" style="background-color: #f44336"></div>
                        <span>Poor</span>
                    </div>
                `;
                return div;
            };
            legend.addTo(map);
        }

        // Update map with district data
        function updateMap(data) {
            // Clear existing markers
            Object.values(markers).forEach(marker => map.removeLayer(marker));

            markers = {};
            let alertCount = 0;

            // Add markers for each district
            Object.entries(data.districts).forEach(([districtName, districtData]) => {
                const coords = districtData.coordinates;
                const status = districtData.overall_status;
                
                // Determine marker color based on status
                let markerColor;
                if (status === 'good') markerColor = '#4caf50';
                else if (status === 'moderate') markerColor = '#ff9800';
                else markerColor = '#f44336';

                // Count alerts
                if (status === 'poor') alertCount++;

                // Create custom marker
                const marker = L.circleMarker([coords[0], coords[1]], {
                    radius: 15,
                    fillColor: markerColor,
                    color: '#fff',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.8
                }).addTo(map);

                // Add popup
                marker.bindPopup(`
                    <div style="min-width: 200px;">
                        <h3>${districtName}</h3>
                        <p><strong>Air Quality:</strong> ${districtData.air_quality.aqi} AQI</p>
                        <p><strong>Water Turbidity:</strong> ${districtData.water_quality.turbidity} NTU</p>
                        <p><strong>CO2 Levels:</strong> ${districtData.co2_emissions.level} ppm</p>
                        <p><strong>Renewable Energy:</strong> ${districtData.energy.resources.renewable}</p>
                        <p><strong>Overall Status:</strong> <span style="color: ${markerColor}">${status.toUpperCase()}</span></p>
                    </div>
                `);

                // Add click event
                marker.on('click', function() {
                    showDistrictDetails(districtName, districtData);
                });

                markers[districtName] = marker;
            });

            // Show alert banner if needed
            if (alertCount > 0 && alertsEnabled) {
                document.getElementById('alertMessage').textContent = 
                    `Alert: ${alertCount} districts experiencing poor environmental conditions`;
                document.getElementById('alertBanner').classList.add('show');
            } else {
                document.getElementById('alertBanner').classList.remove('show');
            }
        }

        // Show district details
        function showDistrictDetails(districtName, data) {
            const districtInfo = document.getElementById('districtInfo');
            districtInfo.innerHTML = `
                <h3>${districtName}</h3>
                <div class="metrics-grid">
                    <div class="metric status-${data.air_quality.status_class}">
                        <div class="metric-label">Air Quality</div>
                        <div class="metric-value">${data.air_quality.aqi} AQI</div>
                    </div>
                    <div class="metric status-${data.water_quality.status_class}">
                        <div class="metric-label">Water Turbidity</div>
                        <div class="metric-value">${data.water_quality.turbidity} NTU</div>
                    </div>
                    <div class="metric status-${data.co2_emissions.status_class}">
                        <div class="metric-label">CO2 Levels</div>
                        <div class="metric-value">${data.co2_emissions.level} ppm</div>
                    </div>
                    <div class="metric status-${data.energy.status_class}">
                        <div class="metric-label">Renewable Energy</div>
                        <div class="metric-value">${data.energy.resources.renewable}</div>
                    </div>
                </div>
            `;

            // Update district list active state
            document.querySelectorAll('.district-item').forEach(item => {
                item.classList.remove('active');
                if (item.dataset.district === districtName) {
                    item.classList.add('active');
                }
            });
        }

        // Update district list
        function updateDistrictList(data) {
            const districtList = document.getElementById('districtList');
            districtList.innerHTML = '';

            Object.entries(data.districts).forEach(([districtName, districtData]) => {
                const item = document.createElement('div');
                item.className = 'district-item';
                item.dataset.district = districtName;
                item.innerHTML = `
                    <strong>${districtName}</strong>
                    <div style="float: right; padding: 2px 8px; border-radius: 10px; 
                                background: ${districtData.overall_status === 'good' ? '#4caf50' : 
                                            districtData.overall_status === 'moderate' ? '#ff9800' : '#f44336'}; 
                                color: white; font-size: 0.8rem;">
                        ${districtData.overall_status.toUpperCase()}
                    </div>
                    <div style="clear: both; font-size: 0.9rem; color: #666;">
                        AQI: ${districtData.air_quality.aqi} | 
                        Water: ${districtData.water_quality.turbidity}NTU
                    </div>
                `;
                item.addEventListener('click', () => {
                    showDistrictDetails(districtName, districtData);
                    if (markers[districtName]) {
                        map.setView(markers[districtName].getLatLng(), 9);
                        markers[districtName].openPopup();
                    }
                });
                districtList.appendChild(item);
            });
        }

        // Update quick stats
        function updateQuickStats(data) {
            const quickStats = document.getElementById('quickStats');
            
            // Calculate averages
            const districts = Object.values(data.districts);
            const avgAQI = Math.round(districts.reduce((sum, d) => sum + d.air_quality.aqi, 0) / districts.length);
            const avgTurbidity = (districts.reduce((sum, d) => sum + d.water_quality.turbidity, 0) / districts.length).toFixed(1);
            const avgCO2 = Math.round(districts.reduce((sum, d) => sum + d.co2_emissions.level, 0) / districts.length);
            const poorCount = districts.filter(d => d.overall_status === 'poor').length;

            quickStats.innerHTML = `
                <div class="metric">
                    <div class="metric-label">Average AQI</div>
                    <div class="metric-value">${avgAQI}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Avg Turbidity</div>
                    <div class="metric-value">${avgTurbidity} NTU</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Avg CO2</div>
                    <div class="metric-value">${avgCO2} ppm</div>
                </div>
                <div class="metric ${poorCount > 0 ? 'status-poor' : 'status-good'}">
                    <div class="metric-label">Alert Districts</div>
                    <div class="metric-value">${poorCount}</div>
                </div>
            `;
        }

        // Initialize charts
        const airChart = new Chart(document.getElementById('airChart'), {
            type: 'line',
            data: { labels: [], datasets: [] },
            options: { responsive: true, maintainAspectRatio: false }
        });

        const waterChart = new Chart(document.getElementById('waterChart'), {
            type: 'line',
            data: { labels: [], datasets: [] },
            options: { responsive: true, maintainAspectRatio: false }
        });

        const co2Chart = new Chart(document.getElementById('co2Chart'), {
            type: 'line',
            data: { labels: [], datasets: [] },
            options: { responsive: true, maintainAspectRatio: false }
        });

        const energyChart = new Chart(document.getElementById('energyChart'), {
            type: 'line',
            data: { labels: [], datasets: [] },
            options: { responsive: true, maintainAspectRatio: false }
        });

        // Update charts
        function updateCharts(data) {
            const charts = data.charts;
            
            // Update air quality chart
            airChart.data = {
                labels: charts.air_quality.labels,
                datasets: [{
                    label: 'Air Quality Index',
                    data: charts.air_quality.values,
                    borderColor: '#4caf50',
                    backgroundColor: 'rgba(76, 175, 80, 0.1)',
                    tension: 0.4
                }]
            };
            airChart.update();

            // Update water quality chart
            waterChart.data = {
                labels: charts.water_quality.labels,
                datasets: [{
                    label: 'Water Turbidity',
                    data: charts.water_quality.values,
                    borderColor: '#2196f3',
                    backgroundColor: 'rgba(33, 150, 243, 0.1)',
                    tension: 0.4
                }]
            };
            waterChart.update();

            // Update CO2 chart
            co2Chart.data = {
                labels: charts.co2_emissions.labels,
                datasets: [{
                    label: 'CO2 Levels',
                    data: charts.co2_emissions.values,
                    borderColor: '#ff9800',
                    backgroundColor: 'rgba(255, 152, 0, 0.1)',
                    tension: 0.4
                }]
            };
            co2Chart.update();

            // Update energy chart
            energyChart.data = {
                labels: charts.energy.labels,
                datasets: [{
                    label: 'Renewable Energy %',
                    data: charts.energy.values,
                    borderColor: '#9c27b0',
                    backgroundColor: 'rgba(156, 39, 176, 0.1)',
                    tension: 0.4
                }]
            };
            energyChart.update();
        }

        // Update predictions
        function updatePredictions(data) {
            document.getElementById('airPrediction').textContent = data.predictions.air_quality.value;
            document.getElementById('airTrend').textContent = data.predictions.air_quality.trend;
            
            document.getElementById('waterPrediction').textContent = data.predictions.water_quality.value;
            document.getElementById('waterTrend').textContent = data.predictions.water_quality.trend;
            
            document.getElementById('co2Prediction').textContent = data.predictions.co2_emissions.value;
            document.getElementById('co2Trend').textContent = data.predictions.co2_emissions.trend;
            
            document.getElementById('energyPrediction').textContent = data.predictions.energy.value;
            document.getElementById('energyTrend').textContent = data.predictions.energy.trend;
        }

        // Fetch data from server
        async function fetchData() {
            try {
                const response = await fetch('/api/data');
                const data = await response.json();
                currentData = data;
                
                updateMap(data);
                updateDistrictList(data);
                updateQuickStats(data);
                updateCharts(data);
                updatePredictions(data);
                
                console.log('Data updated at:', new Date().toLocaleTimeString());
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }

        // Manual refresh
        function refreshData() {
            fetchData();
        }

        // Toggle auto refresh
        function toggleAutoRefresh() {
            autoRefresh = !autoRefresh;
            document.getElementById('refreshText').textContent = `Auto Refresh: ${autoRefresh ? 'ON' : 'OFF'}`;
            
            if (autoRefresh) {
                refreshInterval = setInterval(fetchData, 5000);
            } else {
                clearInterval(refreshInterval);
            }
        }

        // Toggle alerts
        function toggleAlerts() {
            alertsEnabled = !alertsEnabled;
            document.getElementById('alertsText').textContent = `Alerts: ${alertsEnabled ? 'ON' : 'OFF'}`;
            
            if (!alertsEnabled) {
                document.getElementById('alertBanner').classList.remove('show');
            } else if (currentData.districts) {
                // Re-check for alerts
                const poorCount = Object.values(currentData.districts).filter(d => d.overall_status === 'poor').length;
                if (poorCount > 0) {
                    document.getElementById('alertBanner').classList.add('show');
                }
            }
        }

        // Initialize application
        document.addEventListener('DOMContentLoaded', function() {
            initMap();
            fetchData();
            refreshInterval = setInterval(fetchData, 5000); // Refresh every 5 seconds
        });
    </script>
</body>
</html>
'''

# Environmental data generation functions
def generate_district_data(district_name, coordinates):
    """Generate environmental data for a specific district"""
    
    # Base values with some randomness but maintaining regional characteristics
    if district_name in ["Chennai", "Coimbatore", "Madurai"]:
        # Urban areas - typically worse air quality
        base_aqi = random.randint(60, 120)
        base_co2 = random.randint(400, 450)
    else:
        # Rural areas - typically better
        base_aqi = random.randint(30, 80)
        base_co2 = random.randint(380, 420)
    
    # Air quality data
    aqi = base_aqi + random.randint(-10, 10)
    pm25 = random.randint(15, 65)
    
    if aqi < 50:
        air_status = "good"
        air_status_class = "good"
    elif aqi < 100:
        air_status = "moderate"
        air_status_class = "moderate"
    else:
        air_status = "poor"
        air_status_class = "poor"
    
    # Water quality data
    turbidity = round(random.uniform(2.0, 9.0), 1)
    ph = round(random.uniform(6.5, 8.2), 1)
    
    if turbidity < 5.0:
        water_status = "good"
        water_status_class = "good"
    elif turbidity < 8.0:
        water_status = "moderate"
        water_status_class = "moderate"
    else:
        water_status = "poor"
        water_status_class = "poor"
    
    # CO2 emissions
    co2_level = base_co2 + random.randint(-10, 10)
    co2_change = f"+{random.randint(1, 5)} ppm"
    
    if co2_level < 400:
        co2_status = "good"
        co2_status_class = "good"
    elif co2_level < 420:
        co2_status = "moderate"
        co2_status_class = "moderate"
    else:
        co2_status = "poor"
        co2_status_class = "poor"
    
    # Energy data
    renewable = random.randint(25, 55)
    fossil = 100 - renewable
    
    if renewable > 45:
        energy_status = "good"
        energy_status_class = "good"
    elif renewable > 35:
        energy_status = "moderate"
        energy_status_class = "moderate"
    else:
        energy_status = "poor"
        energy_status_class = "poor"
    
    # Overall status (worst of all categories)
    statuses = [air_status, water_status, co2_status, energy_status]
    if "poor" in statuses:
        overall_status = "poor"
    elif "moderate" in statuses:
        overall_status = "moderate"
    else:
        overall_status = "good"
    
    return {
        "coordinates": coordinates,
        "air_quality": {
            "aqi": aqi,
            "pm25": pm25,
            "status": air_status,
            "status_class": air_status_class
        },
        "water_quality": {
            "turbidity": turbidity,
            "ph": ph,
            "status": water_status,
            "status_class": water_status_class
        },
        "co2_emissions": {
            "level": co2_level,
            "change": co2_change,
            "status": co2_status,
            "status_class": co2_status_class
        },
        "energy": {
            "resources": {
                "renewable": f"{renewable}%",
                "fossil": f"{fossil}%"
            },
            "status": energy_status,
            "status_class": energy_status_class
        },
        "overall_status": overall_status
    }

def generate_predictions():
    """Generate predictive analytics"""
    return {
        "air_quality": {
            "value": f"{random.randint(35, 110)} AQI",
            "trend": random.choice(["Improving", "Stable", "Slight Decline", "Rapid Improvement"])
        },
        "water_quality": {
            "value": f"{random.randint(3, 9)} NTU",
            "trend": random.choice(["Improving", "Stable", "Slight Decline"])
        },
        "co2_emissions": {
            "value": f"{random.randint(385, 445)} ppm",
            "trend": random.choice(["Increasing", "Stable", "Slight Decrease"])
        },
        "energy": {
            "value": f"{random.randint(30, 55)}% Renewable",
            "trend": random.choice(["Rapid Transition", "Steady Growth", "Slow Progress"])
        }
    }

def generate_chart_data():
    """Generate historical chart data"""
    months = []
    current_date = datetime.datetime.now()
    for i in range(12):
        month = current_date - datetime.timedelta(days=30*i)
        months.append(month.strftime("%b %Y"))
    months.reverse()
    
    def generate_trend_data(base, trend, volatility):
        data = [base]
        for i in range(11):
            change = trend + random.uniform(-volatility, volatility)
            new_value = max(data[-1] + change, 0)
            data.append(new_value)
        return [round(x, 1) for x in data]
    
    return {
        "air_quality": {
            "labels": months,
            "values": generate_trend_data(65, -0.3, 2)
        },
        "water_quality": {
            "labels": months,
            "values": generate_trend_data(6.0, -0.05, 0.3)
        },
        "co2_emissions": {
            "labels": months,
            "values": generate_trend_data(410, 0.5, 0.8)
        },
        "energy": {
            "labels": months,
            "values": generate_trend_data(35, 0.6, 0.7)
        }
    }

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/data')
def api_data():
    """API endpoint to get all environmental data"""
    districts_data = {}
    
    # Generate data for each district
    for district, coords in TAMIL_NADU_DISTRICTS.items():
        districts_data[district] = generate_district_data(district, coords)
    
    data = {
        "timestamp": datetime.datetime.now().isoformat(),
        "districts": districts_data,
        "predictions": generate_predictions(),
        "charts": generate_chart_data()
    }
    
    return jsonify(data)

@app.route('/api/alerts')
def api_alerts():
    """API endpoint to get current alerts"""
    districts_data = {}
    alerts = []
    
    for district, coords in TAMIL_NADU_DISTRICTS.items():
        district_data = generate_district_data(district, coords)
        districts_data[district] = district_data
        
        # Check for alerts
        if district_data["overall_status"] == "poor":
            alerts.append({
                "district": district,
                "severity": "high",
                "message": f"Poor environmental conditions in {district}",
                "parameters": [
                    f"Air Quality: {district_data['air_quality']['aqi']} AQI",
                    f"Water Turbidity: {district_data['water_quality']['turbidity']} NTU",
                    f"CO2 Levels: {district_data['co2_emissions']['level']} ppm"
                ]
            })
    
    return jsonify({
        "timestamp": datetime.datetime.now().isoformat(),
        "alerts": alerts,
        "total_alerts": len(alerts)
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
