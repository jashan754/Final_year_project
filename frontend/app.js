const API_BASE = 'http://localhost:8000/api';

let staticSimId = null;
let dynamicSimId = null;
let staticResults = null;
let dynamicResults = null;

let vehiclesChart = null;
let queueChart = null;
let greenTimeChart = null;

// Initialize charts
function initCharts() {
    const vehiclesCtx = document.getElementById('vehiclesChart').getContext('2d');
    const queueCtx = document.getElementById('queueChart').getContext('2d');
    const greenTimeCtx = document.getElementById('greenTimeChart').getContext('2d');

    vehiclesChart = new Chart(vehiclesCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Static',
                data: [],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4
            }, {
                label: 'Dynamic',
                data: [],
                borderColor: '#48bb78',
                backgroundColor: 'rgba(72, 187, 120, 0.1)',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: {
                        color: 'rgba(255, 255, 255, 0.7)'
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                },
                y: {
                    beginAtZero: true,
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                }
            }
        }
    });

    queueChart = new Chart(queueCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Static Queue',
                data: [],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4
            }, {
                label: 'Dynamic Queue',
                data: [],
                borderColor: '#48bb78',
                backgroundColor: 'rgba(72, 187, 120, 0.1)',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: {
                        color: 'rgba(255, 255, 255, 0.7)'
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                },
                y: {
                    beginAtZero: true,
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                }
            }
        }
    });

    greenTimeChart = new Chart(greenTimeCtx, {
        type: 'bar',
        data: {
            labels: ['Signal 1', 'Signal 2', 'Signal 3', 'Signal 4'],
            datasets: [{
                label: 'Static Avg Green Time',
                data: [0, 0, 0, 0],
                backgroundColor: 'rgba(102, 126, 234, 0.6)'
            }, {
                label: 'Dynamic Avg Green Time',
                data: [0, 0, 0, 0],
                backgroundColor: 'rgba(72, 187, 120, 0.6)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: {
                        color: 'rgba(255, 255, 255, 0.7)'
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                },
                y: {
                    beginAtZero: true,
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                }
            }
        }
    });
}

// Start simulation
async function startSimulation(type) {
    const simTime = parseInt(document.getElementById('simTime').value);
    
    try {
        const response = await fetch(`${API_BASE}/start-simulation`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                type: type,
                simTime: simTime
            })
        });

        const data = await response.json();
        
        if (type === 'static') {
            staticSimId = data.simId;
            updateStatus('static', 'Running...', 0);
        } else {
            dynamicSimId = data.simId;
            updateStatus('dynamic', 'Running...', 0);
        }

        // Start polling for updates
        pollSimulationStatus(type, data.simId, simTime);
    } catch (error) {
        console.error('Error starting simulation:', error);
        alert('Failed to start simulation. Make sure the backend server is running.');
    }
}

// Poll simulation status
async function pollSimulationStatus(type, simId, totalTime) {
    const interval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE}/simulation-status/${simId}`);
            const data = await response.json();

            if (data.status === 'completed') {
                clearInterval(interval);
                updateStatus(type, 'Completed', 100);
                updateTimeDisplay(type, totalTime, totalTime);
                
                // Get final results
                const resultsResponse = await fetch(`${API_BASE}/simulation-results/${simId}`);
                const results = await resultsResponse.json();
                
                if (type === 'static') {
                    staticResults = results;
                    updateMetrics('static', results.finalMetrics);
                } else {
                    dynamicResults = results;
                    updateMetrics('dynamic', results.finalMetrics);
                }

                // Update charts
                updateCharts();

                // Enable compare button if both are done
                if (staticResults && dynamicResults) {
                    document.getElementById('compareBtn').disabled = false;
                }
            } else {
                const progress = (data.metrics.timeElapsed / totalTime) * 100;
                updateStatus(type, `Running...`, progress);
                updateTimeDisplay(type, data.metrics.timeElapsed, totalTime);
                
                // Update real-time metrics
                if (type === 'static') {
                    updateRealtimeMetrics('static', data.metrics);
                } else {
                    updateRealtimeMetrics('dynamic', data.metrics);
                }
            }
        } catch (error) {
            console.error('Error polling simulation:', error);
            clearInterval(interval);
        }
    }, 1000);
}

// Update time display
function updateTimeDisplay(type, elapsed, total) {
    const timeElement = document.getElementById(`${type}Time`);
    if (timeElement) {
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        timeElement.textContent = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')} / ${Math.floor(total / 60)}:${String(total % 60).padStart(2, '0')}`;
    }
}

