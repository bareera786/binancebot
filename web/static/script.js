// Update dashboard every 5 seconds
setInterval(updateDashboard, 5000);
updateDashboard();

function updateDashboard() {
    fetchStatus();
    fetchPerformance();
    fetchTrainingStatus();
    fetchPositions();
}

function fetchStatus() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error fetching status:', data.error);
                return;
            }
            
            const statusIndicator = document.querySelector('.status-indicator');
            const statusText = document.querySelector('.status-text');
            
            if (data.running) {
                statusIndicator.className = 'status-indicator running';
                statusText.textContent = 'Running';
            } else {
                statusIndicator.className = 'status-indicator stopped';
                statusText.textContent = 'Stopped';
            }
        })
        .catch(error => console.error('Error fetching status:', error));
}

function fetchPerformance() {
    fetch('/api/performance')
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error fetching performance:', data.error);
                return;
            }
            
            // Update performance metrics
            document.getElementById('total-profit').textContent = 
                (data.total_profit_pct * 100).toFixed(2) + '%';
            document.getElementById('win-rate').textContent = 
                (data.win_rate * 100).toFixed(2) + '%';
            document.getElementById('total-trades').textContent = data.total_trades;
            document.getElementById('sharpe-ratio').textContent = data.sharpe_ratio.toFixed(2);
            document.getElementById('max-drawdown').textContent = data.max_drawdown.toFixed(2) + '%';
            document.getElementById('volatility').textContent = (data.volatility * 100).toFixed(2) + '%';
        })
        .catch(error => console.error('Error fetching performance:', error));
}

function fetchTrainingStatus() {
    fetch('/api/training')
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error fetching training status:', data.error);
                return;
            }
            
            // Update training status
            document.getElementById('model-type').textContent = data.model_type || 'None';
            document.getElementById('training-samples').textContent = data.training_samples || 0;
            document.getElementById('model-accuracy').textContent = 
                data.accuracy ? (data.accuracy * 100).toFixed(2) + '%' : 'N/A';
            document.getElementById('last-training').textContent = 
                data.last_training_time ? new Date(data.last_training_time).toLocaleString() : 'Never';
        })
        .catch(error => console.error('Error fetching training status:', error));
}

function fetchPositions() {
    fetch('/api/positions')
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error fetching positions:', data.error);
                return;
            }
            
            // Update active positions
            const positionsList = document.getElementById('positions-list');
            if (data.active.length === 0) {
                positionsList.innerHTML = '<p class="text-muted">No active positions</p>';
            } else {
                let html = '<table class="table table-sm"><thead><tr><th>Symbol</th><th>Direction</th><th>Entry</th><th>Current</th><th>Profit</th></tr></thead><tbody>';
                data.active.forEach(position => {
                    const profitClass = position.profit_pct >= 0 ? 'text-success' : 'text-danger';
                    html += `<tr>
                        <td>${position.symbol}</td>
                        <td>${position.direction}</td>
                        <td>${position.entry_price.toFixed(4)}</td>
                        <td>${position.current_price.toFixed(4)}</td>
                        <td class="${profitClass}">${(position.profit_pct * 100).toFixed(2)}%</td>
                    </tr>`;
                });
                html += '</tbody></table>';
                positionsList.innerHTML = html;
            }
            
            // Update trading history
            const tradingHistory = document.getElementById('trading-history');
            if (data.closed.length === 0) {
                tradingHistory.innerHTML = '<p class="text-muted">No trading history</p>';
            } else {
                let html = '<table class="table table-sm"><thead><tr><th>Symbol</th><th>Direction</th><th>Entry</th><th>Exit</th><th>Profit</th><th>Duration</th></tr></thead><tbody>';
                data.closed.forEach(position => {
                    const profitClass = position.profit_pct >= 0 ? 'text-success' : 'text-danger';
                    html += `<tr>
                        <td>${position.symbol}</td>
                        <td>${position.direction}</td>
                        <td>${position.entry_price.toFixed(4)}</td>
                        <td>${position.exit_price.toFixed(4)}</td>
                        <td class="${profitClass}">${(position.profit_pct * 100).toFixed(2)}%</td>
                        <td>${position.duration}</td>
                    </tr>`;
                });
                html += '</tbody></table>';
                tradingHistory.innerHTML = html;
            }
        })
        .catch(error => console.error('Error fetching positions:', error));
}

function startBot() {
    fetch('/api/start', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error starting bot: ' + data.error);
            } else {
                alert('Bot started successfully');
                updateDashboard();
            }
        })
        .catch(error => {
            console.error('Error starting bot:', error);
            alert('Error starting bot');
        });
}

function stopBot() {
    fetch('/api/stop', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error stopping bot: ' + data.error);
            } else {
                alert('Bot stopping');
                updateDashboard();
            }
        })
        .catch(error => {
            console.error('Error stopping bot:', error);
            alert('Error stopping bot');
        });
}

function retrainModel() {
    fetch('/api/retrain', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error starting training: ' + data.error);
            } else {
                alert('Training started successfully');
            }
        })
        .catch(error => {
            console.error('Error starting training:', error);
            alert('Error starting training');
        });
}