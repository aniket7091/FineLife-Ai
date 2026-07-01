window.renderRecommendations = async function(container) {
  const wrapper = document.createElement('div');
  wrapper.style.display = 'flex';
  wrapper.style.flexDirection = 'column';
  wrapper.style.gap = '24px';

  const selectorBar = document.createElement('div');
  wrapper.appendChild(selectorBar);

  const contentArea = document.createElement('div');
  wrapper.appendChild(contentArea);

  let hasGeneratedForCustomer = false;
  let currentCustId = window.appState.selectedCustomerId;

  const showLoading = () => {
    contentArea.innerHTML = `
      <div class="glass-card" style="text-align: center; padding: 60px 40px; display: flex; flex-direction: column; align-items: center;">
        <div style="width: 48px; height: 48px; border-radius: 50%; border: 3px solid var(--border-color); border-top-color: var(--accent); animation: spin 1s linear infinite; margin-bottom: 20px;"></div>
        <h3 style="font-size: 18px; font-weight: 700; color: var(--text-main);">AI is analyzing financial patterns...</h3>
        <p style="color: var(--text-muted); margin-top: 8px; font-size: 14px;">Cross-referencing bank account details, salary, and life events to find the best personalized matches.</p>
        <style>
          @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        </style>
      </div>
    `;
  };

  const showRecommendations = async (custId) => {
    try {
      const recs = await api.getCustomerRecommendations(custId);

      if (recs.length === 0) {
        contentArea.innerHTML = `
          <div class="glass-card" style="text-align: center; padding: 40px;">
            <i data-lucide="inbox" style="width: 48px; height: 48px; color: var(--text-muted); margin: 0 auto 16px;"></i>
            <h3 style="font-size: 18px; font-weight: 600;">No Recommendations Found</h3>
            <p style="color: var(--text-muted); margin-top: 8px;">Run Event Detection to generate AI recommendations based on salary and transactions.</p>
          </div>
        `;
        lucide.createIcons({ root: contentArea });
        return;
      }

      let html = `
        <div class="glass-card" style="display: flex; gap: 16px; align-items: center; margin-bottom: 24px;">
          <div style="width: 48px; height: 48px; border-radius: 12px; background: var(--success-bg); color: var(--success); display: flex; align-items: center; justify-content: center;">
            <i data-lucide="gift"></i>
          </div>
          <div>
            <h3 style="font-size: 18px; font-weight: 700;">${recs.length} Personalized Recommendations</h3>
            <p style="font-size: 14px; color: var(--text-muted);">Based on bank account details, salary, and life events</p>
          </div>
        </div>
        
        <div class="grid grid-cols-2 gap-6">
      `;

      recs.forEach(r => {
        let params = r.personalized_params || {};
        
        html += `
          <div class="glass-card" style="display: flex; flex-direction: column;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px;">
              <div style="display: flex; gap: 16px; align-items: center;">
                <div style="width: 48px; height: 48px; border-radius: 12px; background: var(--accent-light); color: var(--accent); display: flex; align-items: center; justify-content: center;">
                  <i data-lucide="${utils.getEventIconName(r.event_type)}"></i>
                </div>
                <div>
                  <h4 style="font-size: 16px; font-weight: 700;">${r.product_name}</h4>
                  <p style="font-size: 12px; font-weight: 600; color: var(--accent); margin-top: 4px;">${r.product_type}</p>
                </div>
              </div>
              <span style="font-size: 10px; font-weight: bold; padding: 4px 10px; border-radius: 6px; ${r.priority === 'high' ? 'background: var(--danger-bg); color: var(--danger);' : 'background: var(--warning-bg); color: var(--warning);'}">
                ${r.priority.toUpperCase()}
              </span>
            </div>

            <div style="background: var(--bg-color); border: 1px solid var(--border-color); border-radius: 12px; padding: 12px; margin-bottom: 16px; display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 14px; font-weight: 700;">${r.customer_name}</span>
              <span style="color: var(--border-color);">•</span>
              <span style="font-size: 12px; color: var(--text-muted); display: flex; align-items: center; gap: 6px;">
                <i data-lucide="${utils.getEventIconName(r.event_type)}" style="width: 14px; height: 14px;"></i>
                ${utils.getEventLabel(r.event_type)}
              </span>
            </div>

            ${params.features ? `
              <ul style="list-style: none; padding: 0; margin: 0 0 20px 0; display: flex; flex-direction: column; gap: 8px;">
                ${params.features.map(f => `
                  <li style="font-size: 12px; color: var(--text-muted); display: flex; align-items: flex-start; gap: 8px;">
                    <div style="width: 6px; height: 6px; border-radius: 50%; background: var(--success); margin-top: 6px; flex-shrink: 0;"></div>
                    <span>${f}</span>
                  </li>
                `).join('')}
              </ul>
            ` : ''}

            <div style="background: var(--warning-bg); border: 1px solid #fef3c7; border-radius: 12px; padding: 16px; margin-bottom: 20px; flex: 1;">
              <div style="display: flex; gap: 8px; align-items: center; margin-bottom: 8px; color: var(--warning);">
                <i data-lucide="sparkles" style="width: 14px; height: 14px;"></i>
                <span style="font-size: 10px; font-weight: bold; text-transform: uppercase; letter-spacing: 0.5px;">AI Message Preview</span>
              </div>
              <p style="font-size: 12px; font-style: italic; color: var(--text-main); line-height: 1.6;">"${r.message}"</p>
            </div>

            <button style="width: 100%; background: var(--accent); color: white; padding: 12px; border-radius: 12px; font-weight: 700; font-size: 14px; display: flex; justify-content: center; align-items: center; gap: 8px; cursor: pointer; transition: all 0.2s;">
              ${params.cta || 'Send Recommendation'} <i data-lucide="arrow-right" style="width: 16px; height: 16px;"></i>
            </button>
          </div>
        `;
      });

      html += `</div>`;
      contentArea.innerHTML = html;
      lucide.createIcons({ root: contentArea });

    } catch (err) {
      console.error(err);
      contentArea.innerHTML = '<div style="color:red; text-align:center; padding: 40px;">Error loading recommendations</div>';
    }
  };

  const renderGenerateState = () => {
    contentArea.innerHTML = `
      <div class="glass-card" style="text-align: center; padding: 60px 40px;">
        <div style="width: 64px; height: 64px; border-radius: 16px; background: var(--accent-light); color: var(--accent); display: flex; align-items: center; justify-content: center; margin: 0 auto 24px;">
          <i data-lucide="brain-circuit" style="width: 32px; height: 32px;"></i>
        </div>
        <h3 style="font-size: 20px; font-weight: 700; color: var(--text-main); margin-bottom: 12px;">Generate Personalized Recommendations</h3>
        <p style="color: var(--text-muted); font-size: 14px; max-width: 400px; margin: 0 auto 32px;">Our AI agent will deeply analyze this customer's account activity, salary, and detected life events to find the perfect SBI products.</p>
        <button id="btn-generate-recs" style="background: var(--accent); color: white; padding: 14px 32px; border-radius: 12px; font-weight: 700; font-size: 15px; border: none; cursor: pointer; display: inline-flex; align-items: center; gap: 8px; transition: all 0.2s; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);">
          <i data-lucide="zap"></i> Generate Recommendations
        </button>
      </div>
    `;
    lucide.createIcons({ root: contentArea });

    document.getElementById('btn-generate-recs').onclick = async () => {
      showLoading();
      try {
        await api.runAgent(currentCustId);
        hasGeneratedForCustomer = true;
        await showRecommendations(currentCustId);
      } catch (err) {
        console.error('Generate recommendations error:', err);
        contentArea.innerHTML = '<div style="color:red;text-align:center;padding:40px;">Failed to generate recommendations. Please try again.</div>';
      }
    };
  };

  const handleCustomerChange = () => {
    const newCustId = window.appState.selectedCustomerId;
    if (newCustId !== currentCustId) {
      currentCustId = newCustId;
      hasGeneratedForCustomer = false;
      renderGenerateState();
    }
  };

  utils.renderCustomerDropdown(selectorBar, handleCustomerChange);
  container.appendChild(wrapper);
  
  if (hasGeneratedForCustomer) {
    showRecommendations(currentCustId);
  } else {
    renderGenerateState();
  }
};