// Update status display
function updateStatus(type, text, progress) {
    const statusText = document.getElementById(`${type}StatusText`);
    const progressBar = document.getElementById(`${type}Progress`);
    
    if (statusText) {
        statusText.textContent = text;
        if (text === 'Completed') {
            statusText.style.color = '#48bb78';
        } else if (text === 'Not Started') {
            statusText.style.color = 'rgba(255, 255, 255, 0.5)';
        } else {
            statusText.style.color = 'rgba(255, 255, 255, 0.9)';
        }
    }
    if (progressBar) progressBar.style.width = `${progress}%`;
}

// Update metrics display
function updateMetrics(type, metrics) {
    if (type === 'static') {
        document.getElementById('staticVehicles').textContent = metrics.totalVehicles || '-';
        document.getElementById('staticWaitTime').textContent = metrics.averageWaitingTime || '-';
        document.getElementById('staticThroughput').textContent = metrics.throughput || '-';
        document.getElementById('staticQueue').textContent = metrics.maxQueueLength || '-';
    } else {
        document.getElementById('dynamicVehicles').textContent = metrics.totalVehicles || '-';
        document.getElementById('dynamicWaitTime').textContent = metrics.averageWaitingTime || '-';
        document.getElementById('dynamicThroughput').textContent = metrics.throughput || '-';
        document.getElementById('dynamicQueue').textContent = metrics.maxQueueLength || '-';
    }
}

// Update real-time metrics
function updateRealtimeMetrics(type, metrics) {
    // Update charts with real-time data
    if (vehiclesChart && queueChart) {
        const timeLabel = `T${metrics.timeElapsed}`;
        
        if (type === 'static') {
            // Add to static dataset
            if (vehiclesChart.data.labels.length > 50) {
                vehiclesChart.data.labels.shift();
                vehiclesChart.data.datasets[0].data.shift();
            }
            vehiclesChart.data.labels.push(timeLabel);
            vehiclesChart.data.datasets[0].data.push(metrics.totalVehiclesCrossed);
            
            if (queueChart.data.labels.length > 50) {
                queueChart.data.labels.shift();
                queueChart.data.datasets[0].data.shift();
            }
            queueChart.data.labels.push(timeLabel);
            queueChart.data.datasets[0].data.push(metrics.queueLength);
        } else {
            // Add to dynamic dataset
            if (vehiclesChart.data.labels.length > 50) {
                vehiclesChart.data.labels.shift();
                vehiclesChart.data.datasets[1].data.shift();
            }
            vehiclesChart.data.labels.push(timeLabel);
            vehiclesChart.data.datasets[1].data.push(metrics.totalVehiclesCrossed);
            
            if (queueChart.data.labels.length > 50) {
                queueChart.data.labels.shift();
                queueChart.data.datasets[1].data.shift();
            }
            queueChart.data.labels.push(timeLabel);
            queueChart.data.datasets[1].data.push(metrics.queueLength);
        }
        
        vehiclesChart.update('none');
        queueChart.update('none');
    }
}

// Update charts with final results
function updateCharts() {
    if (staticResults && dynamicResults) {
        // Update green time chart
        const staticAvgGreen = staticResults.finalMetrics.averageGreenTime || 20;
        const dynamicAvgGreen = dynamicResults.finalMetrics.averageGreenTime || 20;
        
        greenTimeChart.data.datasets[0].data = [staticAvgGreen, staticAvgGreen, staticAvgGreen, staticAvgGreen];
        greenTimeChart.data.datasets[1].data = [dynamicAvgGreen, dynamicAvgGreen, dynamicAvgGreen, dynamicAvgGreen];
        greenTimeChart.update();
    }
}

