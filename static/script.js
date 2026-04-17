document.addEventListener('DOMContentLoaded', function() {
    if (typeof chartData === 'undefined') return;

    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';
    Chart.defaults.font.family = "'Inter', sans-serif";

    // Format utility
    const rupeeFormatter = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 });

    // 1. Expense Pie Chart
    const ctxExpense = document.getElementById('expenseChart');
    if (ctxExpense) {
        new Chart(ctxExpense, {
            type: 'doughnut',
            data: {
                labels: Object.keys(chartData.categories),
                datasets: [{
                    data: Object.values(chartData.categories),
                    backgroundColor: ['#0ea5e9', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981', '#ef4444', '#64748b'],
                    borderWidth: 0,
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '65%',
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    // 2. Bar Chart
    const ctxMain = document.getElementById('mainChart');
    if (ctxMain) {
        new Chart(ctxMain, {
            type: 'bar',
            data: {
                labels: ['Financial Overview'],
                datasets: [
                    { label: 'Income', data: [chartData.income], backgroundColor: '#10b981', borderRadius: 4 },
                    { label: 'Expense', data: [chartData.expense], backgroundColor: '#ef4444', borderRadius: 4 },
                    { label: 'AI Savings', data: [chartData.predicted], backgroundColor: '#8b5cf6', borderRadius: 4 }
                ]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } }
                }
            }
        });
    }

    // 3. Line Chart (Future Growth)
    const ctxGrowth = document.getElementById('growthChart');
    if (ctxGrowth && chartData.investment.monthly > 0) {
        
        const labels = ['Year 1', 'Year 3', 'Year 5', 'Year 7', 'Year 10'];
        
        // Simulating the curve for graph purely for visual representation
        const simulateFV = (years) => {
            let p = chartData.investment.monthly;
            let r = 0.12 / 12;
            let n = years * 12;
            return p * (((Math.pow(1 + r, n) - 1)) / r) * (1 + r);
        }

        const dataPoints = [
            simulateFV(1), simulateFV(3), simulateFV(5), simulateFV(7), simulateFV(10)
        ];

        new Chart(ctxGrowth, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Wealth Projection (₹)',
                    data: dataPoints,
                    borderColor: '#0ea5e9',
                    backgroundColor: 'rgba(14, 165, 233, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return rupeeFormatter.format(value).replace('.00', '');
                            }
                        }
                    }
                }
            }
        });
    } else if (ctxGrowth) {
        ctxGrowth.parentElement.innerHTML = "<p style='color:#94a3b8;text-align:center;margin-top:20%'>No sufficient savings for projection.</p>";
    }
});
