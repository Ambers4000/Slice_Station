/* ==========================================================================
   Admin Panel Management Logic
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  const token = localStorage.getItem('slicestation_admin_token');
  
  if (!token) {
    showAdminLoginForm();
  } else {
    showAdminDashboard();
  }

  setupAdminAuth();
  setupLoyaltyRulesForm();
  setupAdminCredentialsForm();
  setupSearchInput();
});

function showAdminLoginForm() {
  document.getElementById('admin-login-view').style.display = 'block';
  document.getElementById('admin-dashboard-view').style.display = 'none';
  
  // Clear prefilled credentials
  const usernameInput = document.getElementById('admin-username');
  const passwordInput = document.getElementById('admin-password');
  if (usernameInput) usernameInput.value = '';
  if (passwordInput) passwordInput.value = '';
  document.getElementById('admin-login-form')?.reset();

  const logoutBtn = document.getElementById('admin-logout-btn');
  const boxDivider = document.querySelector('.admin-box-divider');
  if (logoutBtn) logoutBtn.style.display = 'none';
  if (boxDivider) boxDivider.style.display = 'none';
}

function showAdminDashboard() {
  document.getElementById('admin-login-view').style.display = 'none';
  document.getElementById('admin-dashboard-view').style.display = 'block';
  const logoutBtn = document.getElementById('admin-logout-btn');
  const boxDivider = document.querySelector('.admin-box-divider');
  if (logoutBtn) logoutBtn.style.display = 'inline-flex';
  if (boxDivider) boxDivider.style.display = 'block';
  loadAdminCustomers();
}

function setupAdminAuth() {
  const loginForm = document.getElementById('admin-login-form');
  const logoutBtn = document.getElementById('admin-logout-btn');

  loginForm?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('admin-username').value.trim();
    const password = document.getElementById('admin-password').value.trim();

    try {
      const data = await ApiService.request('/admin/login', {
        method: 'POST',
        body: JSON.stringify({ username, password })
      });

      localStorage.setItem('slicestation_admin_token', data.token);
      localStorage.setItem('slicestation_admin_user', data.username);

      // Clear input values after successful login
      document.getElementById('admin-username').value = '';
      document.getElementById('admin-password').value = '';
      loginForm.reset();

      ApiService.showToast('Admin logged in successfully', 'success');
      showAdminDashboard();
    } catch (error) {
      ApiService.showToast(error.message || 'Invalid admin credentials', 'error');
    }
  });

  logoutBtn?.addEventListener('click', () => {
    localStorage.removeItem('slicestation_admin_token');
    localStorage.removeItem('slicestation_admin_user');
    
    // Clear input values on logout
    const usernameInput = document.getElementById('admin-username');
    const passwordInput = document.getElementById('admin-password');
    if (usernameInput) usernameInput.value = '';
    if (passwordInput) passwordInput.value = '';
    document.getElementById('admin-login-form')?.reset();

    ApiService.showToast('Logged out of Admin panel', 'success');
    showAdminLoginForm();
  });
}

let searchDebounceTimer = null;
function setupSearchInput() {
  const searchInput = document.getElementById('admin-customer-search');
  const searchBtn = document.getElementById('admin-search-btn');

  const executeSearch = () => {
    const query = searchInput?.value.trim() || '';
    loadAdminCustomers(query);
  };

  searchInput?.addEventListener('input', (e) => {
    clearTimeout(searchDebounceTimer);
    searchDebounceTimer = setTimeout(() => {
      executeSearch();
    }, 300);
  });

  searchInput?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      clearTimeout(searchDebounceTimer);
      executeSearch();
    }
  });

  searchBtn?.addEventListener('click', (e) => {
    e.preventDefault();
    clearTimeout(searchDebounceTimer);
    executeSearch();
  });
}

async function loadAdminCustomers(searchQuery = '') {
  try {
    const data = await ApiService.request(`/admin/customers?q=${encodeURIComponent(searchQuery)}`);
    
    renderKPIs(data.kpis);
    renderCustomersTable(data.customers, data.rules);
    populateRulesForm(data.rules);

  } catch (error) {
    if (error.message.includes('token') || error.message.includes('401')) {
      ApiService.showToast('Session expired. Please login again.', 'error');
      localStorage.removeItem('slicestation_admin_token');
      showAdminLoginForm();
    } else {
      ApiService.showToast(error.message || 'Error loading customers', 'error');
    }
  }
}

function renderKPIs(kpis) {
  if (!kpis) return;
  document.getElementById('kpi-total-customers').innerText = kpis.total_customers;
  document.getElementById('kpi-points-issued').innerText = kpis.total_points_issued;
  document.getElementById('kpi-rewards-redeemed').innerText = kpis.total_rewards_redeemed;
  document.getElementById('kpi-eligible-customers').innerText = kpis.eligible_customers;
  document.getElementById('kpi-todays-new').innerText = kpis.todays_new_customers;
}

function renderCustomersTable(customers, rules) {
  const tbody = document.getElementById('customers-tbody');
  if (!tbody) return;

  if (!customers || customers.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="6" style="text-align:center; padding:36px; color:var(--color-text-muted); font-size:0.95rem;">
          No customers found matching your search.
        </td>
      </tr>
    `;
    return;
  }

  const threshold = rules?.reward_threshold || 500;

  tbody.innerHTML = customers.map(c => {
    const isEligible = c.current_points >= threshold && c.status === 'active';

    return `
      <tr>
        <td><span class="id-tag">#${c.customer_id}</span></td>
        <td><span class="customer-name">${escapeHtml(c.name)}</span></td>
        <td><span class="customer-mobile">${escapeHtml(c.mobile)}</span></td>
        <td>
          <div class="pts-cell">
            <span class="pts-number ${isEligible ? 'pts-eligible' : ''}">${c.current_points}</span>
            <span class="pts-unit">pts</span>
            ${isEligible ? '<span class="eligible-badge">★ ELIGIBLE</span>' : ''}
          </div>
        </td>
        <td>
          <div class="reward-cell">
            <span class="reward-icon">🍕</span>
            <span class="reward-count">${c.available_rewards}</span>
            <span class="reward-unit">free pizza(s)</span>
          </div>
        </td>
        <td>
          <div class="admin-action-bar">
            <button type="button" class="admin-action-btn btn-action-pts" onclick="handleModifyPoints(${c.customer_id}, 'add', 100)" title="Add 100 Points">+100 Pts</button>
            <button type="button" class="admin-action-btn btn-action-custom" onclick="handlePromptCustomPoints(${c.customer_id})" title="Custom Points">Custom</button>
            <button type="button" class="admin-action-btn btn-action-redeem ${!isEligible ? 'disabled' : ''}" onclick="handleAdminRedeem(${c.customer_id})" ${!isEligible ? 'disabled' : ''} title="${isEligible ? 'Redeem Free Pizza' : 'Not eligible yet'}">Redeem</button>
            <button type="button" class="admin-action-btn btn-action-delete" onclick="handleDeleteCustomer(${c.customer_id}, '${escapeHtml(c.name)}')" title="Delete Customer">Delete</button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

async function handleModifyPoints(customerId, action, amount) {
  try {
    const data = await ApiService.request(`/admin/customer/${customerId}/points`, {
      method: 'PUT',
      body: JSON.stringify({ action, amount })
    });
    ApiService.showToast(data.message, 'success');
    loadAdminCustomers(document.getElementById('admin-customer-search')?.value.trim());
  } catch (error) {
    ApiService.showToast(error.message || 'Failed to update points', 'error');
  }
}

function handlePromptCustomPoints(customerId) {
  const input = prompt('Enter points adjustment (e.g. +200 or -50 or set 500):');
  if (!input) return;

  let action = 'add';
  let amount = 0;

  if (input.startsWith('-')) {
    action = 'deduct';
    amount = parseInt(input.replace('-', '').trim(), 10);
  } else if (input.startsWith('+')) {
    action = 'add';
    amount = parseInt(input.replace('+', '').trim(), 10);
  } else {
    action = 'set';
    amount = parseInt(input.trim(), 10);
  }

  if (isNaN(amount) || amount < 0) {
    ApiService.showToast('Please enter a valid number', 'error');
    return;
  }

  handleModifyPoints(customerId, action, amount);
}

async function handleAdminRedeem(customerId) {
  if (!confirm('Are you sure you want to redeem a free pizza reward for this customer?')) return;
  
  try {
    const data = await ApiService.request(`/admin/customer/${customerId}/reward`, {
      method: 'PUT',
      body: JSON.stringify({ action: 'redeem' })
    });
    ApiService.showToast(data.message, 'success');
    loadAdminCustomers(document.getElementById('admin-customer-search')?.value.trim());
  } catch (error) {
    ApiService.showToast(error.message || 'Redemption failed', 'error');
  }
}

async function handleToggleStatus(customerId, newStatus) {
  try {
    const data = await ApiService.request(`/admin/customer/${customerId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status: newStatus })
    });
    ApiService.showToast(data.message, 'success');
    loadAdminCustomers(document.getElementById('admin-customer-search')?.value.trim());
  } catch (error) {
    ApiService.showToast(error.message || 'Failed to update customer status', 'error');
  }
}

async function handleDeleteCustomer(customerId, name) {
  if (!confirm(`Are you sure you want to delete customer "${name}"? This cannot be undone.`)) return;

  try {
    const data = await ApiService.request(`/admin/customer/${customerId}`, {
      method: 'DELETE'
    });
    ApiService.showToast(data.message, 'success');
    loadAdminCustomers(document.getElementById('admin-customer-search')?.value.trim());
  } catch (error) {
    ApiService.showToast(error.message || 'Failed to delete customer', 'error');
  }
}

function populateRulesForm(rules) {
  if (!rules) return;
  document.getElementById('rule-min-purchase').value = rules.minimum_purchase;
  document.getElementById('rule-points-earned').value = rules.points_per_purchase;
  document.getElementById('rule-threshold').value = rules.reward_threshold;
  document.getElementById('rule-reward-name').value = rules.reward_name;
}

function setupLoyaltyRulesForm() {
  const form = document.getElementById('loyalty-rules-form');
  form?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const minPurchase = document.getElementById('rule-min-purchase').value;
    const pointsEarned = document.getElementById('rule-points-earned').value;
    const threshold = document.getElementById('rule-threshold').value;
    const rewardName = document.getElementById('rule-reward-name').value;

    try {
      const data = await ApiService.request('/admin/loyalty-rules', {
        method: 'PUT',
        body: JSON.stringify({
          minimum_purchase: parseFloat(minPurchase),
          points_per_purchase: parseInt(pointsEarned, 10),
          reward_threshold: parseInt(threshold, 10),
          reward_name: rewardName
        })
      });

      ApiService.showToast('Loyalty Rules updated successfully!', 'success');
      loadAdminCustomers();
    } catch (error) {
      ApiService.showToast(error.message || 'Failed to update loyalty rules', 'error');
    }
  });
}

function setupAdminCredentialsForm() {
  const form = document.getElementById('admin-credentials-form');
  form?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const currentPassword = document.getElementById('admin-current-pass').value.trim();
    const newUsername = document.getElementById('admin-new-user').value.trim();
    const newPassword = document.getElementById('admin-new-pass').value.trim();

    if (!newUsername && !newPassword) {
      ApiService.showToast('Please enter a new username or new password to update', 'error');
      return;
    }

    try {
      const data = await ApiService.request('/admin/credentials', {
        method: 'PUT',
        body: JSON.stringify({
          current_password: currentPassword,
          new_username: newUsername,
          new_password: newPassword
        })
      });

      if (data.token) {
        localStorage.setItem('slicestation_admin_token', data.token);
        localStorage.setItem('slicestation_admin_user', data.username);
      }

      ApiService.showToast('Admin credentials updated successfully!', 'success');
      form.reset();
    } catch (error) {
      ApiService.showToast(error.message || 'Failed to update admin credentials', 'error');
    }
  });
}

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
