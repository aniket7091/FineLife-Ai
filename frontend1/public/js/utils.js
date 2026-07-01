const utils = {
  formatCurrency: (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(amount);
  },

  getConfidenceLevel: (score) => {
    if (score >= 0.8) return 'high';
    if (score >= 0.6) return 'medium';
    return 'low';
  },

  getEventIconName: (eventType) => {
    switch (eventType) {
      case 'SALARY_HIKE': return 'trending-up';
      case 'MARRIAGE_PLANNING': return 'heart';
      case 'NEW_BABY': return 'baby';
      case 'HOME_PURCHASE': return 'home';
      case 'RETIREMENT_PLANNING': return 'sunset';
      case 'INTERNATIONAL_TRAVEL': return 'plane';
      default: return 'activity';
    }
  },

  getEventLabel: (eventType) => {
    switch (eventType) {
      case 'SALARY_HIKE': return 'Salary Hike';
      case 'MARRIAGE_PLANNING': return 'Marriage Planning';
      case 'NEW_BABY': return 'New Baby';
      case 'HOME_PURCHASE': return 'Home Purchase';
      case 'RETIREMENT_PLANNING': return 'Retirement';
      case 'INTERNATIONAL_TRAVEL': return 'International Travel';
      default: return eventType.replace(/_/g, ' ');
    }
  },

  getStepColor: (stepType) => {
    switch (stepType) {
      case 'data_gathering': return '#2563EB'; // Blue
      case 'analysis': return '#0ea5e9'; // Sky
      case 'classification': return '#059669'; // Emerald
      case 'recommendation': return '#d97706'; // Amber
      case 'generation': return '#7c3aed'; // Violet
      case 'logging': return '#64748b'; // Slate
      default: return '#94a3b8';
    }
  },

  getStepIcon: (stepType) => {
    switch (stepType) {
      case 'data_gathering': return 'database';
      case 'analysis': return 'search';
      case 'classification': return 'tag';
      case 'recommendation': return 'gift';
      case 'generation': return 'message-square';
      case 'logging': return 'file-text';
      default: return 'brain';
    }
  },

  renderCustomerDropdown: (container, onSelectCallback) => {
    container.innerHTML = '';
    const selectedCustomer = window.appState.customers.find(c => c.id === window.appState.selectedCustomerId) || window.appState.customers[0];
    
    // Create Dropdown Container
    const dropdownWrapper = document.createElement('div');
    dropdownWrapper.style.position = 'relative';
    dropdownWrapper.style.width = '300px';
    dropdownWrapper.style.maxWidth = '100%';
    dropdownWrapper.style.marginBottom = '16px';
    dropdownWrapper.style.zIndex = '50';

    // Selected Button
    const btn = document.createElement('button');
    btn.className = 'glass-card flex items-center justify-between w-full transition-all hover:bg-border-light';
    btn.style.padding = '12px 16px';
    btn.style.cursor = 'pointer';
    btn.innerHTML = `
      <div style="display: flex; gap: 12px; align-items: center;">
        <div style="width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; background: ${selectedCustomer.avatar_color}; font-size: 12px;">
          ${selectedCustomer.name.charAt(0)}
        </div>
        <div style="text-align: left;">
          <p style="font-size: 14px; font-weight: 700; color: var(--text-main); margin: 0;">${selectedCustomer.name}</p>
          <p style="font-size: 11px; color: var(--text-muted); margin: 0;">${selectedCustomer.account_number}</p>
        </div>
      </div>
      <div style="color: var(--text-muted);"><i data-lucide="chevron-down"></i></div>
    `;

    // Dropdown List (Drawer)
    const listCard = document.createElement('div');
    listCard.className = 'glass-card';
    listCard.style.position = 'absolute';
    listCard.style.top = '100%';
    listCard.style.left = '0';
    listCard.style.right = '0';
    listCard.style.marginTop = '8px';
    listCard.style.maxHeight = '320px';
    listCard.style.overflowY = 'auto';
    listCard.style.padding = '8px';
    listCard.style.display = 'none';
    listCard.style.flexDirection = 'column';
    listCard.style.gap = '4px';
    listCard.style.boxShadow = 'var(--shadow-lg)';

    window.appState.customers.forEach(c => {
      const isSelected = window.appState.selectedCustomerId === c.id;
      const item = document.createElement('button');
      item.style.display = 'flex';
      item.style.alignItems = 'center';
      item.style.gap = '12px';
      item.style.padding = '10px 12px';
      item.style.borderRadius = '8px';
      item.style.border = 'none';
      item.style.cursor = 'pointer';
      item.style.transition = 'all 0.2s ease';
      item.style.background = isSelected ? 'var(--accent-light)' : 'transparent';
      
      item.innerHTML = `
        <div style="width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; background: ${c.avatar_color}; font-size: 10px;">
          ${c.name.charAt(0)}
        </div>
        <div style="text-align: left; flex: 1;">
          <p style="font-size: 13px; font-weight: ${isSelected ? '700' : '600'}; color: ${isSelected ? 'var(--accent)' : 'var(--text-main)'}; margin: 0;">${c.name}</p>
          <p style="font-size: 10px; color: var(--text-muted); margin: 0;">${c.account_number}</p>
        </div>
        ${isSelected ? '<div style="color: var(--accent);"><i data-lucide="check" style="width: 16px; height: 16px;"></i></div>' : ''}
      `;

      item.onmouseover = () => { if (!isSelected) item.style.background = 'var(--bg-color)'; };
      item.onmouseout = () => { if (!isSelected) item.style.background = 'transparent'; };

      item.onclick = (e) => {
        e.stopPropagation();
        window.appState.selectedCustomerId = c.id;
        listCard.style.display = 'none';
        onSelectCallback();
      };
      
      listCard.appendChild(item);
    });

    btn.onclick = (e) => {
      e.stopPropagation();
      const isHidden = listCard.style.display === 'none';
      // Hide all other dropdowns on the page (if any)
      document.querySelectorAll('.customer-dropdown-list').forEach(el => el.style.display = 'none');
      listCard.style.display = isHidden ? 'flex' : 'none';
      if (isHidden) {
         btn.querySelector('[data-lucide]').setAttribute('data-lucide', 'chevron-up');
      } else {
         btn.querySelector('[data-lucide]').setAttribute('data-lucide', 'chevron-down');
      }
      lucide.createIcons({ root: btn });
    };

    // Close when clicking outside
    document.addEventListener('click', () => {
      listCard.style.display = 'none';
      btn.querySelector('[data-lucide]').setAttribute('data-lucide', 'chevron-down');
      lucide.createIcons({ root: btn });
    }, { once: false });

    dropdownWrapper.appendChild(btn);
    dropdownWrapper.appendChild(listCard);
    container.appendChild(dropdownWrapper);
    lucide.createIcons({ root: dropdownWrapper });
  }
};
