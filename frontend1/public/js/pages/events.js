window.renderEvents = async function(container) {
  const wrapper = document.createElement('div');
  wrapper.className = 'grid gap-6';

  try {
    const events = await api.getAllEvents();

    let html = `
      <div class="glass-card" style="display: flex; justify-content: space-between; align-items: center;">
        <div style="display: flex; gap: 16px; align-items: center;">
          <div style="width: 48px; height: 48px; border-radius: 12px; background: var(--purple-bg); color: var(--purple); display: flex; align-items: center; justify-content: center;">
            <i data-lucide="activity"></i>
          </div>
          <div>
            <h3 style="font-size: 18px; font-weight: 700;">${events.length} Life Events Detected</h3>
            <p style="font-size: 14px; color: var(--text-muted);">Across all customer transaction histories</p>
          </div>
        </div>
        <button id="rerun-btn" style="background: var(--accent); color: white; padding: 10px 20px; border-radius: 10px; font-weight: 600; display: flex; gap: 8px; align-items: center; cursor: pointer;">
          <i data-lucide="refresh-cw" style="width: 16px; height: 16px;"></i> <span>Re-run Detection</span>
        </button>
      </div>
    `;

    events.forEach(e => {
      let evidenceStr = '';
      try {
        const ev = JSON.parse(e.evidence || '{}');
        evidenceStr = Object.entries(ev).slice(0,3).map(([k, v]) => `
          <span style="font-size: 11px; padding: 4px 8px; background: var(--bg-color); border: 1px solid var(--border-color); border-radius: 6px; color: var(--text-muted);">
            ${k.replace(/_/g, ' ')}: <strong style="color: var(--text-main);">${Array.isArray(v) ? v.length : typeof v === 'object' ? '...' : String(v).substring(0,20)}</strong>
          </span>
        `).join('');
      } catch (err) {}

      html += `
        <div class="glass-card" style="display: flex; gap: 20px; align-items: flex-start;">
          <div style="width: 56px; height: 56px; border-radius: 16px; background: var(--bg-color); border: 1px solid var(--border-color); display: flex; align-items: center; justify-content: center; color: var(--accent);">
            <i data-lucide="${utils.getEventIconName(e.event_type)}"></i>
          </div>
          <div style="flex: 1;">
            <div style="display: flex; justify-content: space-between;">
              <div>
                <h4 style="font-size: 16px; font-weight: 700;">${utils.getEventLabel(e.event_type)}</h4>
                <p style="font-size: 14px; font-weight: 600; color: var(--accent); margin-top: 4px;">${e.customer_name}</p>
              </div>
              <span style="font-size: 12px; font-weight: bold; background: var(--success-bg); color: var(--success); padding: 6px 12px; border-radius: 8px; height: fit-content;">
                ${(e.confidence * 100).toFixed(0)}% confidence
              </span>
            </div>
            <p style="font-size: 14px; color: var(--text-muted); margin-top: 12px; line-height: 1.6;">${e.description}</p>
            <div style="display: flex; gap: 8px; margin-top: 16px; flex-wrap: wrap;">
              ${evidenceStr}
            </div>
          </div>
        </div>
      `;
    });

    wrapper.innerHTML = html;
    container.appendChild(wrapper);

    const rerunBtn = wrapper.querySelector('#rerun-btn');
    if (rerunBtn) {
      rerunBtn.addEventListener('click', async () => {
        rerunBtn.style.opacity = '0.7';
        rerunBtn.style.pointerEvents = 'none';
        rerunBtn.querySelector('span').innerText = 'AI Analyzing...';
        try {
          await api.detectAllEvents();
          // Reload page to show new events
          window.renderEvents(container);
        } catch (err) {
          console.error(err);
          alert('Failed to run AI detection');
          rerunBtn.style.opacity = '1';
          rerunBtn.style.pointerEvents = 'auto';
          rerunBtn.querySelector('span').innerText = 'Re-run Detection';
        }
      });
    }

  } catch (err) {
    console.error(err);
    container.innerHTML = '<div style="color:red; text-align:center;">Error loading events</div>';
  }
};
