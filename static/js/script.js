document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyzeBtn');
    const userQuestion = document.getElementById('userQuestion');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const resultsSection = document.getElementById('resultsSection');
    const errorMsg = document.getElementById('errorMsg');
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const suggestionsContainer = document.getElementById('suggestionsContainer');
    const downloadCsvBtn = document.getElementById('downloadCsvBtn');

    let currentData = null;

    // Tab Switching
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.getAttribute('data-tab');
            
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(tabId).classList.add('active');
            
            // Re-render chart if switching to insights tab to fix sizing
            if (tabId === 'insightsTab' && currentData && currentData.chart) {
                const chartData = JSON.parse(currentData.chart);
                Plotly.newPlot('chartContainer', chartData.data, chartData.layout, {responsive: true});
            }
        });
    });

    // Analysis Execution
    analyzeBtn.addEventListener('click', runAnalysis);
    
    // Press Enter to analyze (Shift+Enter for new line)
    userQuestion.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            runAnalysis();
        }
    });

    async function runAnalysis() {
        const question = userQuestion.value.trim();
        if (!question) return;

        // Reset UI
        errorMsg.style.display = 'none';
        loadingSpinner.style.display = 'block';
        analyzeBtn.disabled = true;
        resultsSection.style.display = 'none';

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to analyze data');
            }

            currentData = data;
            displayResults(data);
            resultsSection.style.display = 'block';
            
            // Auto-scroll to results
            resultsSection.scrollIntoView({ behavior: 'smooth' });

        } catch (err) {
            errorMsg.textContent = err.message;
            errorMsg.style.display = 'block';
        } finally {
            loadingSpinner.style.display = 'none';
            analyzeBtn.disabled = false;
        }
    }

    function displayResults(data) {
        // 1. Insights & Visualization
        document.getElementById('insightsContent').innerHTML = marked.parse(data.insights);
        
        if (data.chart) {
            const chartData = JSON.parse(data.chart);
            Plotly.newPlot('chartContainer', chartData.data, chartData.layout, {responsive: true});
        } else {
            document.getElementById('chartContainer').innerHTML = '<div style="display:flex; align-items:center; justify-content:center; height:100%; color:var(--text-secondary);">No visualization applicable for this data.</div>';
        }

        // 2. Data Table
        renderTable(data.table_data);

        // 3. SQL Query
        document.getElementById('sqlContent').textContent = data.sql;

        // 4. Suggestions
        renderSuggestions(data.suggestions);
    }

    function renderTable(tableData) {
        const headerRow = document.getElementById('tableHeader');
        const tableBody = document.getElementById('tableBody');
        
        headerRow.innerHTML = '';
        tableBody.innerHTML = '';

        if (!tableData || tableData.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="100%" style="text-align:center;">No data found</td></tr>';
            return;
        }

        // Headers
        const cols = Object.keys(tableData[0]);
        cols.forEach(col => {
            const th = document.createElement('th');
            th.textContent = col.replace(/_/g, ' ').toUpperCase();
            
            // Align header based on first row data type
            const firstVal = tableData[0][col];
            if (typeof firstVal === 'number') {
                th.className = 'text-right';
            }
            
            headerRow.appendChild(th);
        });

        // Rows
        tableData.forEach(row => {
            const tr = document.createElement('tr');
            cols.forEach(col => {
                const td = document.createElement('td');
                const val = row[col];
                td.textContent = val;
                
                // Smart alignment
                if (typeof val === 'number') {
                    td.className = 'text-right';
                    // Format currency-like numbers
                    const currencyKeywords = ['amount', 'price', 'revenue', 'sales', 'margin', 'total'];
                    if (currencyKeywords.some(key => col.toLowerCase().includes(key))) {
                        td.textContent = '₹' + val.toLocaleString('en-IN', {
                            maximumFractionDigits: 0
                        });
                    }
                }
                
                tr.appendChild(td);
            });
            tableBody.appendChild(tr);
        });
    }

    function renderSuggestions(suggestions) {
        suggestionsContainer.innerHTML = '';
        if (suggestions) {
            suggestions.forEach(text => {
                const chip = document.createElement('div');
                chip.className = 'suggestion-chip';
                chip.textContent = text;
                chip.onclick = () => {
                    userQuestion.value = text;
                    runAnalysis();
                };
                suggestionsContainer.appendChild(chip);
            });
        }
    }

    // CSV Download
    downloadCsvBtn.addEventListener('click', async () => {
        if (!currentData || !currentData.table_data) return;

        try {
            const response = await fetch('/download/csv', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ data: currentData.table_data })
            });

            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'query_results.csv';
                document.body.appendChild(a);
                a.click();
                a.remove();
            }
        } catch (err) {
            console.error('Download failed:', err);
        }
    });
});
