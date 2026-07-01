window.renderDashboard = async function(container) {
  const wrapper = document.createElement('div');
  wrapper.className = 'grid gap-6';

  // 1. Customer Selector Container
  const selectorContainer = document.createElement('div');
  wrapper.appendChild(selectorContainer);

  // 1b. Agent Result Container (inline, hidden until agent runs)
  const agentResultContainer = document.createElement('div');
  agentResultContainer.id = 'agent-result-panel';
  wrapper.appendChild(agentResultContainer);

  // 2. KPI Cards Container
  const kpiContainer = document.createElement('div');
  kpiContainer.className = 'grid grid-cols-4 gap-4';
  wrapper.appendChild(kpiContainer);

  // 3. Charts Row Container
  const chartsRow = document.createElement('div');
  chartsRow.className = 'grid grid-cols-2 gap-4';
  wrapper.appendChild(chartsRow);

  // 4. Bar Chart Container
  const barChartContainer = document.createElement('div');
  barChartContainer.className = 'glass-card';
  wrapper.appendChild(barChartContainer);

  // Render Functions
  const renderSelector = () => {
    selectorContainer.innerHTML = '';

    // Customer dropdown row
    const dropdownRow = document.createElement('div');
    dropdownRow.style.display = 'flex';
    dropdownRow.style.alignItems = 'center';
    dropdownRow.style.gap = '12px';
    selectorContainer.appendChild(dropdownRow);

    const dropdownWrapper = document.createElement('div');
    dropdownWrapper.style.flex = '1';
    dropdownRow.appendChild(dropdownWrapper);
    utils.renderCustomerDropdown(dropdownWrapper, renderDashboardData);

    // Run FinLife Agent button
    const runBtn = document.createElement('button');
    runBtn.id = 'btn-run-agent';
    runBtn.innerHTML = '<i data-lucide="zap" style="width:16px;height:16px;"></i> Run FinLife Agent';
    runBtn.style.cssText = [
      'display:flex', 'align-items:center', 'gap:8px',
      'background:linear-gradient(135deg,#2563EB,#7c3aed)',
      'color:white', 'padding:12px 20px', 'border-radius:12px',
      'font-weight:700', 'font-size:14px', 'cursor:pointer',
      'border:none', 'box-shadow:0 4px 14px rgba(37,99,235,0.4)',
      'transition:all 0.2s', 'white-space:nowrap',
    ].join(';');
    runBtn.onmouseenter = () => runBtn.style.opacity = '0.85';
    runBtn.onmouseleave = () => runBtn.style.opacity = '1';
    dropdownRow.appendChild(runBtn);
    lucide.createIcons({ root: dropdownRow });

    runBtn.onclick = async () => {
      const custId = window.appState.selectedCustomerId;
      if (!custId) { alert('Please select a customer first.'); return; }

      runBtn.disabled = true;
      runBtn.innerHTML = '<i data-lucide="loader" style="width:16px;height:16px;animation:spin 1s linear infinite;"></i> Running...';
      lucide.createIcons({ root: runBtn });
      agentResultContainer.innerHTML = '';

      try {
        const result = await api.runAgent(custId);

        // Persist to appState
        window.appState.lastAgentResult = window.appState.lastAgentResult || {};
        window.appState.lastAgentResult[custId] = result;
        const primaryRec = result.recommendations && result.recommendations[0];
        const primaryMsg = primaryRec && primaryRec.message;
        window.appState.lastAgentMessage = window.appState.lastAgentMessage || {};
        window.appState.lastAgentMessage[custId] = primaryMsg || null;

        // Render result panel
        const primaryEvent = result.events && result.events[0];
        const eventName = primaryEvent ? primaryEvent.event : 'No event detected';
        const confidence = primaryEvent ? (primaryEvent.confidence * 100).toFixed(0) : '0';
        const product = primaryRec ? primaryRec.product_name : 'No product';
        const message = primaryMsg || 'Analysis complete.';
        const confidenceColor = primaryEvent && primaryEvent.confidence >= 0.8
          ? 'var(--success)' : 'var(--warning)';

        agentResultContainer.innerHTML = `
          <div class="glass-card" style="border-left:4px solid var(--accent);animation:fadeIn 0.4s ease;">
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:16px;">
              <div style="width:36px;height:36px;border-radius:10px;background:var(--accent-light);color:var(--accent);display:flex;align-items:center;justify-content:center;">
                <i data-lucide="sparkles" style="width:18px;height:18px;"></i>
              </div>
              <div>
                <p style="font-size:10px;font-weight:700;color:var(--text-muted);text-transform:uppercase;letter-spacing:1px;">FinLife Agent Result</p>
                <h4 style="font-size:16px;font-weight:700;color:var(--text-main);">${eventName}</h4>
              </div>
              <span style="margin-left:auto;font-size:12px;font-weight:700;padding:4px 12px;border-radius:8px;background:${confidenceColor}20;color:${confidenceColor};">
                ${confidence}% confidence
              </span>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px;">
              <div style="background:var(--bg-color);border:1px solid var(--border-color);border-radius:10px;padding:12px;">
                <p style="font-size:10px;font-weight:700;color:var(--text-muted);text-transform:uppercase;margin-bottom:6px;">Recommended Product</p>
                <p style="font-size:14px;font-weight:700;color:var(--accent);">${product}</p>
              </div>
              <div style="background:var(--bg-color);border:1px solid var(--border-color);border-radius:10px;padding:12px;">
                <p style="font-size:10px;font-weight:700;color:var(--text-muted);text-transform:uppercase;margin-bottom:6px;">Priority</p>
                <p style="font-size:14px;font-weight:700;color:var(--warning);">${primaryRec ? primaryRec.priority.toUpperCase() : 'N/A'}</p>
              </div>
            </div>
            <div style="background:var(--warning-bg);border:1px solid #fef3c7;border-radius:10px;padding:14px;">
              <p style="font-size:10px;font-weight:700;color:var(--warning);text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px;">Proactive Message</p>
              <p style="font-size:13px;font-style:italic;color:var(--text-main);line-height:1.6;">${message}</p>
            </div>
          </div>
          <style>@keyframes fadeIn{from{opacity:0;transform:translateY(-8px)}to{opacity:1;transform:translateY(0)}}</style>
        `;
        lucide.createIcons({ root: agentResultContainer });

        // Refresh KPIs after agent run
        await renderDashboardData();
      } catch (err) {
        console.error('Agent run error:', err);
        agentResultContainer.innerHTML = '<div style="color:red;padding:12px;">Agent run failed. Check console for details.</div>';
      } finally {
        runBtn.disabled = false;
        runBtn.innerHTML = '<i data-lucide="zap" style="width:16px;height:16px;"></i> Run FinLife Agent';
        lucide.createIcons({ root: runBtn });
      }
    };
  };

  const renderDashboardData = async () => {
    renderSelector();
    
    // Clear containers
    kpiContainer.innerHTML = '<div style="padding:20px; grid-column: span 4; text-align:center;">Loading KPI...</div>';
    chartsRow.innerHTML = '';
    barChartContainer.innerHTML = '';
    
    try {
      const customerId = window.appState.selectedCustomerId;
      const [kpis, monthly, categories] = await Promise.all([
        api.getDashboardKPIs(),
        api.getMonthlySpending(customerId),
        api.getCategorySpending(customerId)
      ]);

      // Render KPIs
      kpiContainer.innerHTML = `
        ${createKPICard('TOTAL CUSTOMERS', kpis.total_customers, 'users', 'var(--accent)', 'var(--accent-light)')}
        ${createKPICard('EVENTS DETECTED', kpis.events_detected, 'activity', 'var(--purple)', 'var(--purple-bg)')}
        ${createKPICard('RECOMMENDATIONS', kpis.recommendations_sent, 'gift', 'var(--success)', 'var(--success-bg)')}
        ${createKPICard('ENGAGEMENT RATE', kpis.engagement_rate + '%', 'trending-up', 'var(--warning)', 'var(--warning-bg)')}
      `;
      lucide.createIcons({ root: kpiContainer });

      // Render Charts
      const trendCard = document.createElement('div');
      trendCard.className = 'glass-card';
      trendCard.innerHTML = `<h3 style="font-size: 14px; font-weight: 700; margin-bottom: 16px;">Monthly Spending Trend</h3><div style="position: relative; height: 240px; width: 100%;"><canvas id="trendChart"></canvas></div>`;
      
      const categoryCard = document.createElement('div');
      categoryCard.className = 'glass-card';
      categoryCard.innerHTML = `<h3 style="font-size: 14px; font-weight: 700; margin-bottom: 16px;">Category Expenses</h3><div style="position: relative; height: 240px; width: 100%;"><canvas id="categoryChart"></canvas></div>`;
      
      chartsRow.appendChild(trendCard);
      chartsRow.appendChild(categoryCard);

      barChartContainer.innerHTML = `<h3 style="font-size: 14px; font-weight: 700; margin-bottom: 16px;">Income vs Expense</h3><div style="position: relative; height: 240px; width: 100%;"><canvas id="barChart"></canvas></div>`;

      // Draw Charts using Chart.js
      drawTrendChart(document.getElementById('trendChart'), monthly);
      drawCategoryChart(document.getElementById('categoryChart'), categories);
      drawBarChart(document.getElementById('barChart'), monthly);

    } catch (err) {
      console.error(err);
      kpiContainer.innerHTML = '<div style="color:red; grid-column: span 4;">Error loading dashboard data</div>';
    }
  };

  container.appendChild(wrapper);
  renderDashboardData();
};

