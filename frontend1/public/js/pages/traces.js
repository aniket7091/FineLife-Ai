window.renderTraces = async function(container) {
  const wrapper = document.createElement('div');
  wrapper.className = 'grid gap-6';

  // Customer Selector Bar
  const selectorBar = document.createElement('div');
  wrapper.appendChild(selectorBar);

  const traceContainer = document.createElement('div');
  wrapper.appendChild(traceContainer);

  const renderSelectors = () => {
    utils.renderCustomerDropdown(selectorBar, loadTrace);
  };

  const loadTrace = async () => {
    traceContainer.innerHTML = '<div style="padding: 40px; text-align: center; color: var(--text-muted);">Loading traces...</div>';
    try {
      const trace = await api.getAgentTrace(window.appState.selectedCustomerId);
      
      let html = `
        <div class="glass-card" style="display: flex; gap: 16px; align-items: center; margin-bottom: 24px;">
          <div style="width: 48px; height: 48px; border-radius: 12px; background: var(--accent-light); color: var(--accent); display: flex; align-items: center; justify-content: center;">
            <i data-lucide="brain-circuit"></i>
          </div>
          <div>
            <h3 style="font-size: 18px; font-weight: 700;">Agent Reasoning Trace</h3>
            <p style="font-size: 14px; color: var(--text-muted);">
              Customer: <strong style="color: var(--text-main);">${trace.customer_name}</strong>
              • Total Time: <strong style="color: var(--warning);">${trace.total_duration_ms}ms</strong>
            </p>
          </div>
        </div>
        
        <div style="position: relative; padding-left: 40px;">
          <div style="position: absolute; left: 20px; top: 16px; bottom: 16px; width: 3px; background: var(--border-color);"></div>
      `;

      trace.steps.forEach(step => {
        const color = utils.getStepColor(step.step_type);
        const icon = utils.getStepIcon(step.step_type);
        let inputData = '{}', outputData = '{}';
        try { inputData = JSON.stringify(JSON.parse(step.input_data || '{}'), null, 2); } catch {}
        try { outputData = JSON.stringify(JSON.parse(step.output_data || '{}'), null, 2); } catch {}

        html += `
          <div style="position: relative; margin-bottom: 24px;">
            <div style="position: absolute; left: -34px; top: 16px; width: 28px; height: 28px; border-radius: 50%; background: ${color}; border: 4px solid var(--bg-color); display: flex; align-items: center; justify-content: center; color: white; font-size: 10px; font-weight: bold; z-index: 10;">
              ${step.step_number}
            </div>
            
            <div class="glass-card trace-card" style="margin-left: 8px;">
              <div style="display: flex; gap: 16px; align-items: center; cursor: pointer;" onclick="this.nextElementSibling.style.display = this.nextElementSibling.style.display === 'none' ? 'block' : 'none';">
                <div style="width: 40px; height: 40px; border-radius: 12px; background: ${color}20; color: ${color}; display: flex; align-items: center; justify-content: center; border: 1px solid ${color}40;">
                  <i data-lucide="${icon}"></i>
                </div>
                <div style="flex: 1;">
                  <div style="display: flex; gap: 12px; align-items: center;">
                    <h4 style="font-size: 16px; font-weight: 700;">${step.step_name}</h4>
                    <span style="font-size: 10px; font-weight: bold; text-transform: uppercase; background: var(--bg-color); border: 1px solid var(--border-color); padding: 4px 8px; border-radius: 6px; color: var(--text-muted);">
                      ${step.step_type}
                    </span>
                  </div>
                  <p style="font-size: 14px; color: var(--text-muted); margin-top: 4px;">${(step.reasoning || '').substring(0, 100)}...</p>
                </div>
                <div style="display: flex; gap: 16px; align-items: center;">
                  <span style="font-size: 12px; font-weight: bold; color: var(--text-muted); background: var(--bg-color); border: 1px solid var(--border-color); padding: 4px 8px; border-radius: 6px; display: flex; gap: 6px; align-items: center;">
                    <i data-lucide="clock" style="width: 12px; height: 12px;"></i> ${step.duration_ms}ms
                  </span>
                  <div style="width: 32px; height: 32px; border-radius: 50%; background: var(--bg-color); border: 1px solid var(--border-color); display: flex; align-items: center; justify-content: center; color: var(--text-muted);">
                    <i data-lucide="chevron-down" style="width: 16px; height: 16px;"></i>
                  </div>
                </div>
              </div>
              
              <div style="display: none; margin-top: 24px; padding-top: 24px; border-top: 1px solid var(--border-color);">
                <div style="background: var(--warning-bg); border: 1px solid #fef3c7; border-radius: 12px; padding: 16px; margin-bottom: 24px;">
                  <div style="display: flex; gap: 8px; align-items: center; margin-bottom: 8px; color: var(--warning);">
                    <i data-lucide="sparkles" style="width: 14px; height: 14px;"></i>
                    <span style="font-size: 10px; font-weight: bold; text-transform: uppercase; letter-spacing: 0.5px;">AI Reasoning</span>
                  </div>
                  <p style="font-size: 14px; font-weight: 500; color: var(--text-main); line-height: 1.6;">${step.reasoning}</p>
                </div>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px;">
                  <div style="background: var(--bg-color); border: 1px solid var(--border-color); border-radius: 12px; padding: 16px;">
                    <p style="font-size: 10px; font-weight: bold; text-transform: uppercase; color: var(--text-muted); margin-bottom: 12px;">Input Payload</p>
                    <pre style="font-size: 11px; font-family: monospace; color: var(--text-main); white-space: pre-wrap; overflow-x: auto;">${inputData}</pre>
                  </div>
                  <div style="background: var(--bg-color); border: 1px solid var(--border-color); border-radius: 12px; padding: 16px;">
                    <p style="font-size: 10px; font-weight: bold; text-transform: uppercase; color: var(--text-muted); margin-bottom: 12px;">Output Payload</p>
                    <pre style="font-size: 11px; font-family: monospace; color: var(--text-main); white-space: pre-wrap; overflow-x: auto;">${outputData}</pre>
                  </div>
                </div>
              </div>
            </div>
          </div>
        `;
      });

      html += `</div>`;
      traceContainer.innerHTML = html;
      lucide.createIcons({ root: traceContainer });

    } catch (e) {
      traceContainer.innerHTML = '<div style="color:red; text-align:center;">Error loading traces</div>';
    }
  };

  container.appendChild(wrapper);
  renderSelectors();
  loadTrace();
};
