window.renderCustomers = async function(container) {
  const wrapper = document.createElement('div');
  wrapper.className = 'grid gap-6';

  const customerId = window.appState.selectedCustomerId;

  try {
    const [customer, transactions, events, recs] = await Promise.all([
      api.getCustomer(customerId),
      api.getTransactions(customerId, 20),
      api.getCustomerEvents(customerId),
      api.getCustomerRecommendations(customerId)
    ]);

    wrapper.innerHTML = `
      <div class="glass-card" style="padding: 32px; display: flex; gap: 24px; align-items: flex-start;">
        <div style="width: 80px; height: 80px; border-radius: 50%; background: ${customer.avatar_color}; display: flex; align-items: center; justify-content: center; color: white; font-size: 28px; font-weight: bold; border: 4px solid var(--border-light);">
          ${customer.name.charAt(0)}
        </div>
        <div>
          <h2 style="font-size: 24px; font-weight: 700; margin-bottom: 8px;">${customer.name}</h2>
          <div style="display: flex; gap: 16px; color: var(--text-muted); font-size: 14px;">
            <span style="display:flex; align-items:center; gap:6px;"><i data-lucide="briefcase"></i> ${customer.occupation}</span>
            <span style="display:flex; align-items:center; gap:6px;"><i data-lucide="map-pin"></i> ${customer.city}</span>
            <span style="display:flex; align-items:center; gap:6px;"><i data-lucide="credit-card"></i> ${customer.account_number}</span>
          </div>
          
          <div style="display: flex; gap: 16px; margin-top: 24px;">
            ${createMiniStat('Total Income', utils.formatCurrency(customer.total_credits), 'trending-up', 'var(--success)')}
            ${createMiniStat('Total Expense', utils.formatCurrency(customer.total_debits), 'trending-down', 'var(--danger)')}
            ${createMiniStat('Current Balance', utils.formatCurrency(customer.current_balance), 'wallet', 'var(--primary)')}
          </div>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-6">
        <div class="glass-card">
          <h3 style="font-size: 16px; font-weight: 700; margin-bottom: 16px;">Detected Events</h3>
          <div style="display: flex; flex-direction: column; gap: 12px;">
            ${events.length ? events.map(e => `
              <div style="padding: 16px; background: var(--bg-color); border-radius: 12px; display: flex; gap: 16px; align-items: center;">
                <div style="width: 48px; height: 48px; border-radius: 12px; background: white; display: flex; align-items: center; justify-content: center; color: var(--accent); box-shadow: var(--shadow-sm);">
                  <i data-lucide="${utils.getEventIconName(e.event_type)}"></i>
                </div>
                <div style="flex: 1;">
                  <p style="font-weight: 700;">${utils.getEventLabel(e.event_type)}</p>
                  <p style="font-size: 12px; color: var(--text-muted);">${e.description.substring(0, 60)}...</p>
                </div>
                <span style="font-size: 10px; font-weight: bold; background: var(--success-bg); color: var(--success); padding: 4px 8px; border-radius: 6px;">
                  ${(e.confidence * 100).toFixed(0)}%
                </span>
              </div>
            `).join('') : '<p style="color: var(--text-muted);">No events detected</p>'}
          </div>
        </div>

        <div class="glass-card">
          <h3 style="font-size: 16px; font-weight: 700; margin-bottom: 16px;">Recommendations</h3>
          <div style="display: flex; flex-direction: column; gap: 12px;">
            ${recs.length ? recs.map(r => `
              <div style="padding: 16px; background: var(--bg-color); border-radius: 12px; display: flex; gap: 16px; align-items: center;">
                <div style="width: 48px; height: 48px; border-radius: 12px; background: white; display: flex; align-items: center; justify-content: center; color: var(--primary); box-shadow: var(--shadow-sm);">
                  <i data-lucide="${utils.getEventIconName(r.event_type)}"></i>
                </div>
                <div style="flex: 1;">
                  <p style="font-weight: 700;">${r.product_name}</p>
                  <p style="font-size: 11px; color: var(--accent); font-weight: 600;">${r.product_type}</p>
                </div>
              </div>
            `).join('') : '<p style="color: var(--text-muted);">No recommendations</p>'}
          </div>
        </div>
      </div>

      <div class="glass-card" style="overflow-x: auto;">
        <h3 style="font-size: 16px; font-weight: 700; margin-bottom: 16px;">Recent Transactions</h3>
        <table style="width: 100%; text-align: left; border-collapse: collapse; font-size: 13px;">
          <thead>
            <tr style="border-bottom: 1px solid var(--border-color);">
              <th style="padding: 12px; color: var(--text-muted);">Date</th>
              <th style="padding: 12px; color: var(--text-muted);">Description</th>
              <th style="padding: 12px; color: var(--text-muted);">Category</th>
              <th style="padding: 12px; color: var(--text-muted); text-align: right;">Amount</th>
            </tr>
          </thead>
          <tbody>
            ${transactions.map(t => `
              <tr style="border-bottom: 1px solid var(--border-light);">
                <td style="padding: 12px; color: var(--text-muted);">${t.date}</td>
                <td style="padding: 12px; font-weight: 500;">${t.description}</td>
                <td style="padding: 12px;"><span style="background: var(--bg-color); padding: 4px 8px; border-radius: 4px; font-size: 11px; border: 1px solid var(--border-color);">${t.category}</span></td>
                <td style="padding: 12px; text-align: right; font-weight: 700; color: ${t.type === 'credit' ? 'var(--success)' : 'var(--text-main)'};">
                  ${t.type === 'credit' ? '+' : '-'}${utils.formatCurrency(t.amount)}
                </td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;

    container.appendChild(wrapper);

  } catch (err) {
    console.error(err);
    container.innerHTML = '<div style="color:red; text-align:center;">Error loading customer profile</div>';
  }
};

function createMiniStat(label, value, icon, color) {
  return `
    <div style="border: 1px solid var(--border-color); padding: 12px 16px; border-radius: 12px; display: flex; gap: 12px; align-items: center; min-width: 180px;">
      <div style="color: ${color};"><i data-lucide="${icon}"></i></div>
      <div>
        <p style="font-size: 10px; color: var(--text-muted); text-transform: uppercase; font-weight: bold;">${label}</p>
        <p style="font-size: 16px; font-weight: 700; color: ${color};">${value}</p>
      </div>
    </div>
  `;
}