function createKPICard(title, value, iconName, color, bg) {
  return `
    <div class="glass-card" style="position: relative; overflow: hidden;">
      <div style="display: flex; justify-content: space-between; margin-bottom: 16px;">
        <div>
          <p style="font-size: 10px; font-weight: 700; color: var(--text-muted); text-transform: uppercase; letter-spacing: 1px;">${title}</p>
          <h3 style="font-size: 28px; font-weight: 700; margin-top: 4px;">${value}</h3>
        </div>
        <div style="width: 40px; height: 40px; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: ${bg}; color: ${color};">
          <i data-lucide="${iconName}"></i>
        </div>
      </div>
      <div style="display: flex; align-items: center; gap: 6px;">
        <span style="font-size: 11px; font-weight: 600; color: var(--success); background: var(--success-bg); padding: 2px 6px; border-radius: 4px;">+12%</span>
        <span style="font-size: 11px; color: var(--text-light);">vs last month</span>
      </div>
    </div>
  `;
}

// Chart Renderers
function drawTrendChart(ctx, data) {
  const labels = data.map(d => d.month.substring(5));
  const values = data.map(d => d.expense);
  
  new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Expense',
        data: values,
        borderColor: '#2563EB',
        backgroundColor: 'rgba(37, 99, 235, 0.1)',
        borderWidth: 2,
        fill: true,
        tension: 0.4
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, grid: { borderDash: [4, 4] } },
        x: { grid: { display: false } }
      }
    }
  });
}

function drawCategoryChart(ctx, data) {
  const labels = data.map(d => d.category);
  const values = data.map(d => d.total);
  const colors = ['#2563EB', '#0ea5e9', '#0d9488', '#059669', '#d97706', '#dc2626', '#7c3aed', '#db2777'];
  
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: colors,
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '70%',
      plugins: {
        legend: { position: 'right', labels: { usePointStyle: true, boxWidth: 8, font: { size: 11 } } }
      }
    }
  });
}

function drawBarChart(ctx, data) {
  const labels = data.map(d => d.month.substring(5));
  const income = data.map(d => d.income);
  const expense = data.map(d => d.expense);
  
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        { label: 'Income', data: income, backgroundColor: '#059669', borderRadius: 4 },
        { label: 'Expense', data: expense, backgroundColor: '#2563EB', borderRadius: 4 }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 8 } } },
      scales: {
        y: { beginAtZero: true, grid: { borderDash: [4, 4] } },
        x: { grid: { display: false } }
      }
    }
  });
}
