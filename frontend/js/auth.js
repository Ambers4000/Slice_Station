/* ==========================================================================
   Customer Authentication Handler
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  const authForm = document.getElementById('auth-form');
  const nameInput = document.getElementById('customer-name');
  const mobileInput = document.getElementById('customer-mobile');
  const nameGroup = document.getElementById('name-group');
  const mobileGroup = document.getElementById('mobile-group');
  const submitBtn = document.getElementById('auth-submit-btn');

  // Check if customer is already logged in
  const existingCustomer = sessionStorage.getItem('slicestation_customer');
  if (existingCustomer && window.location.pathname.includes('login.html')) {
    window.location.href = 'dashboard.html';
    return;
  }

  // Sanitization / Live input formatting
  mobileInput?.addEventListener('input', (e) => {
    e.target.value = e.target.value.replace(/\D/g, '').slice(0, 10);
    mobileGroup.classList.remove('has-error');
  });

  nameInput?.addEventListener('input', () => {
    nameGroup.classList.remove('has-error');
  });

  // Form submission
  authForm?.addEventListener('submit', async (e) => {
    e.preventDefault();

    let isValid = true;
    const nameVal = nameInput.value.trim();
    const mobileVal = mobileInput.value.trim();

    // Name Validation
    if (!nameVal) {
      nameGroup.classList.add('has-error');
      document.getElementById('name-error').innerText = 'Please enter your full name';
      isValid = false;
    } else {
      nameGroup.classList.remove('has-error');
    }

    // Mobile Validation
    if (!mobileVal) {
      mobileGroup.classList.add('has-error');
      document.getElementById('mobile-error').innerText = 'Please enter your mobile number';
      isValid = false;
    } else if (mobileVal.length !== 10) {
      mobileGroup.classList.add('has-error');
      document.getElementById('mobile-error').innerText = 'Mobile number must be exactly 10 digits';
      isValid = false;
    } else {
      mobileGroup.classList.remove('has-error');
    }

    if (!isValid) return;

    // Submit to Backend REST API
    try {
      submitBtn.disabled = true;
      submitBtn.innerText = 'Verifying...';

      const data = await ApiService.request('/customer/authenticate', {
        method: 'POST',
        body: JSON.stringify({
          name: nameVal,
          mobile: mobileVal
        })
      });

      // Save customer and rules in sessionStorage
      sessionStorage.setItem('slicestation_customer', JSON.stringify(data.customer));
      sessionStorage.setItem('slicestation_rules', JSON.stringify(data.rules));

      ApiService.showToast(`Welcome to Slice Station, ${data.customer.name}!`, 'success');

      setTimeout(() => {
        window.location.href = 'dashboard.html';
      }, 500);

    } catch (error) {
      ApiService.showToast(error.message || 'Authentication failed. Please try again.', 'error');
      submitBtn.disabled = false;
      submitBtn.innerText = 'Continue';
    }
  });
});
