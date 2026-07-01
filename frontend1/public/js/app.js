class Router {
  constructor() {
    this.routes = {
      '/': { title: 'Dashboard', sub: 'AI-Powered Financial Insights', render: window.renderDashboard },
      '/customers': { title: 'Customer Profile', sub: 'Detailed Customer Analytics', render: window.renderCustomers },
      '/events': { title: 'Event Detection', sub: 'Life Event Intelligence Feed', render: window.renderEvents },
      '/recommendations': { title: 'Recommendation Center', sub: 'AI-Generated Product Matches', render: window.renderRecommendations },
      '/chat': { title: 'AI Chat Panel', sub: 'Conversational Financial Intelligence', render: window.renderChat },
      '/traces': { title: 'Agent Trace Viewer', sub: 'Transparent AI Reasoning Logs', render: window.renderTraces }
    };
    
    // Initialize icons
    lucide.createIcons();
    
    // Setup event listeners
    window.addEventListener('hashchange', () => this.handleRoute());
    document.getElementById('sidebar-toggle').addEventListener('click', () => this.toggleSidebar(true));
    document.getElementById('sidebar-close').addEventListener('click', () => this.toggleSidebar(false));
    document.getElementById('mobile-overlay').addEventListener('click', () => this.toggleSidebar(false));
    
    // Initial route
    if (!window.location.hash) {
      window.location.hash = '#/';
    } else {
      this.handleRoute();
    }
  }

  toggleSidebar(show) {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('mobile-overlay');
    if (show) {
      sidebar.classList.add('open');
      overlay.classList.add('open');
    } else {
      sidebar.classList.remove('open');
      overlay.classList.remove('open');
    }
  }

  handleRoute() {
    const path = window.location.hash.slice(1) || '/';
    const route = this.routes[path];
    
    if (route) {
      // Update Title
      const titleContainer = document.getElementById('header-title');
      titleContainer.innerHTML = `<h2>${route.title}</h2><p>${route.sub}</p>`;
      
      // Update active nav link
      document.querySelectorAll('.sidebar-nav .nav-link').forEach(link => {
        if (link.getAttribute('data-path') === path) {
          link.classList.add('active');
        } else {
          link.classList.remove('active');
        }
      });

      // Clear content and render
      const content = document.getElementById('app-content');
      content.innerHTML = '<div style="padding: 40px; text-align: center; color: var(--text-muted);">Loading...</div>';
      
      this.toggleSidebar(false);

      // Call the page render function if it exists
      if (route.render) {
        setTimeout(() => {
          content.innerHTML = '';
          route.render(content);
          lucide.createIcons(); // Re-initialize icons for newly added DOM elements
        }, 50);
      } else {
        content.innerHTML = '<div style="padding: 40px; text-align: center; color: var(--danger);">Page not found or not implemented yet.</div>';
      }
    }
  }
}

// Global state for sharing selected customer across dashboard elements
window.appState = {
  selectedCustomerId: 1,
  customers: []
};

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  api.getCustomers().then(customers => {
    window.appState.customers = customers;
    window.appRouter = new Router();
  }).catch(err => {
    console.error("Failed to load initial data", err);
    window.appRouter = new Router(); // Start anyway
  });
});