// Compare simulations
async function compareSimulations() {
    if (!staticSimId || !dynamicSimId) {
        alert('Please run both simulations first');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/compare-simulations`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                staticSimId: staticSimId,
                dynamicSimId: dynamicSimId
            })
        });

        const comparison = await response.json();
        displayComparison(comparison);
    } catch (error) {
        console.error('Error comparing simulations:', error);
        alert('Failed to compare simulations');
    }
}

// Display comparison results
function displayComparison(comparison) {
    document.getElementById('comparisonSection').style.display = 'block';
    
    // Vehicles comparison
    const maxVehicles = Math.max(comparison.totalVehicles.static, comparison.totalVehicles.dynamic);
    document.getElementById('staticVehiclesBar').style.width = `${(comparison.totalVehicles.static / maxVehicles) * 100}%`;
    document.getElementById('staticVehiclesBar').textContent = comparison.totalVehicles.static;
    document.getElementById('dynamicVehiclesBar').style.width = `${(comparison.totalVehicles.dynamic / maxVehicles) * 100}%`;
    document.getElementById('dynamicVehiclesBar').textContent = comparison.totalVehicles.dynamic;
    document.getElementById('vehiclesImprovement').textContent = 
        `Improvement: ${comparison.totalVehicles.improvement.toFixed(1)}%`;
    document.getElementById('vehiclesImprovement').className = 
        `improvement-text ${comparison.totalVehicles.improvement >= 0 ? 'positive' : 'negative'}`;
    
    // Waiting time comparison
    const maxWait = Math.max(comparison.averageWaitingTime.static, comparison.averageWaitingTime.dynamic);
    document.getElementById('staticWaitBar').style.width = `${(comparison.averageWaitingTime.static / maxWait) * 100}%`;
    document.getElementById('staticWaitBar').textContent = comparison.averageWaitingTime.static.toFixed(1) + 's';
    document.getElementById('dynamicWaitBar').style.width = `${(comparison.averageWaitingTime.dynamic / maxWait) * 100}%`;
    document.getElementById('dynamicWaitBar').textContent = comparison.averageWaitingTime.dynamic.toFixed(1) + 's';
    document.getElementById('waitImprovement').textContent = 
        `Reduction: ${comparison.averageWaitingTime.reduction.toFixed(1)}%`;
    document.getElementById('waitImprovement').className = 
        `improvement-text ${comparison.averageWaitingTime.reduction >= 0 ? 'positive' : 'negative'}`;
    
    // Throughput comparison
    const maxThroughput = Math.max(comparison.throughput.static, comparison.throughput.dynamic);
    document.getElementById('staticThroughputBar').style.width = `${(comparison.throughput.static / maxThroughput) * 100}%`;
    document.getElementById('staticThroughputBar').textContent = comparison.throughput.static.toFixed(2);
    document.getElementById('dynamicThroughputBar').style.width = `${(comparison.throughput.dynamic / maxThroughput) * 100}%`;
    document.getElementById('dynamicThroughputBar').textContent = comparison.throughput.dynamic.toFixed(2);
    document.getElementById('throughputImprovement').textContent = 
        `Improvement: ${comparison.throughput.improvement.toFixed(1)}%`;
    document.getElementById('throughputImprovement').className = 
        `improvement-text ${comparison.throughput.improvement >= 0 ? 'positive' : 'negative'}`;
    
    // Queue comparison
    const maxQueue = Math.max(comparison.maxQueueLength.static, comparison.maxQueueLength.dynamic);
    document.getElementById('staticQueueBar').style.width = `${(comparison.maxQueueLength.static / maxQueue) * 100}%`;
    document.getElementById('staticQueueBar').textContent = comparison.maxQueueLength.static;
    document.getElementById('dynamicQueueBar').style.width = `${(comparison.maxQueueLength.dynamic / maxQueue) * 100}%`;
    document.getElementById('dynamicQueueBar').textContent = comparison.maxQueueLength.dynamic;
    document.getElementById('queueImprovement').textContent = 
        `Reduction: ${comparison.maxQueueLength.reduction.toFixed(1)}%`;
    document.getElementById('queueImprovement').className = 
        `improvement-text ${comparison.maxQueueLength.reduction >= 0 ? 'positive' : 'negative'}`;
}

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
    // Only initialize charts if we're on the dashboard page
    const vehiclesChartEl = document.getElementById('vehiclesChart');
    if (vehiclesChartEl) {
        initCharts();
    }
    
    const startStaticBtn = document.getElementById('startStatic');
    const startDynamicBtn = document.getElementById('startDynamic');
    const compareBtn = document.getElementById('compareBtn');
    
    if (startStaticBtn) {
        startStaticBtn.addEventListener('click', () => {
            startSimulation('static');
        });
    }
    
    if (startDynamicBtn) {
        startDynamicBtn.addEventListener('click', () => {
            startSimulation('dynamic');
        });
    }
    
    if (compareBtn) {
        compareBtn.addEventListener('click', () => {
            compareSimulations();
        });
    }
});

