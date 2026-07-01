const API_BASE = 'http://localhost:8000/api';

async function fetchJSON(endpoint, options = {}) {
  try {
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.error('API fetch error:', error);
    throw error;
  }
}

const api = {
  getDashboardKPIs: () => fetchJSON('/agent/dashboard/kpis'),
  getMonthlySpending: (customerId) => fetchJSON(`/transactions/${customerId}/monthly`),
  getCategorySpending: (customerId) => fetchJSON(`/transactions/${customerId}/categories`),
  
  getCustomers: () => fetchJSON('/customers/'),
  getCustomer: (id) => fetchJSON(`/customers/${id}`),
  getTransactions: (id, limit = 20) => fetchJSON(`/transactions/${id}?limit=${limit}`),
  
  getAllEvents: () => fetchJSON('/events/'),
  getCustomerEvents: (customerId) => fetchJSON(`/events/customer/${customerId}`),
  detectAllEvents: () => fetchJSON('/events/detect-all', { method: 'POST' }),
  
  getAllRecommendations: () => fetchJSON('/recommendations/'),
  getCustomerRecommendations: (customerId) => fetchJSON(`/recommendations/customer/${customerId}`),
  
  chatWithAgent: (customerId, message) => fetchJSON('/agent/chat', {
    method: 'POST',
    body: JSON.stringify({ customer_id: customerId, message: message })
  }),
  getAgentTrace: (customerId) => fetchJSON(`/agent/trace/${customerId}`),
  runAgent: (customerId) => fetchJSON('/agent/run', {
    method: 'POST',
    body: JSON.stringify({ customer_id: customerId })
  }),
};
