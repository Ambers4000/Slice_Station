/* ==========================================================================
   Customer Dashboard Logic - Reference Parity (5-Slice Wheel)
   ========================================================================== */

document.addEventListener('DOMContentLoaded', async () => {
  // 1. Auth Check Guard
  const rawCustomer = sessionStorage.getItem('slicestation_customer');
  if (!rawCustomer) {
    window.location.href = 'login.html';
    return;
  }

  let customer = JSON.parse(rawCustomer);

  // Load fresh data from API
  await loadDashboardData(customer.mobile);

  // Setup Redeem Modal Event Listeners
  setupRedeemModal();
});

async function loadDashboardData(mobile) {
  try {
    const data = await ApiService.request(`/customer/dashboard?mobile=${mobile}`);
    const customer = data.customer;
    const rules = data.rules;

    // Update SessionStorage
    sessionStorage.setItem('slicestation_customer', JSON.stringify(customer));
    sessionStorage.setItem('slicestation_rules', JSON.stringify(rules));

    // Render Dashboard UI Elements
    renderDashboardUI(customer, rules);
  } catch (error) {
    console.error('Failed to load dashboard:', error);
    if (error.message.includes('disabled')) {
      ApiService.showToast('Account disabled by admin.', 'error');
      sessionStorage.clear();
      setTimeout(() => { window.location.href = 'login.html'; }, 1500);
    }
  }
}

function renderDashboardUI(customer, rules) {
  const threshold = rules.reward_threshold || 500;
  const rewardName = rules.reward_name || 'Free Regular Pizza';
  const minPurchase = rules.minimum_purchase || 300;
  const pointsEarned = rules.points_per_purchase || 100;

  // 1. Customer Header / Greeting
  const customerNameEl = document.getElementById('dash-customer-name');
  if (customerNameEl) customerNameEl.innerText = customer.name;

  // 2. Points Display & Counter
  const currentPointsEl = document.getElementById('points-current');
  const thresholdEl = document.getElementById('points-threshold');

  if (thresholdEl) thresholdEl.innerText = threshold;

  // Countup animation for points
  animateValue(currentPointsEl, 0, customer.current_points, 1000);

  // 3. Segmented Wheel Ring Update (5 Equal Slices)
  updateWheelSlices(customer.current_points, threshold);

  // Points Rule Subnote
  const ruleBadgeText = document.getElementById('points-rule-text');
  if (ruleBadgeText) {
    ruleBadgeText.innerHTML = `Earn ${pointsEarned} points on every eligible order of <strong style="color:var(--color-accent-terracotta);">₹${minPurchase}</strong> or more.`;
  }

  // 4. Your Rewards Card
  const rewardCountEl = document.getElementById('available-rewards-count');
  if (rewardCountEl) rewardCountEl.innerText = customer.available_rewards || 0;

  const rewardRuleDisplay = document.getElementById('reward-rule-display');
  if (rewardRuleDisplay) rewardRuleDisplay.innerText = `${threshold} points = 1 ${rewardName}`;

  // Redeem Button State (Keep dark style matching Image 2!)
  const redeemBtn = document.getElementById('dash-redeem-btn');
  if (redeemBtn) {
    const isEligibleToRedeem = (customer.available_rewards > 0) || (customer.current_points >= threshold);
    if (isEligibleToRedeem) {
      redeemBtn.disabled = false;
      redeemBtn.className = 'btn btn-dark';
      redeemBtn.innerText = customer.available_rewards > 0
        ? `🎁 CLAIM FREE PIZZA (${customer.available_rewards})`
        : '🎁 REDEEM FREE PIZZA';
    } else {
      redeemBtn.disabled = true;
      redeemBtn.className = 'btn btn-dark';
      redeemBtn.innerText = '🔒 REDEEM';
    }
  }

  // How It Works Text Updates
  const step1Title = document.getElementById('step-1-title');
  const step1Sub = document.getElementById('step-1-sub');
  const step2Title = document.getElementById('step-2-title');
  const step2Sub = document.getElementById('step-2-sub');

  if (step1Title) step1Title.innerHTML = `1 ORDER = <span class="highlight-orange">${pointsEarned} POINTS</span>`;
  if (step1Sub) step1Sub.innerText = `Earn ${pointsEarned} points on every eligible order of ₹${minPurchase} or more.`;
  if (step2Title) step2Title.innerHTML = `${threshold} POINTS = <span class="highlight-orange">${rewardName.toUpperCase()}</span>`;
  if (step2Sub) step2Sub.innerText = `Redeem ${threshold} points for a ${rewardName}.`;
}

function updateWheelSlices(currentPoints, threshold) {
  const slices = document.querySelectorAll('.wheel-slice');
  if (!slices || slices.length === 0) return;

  const totalSlices = slices.length; // 5 slices
  const pointsPerSlice = threshold / totalSlices; // 500 / 5 = 100 points per slice
  const activeSlicesCount = Math.min(totalSlices, Math.floor(currentPoints / pointsPerSlice));

  slices.forEach((slice, idx) => {
    if (idx < activeSlicesCount) {
      slice.setAttribute('fill', '#9BB496'); // Sage green filled slice for earned points
    } else {
      slice.setAttribute('fill', '#D4C6B1'); // Cream/beige unearned slice
    }
  });
}

function setupRedeemModal() {
  const redeemModal = document.getElementById('redeem-modal');
  const openBtn = document.getElementById('dash-redeem-btn');
  const cancelBtn = document.getElementById('modal-cancel-btn');
  const confirmBtn = document.getElementById('modal-confirm-btn');

  openBtn?.addEventListener('click', (e) => {
    e.stopPropagation();
    if (!openBtn.disabled) {
      const customer = JSON.parse(sessionStorage.getItem('slicestation_customer') || '{}');
      const rules = JSON.parse(sessionStorage.getItem('slicestation_rules') || '{}');
      const modalDesc = document.getElementById('redeem-modal-desc');
      if (modalDesc) {
        if (customer.available_rewards > 0) {
          modalDesc.innerText = `You have ${customer.available_rewards} free pizza reward(s) available! Claim 1 free regular pizza voucher now.`;
        } else {
          modalDesc.innerText = `This will deduct ${rules.reward_threshold || 500} points from your balance to claim 1 free regular pizza voucher.`;
        }
      }
      redeemModal?.classList.add('active');
    }
  });

  cancelBtn?.addEventListener('click', (e) => {
    e.stopPropagation();
    redeemModal?.classList.remove('active');
  });

  confirmBtn?.addEventListener('click', async (e) => {
    e.preventDefault();
    e.stopPropagation();

    const customer = JSON.parse(sessionStorage.getItem('slicestation_customer') || '{}');
    
    try {
      confirmBtn.disabled = true;
      confirmBtn.innerText = 'Redeeming...';

      const data = await ApiService.request('/customer/redeem', {
        method: 'POST',
        body: JSON.stringify({ customer_id: customer.customer_id })
      });

      // 1. Hide confirmation modal
      redeemModal?.classList.remove('active');

      // 2. Update local customer & UI (e.g., deducts 1 reward count)
      sessionStorage.setItem('slicestation_customer', JSON.stringify(data.customer));
      sessionStorage.setItem('slicestation_rules', JSON.stringify(data.rules));

      renderDashboardUI(data.customer, data.rules);

      if (typeof triggerPartyPopper === 'function') {
        triggerPartyPopper();
      }
      ApiService.showToast(data.message || '🎉 Free Pizza Reward Redeemed Successfully!', 'success');

    } catch (error) {
      ApiService.showToast(error.message || 'Failed to redeem reward', 'error');
    } finally {
      confirmBtn.disabled = false;
      confirmBtn.innerText = 'REDEEM NOW';
    }
  });
}

/* High-Performance Lightweight Party Popper Confetti Blast */
function triggerPartyPopper() {
  document.querySelector('.party-popper-container')?.remove();

  const colors = ['#D25427', '#143017', '#9BB496', '#C85A28', '#FFD700', '#FF4500'];
  const emojis = ['🎉', '🍕', '✨', '⭐'];
  const particleCount = 35;

  const container = document.createElement('div');
  container.className = 'party-popper-container';
  document.body.appendChild(container);

  const particles = [];
  const startX = window.innerWidth / 2;
  const startY = window.innerHeight / 3;

  for (let i = 0; i < particleCount; i++) {
    const p = document.createElement('div');
    const isEmoji = Math.random() < 0.3;

    p.className = 'confetti-particle';
    if (isEmoji) {
      p.innerText = emojis[Math.floor(Math.random() * emojis.length)];
      p.style.fontSize = (16 + Math.random() * 14) + 'px';
    } else {
      p.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
      p.style.width = (8 + Math.random() * 8) + 'px';
      p.style.height = (8 + Math.random() * 10) + 'px';
      p.style.borderRadius = Math.random() > 0.5 ? '50%' : '2px';
    }

    p.style.position = 'absolute';
    p.style.left = '0px';
    p.style.top = '0px';
    p.style.pointerEvents = 'none';

    container.appendChild(p);

    const angle = (Math.random() * 360) * (Math.PI / 180);
    const speed = 6 + Math.random() * 14;

    particles.push({
      element: p,
      x: startX,
      y: startY,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed - 3,
      gravity: 0.35,
      opacity: 1,
      rotation: Math.random() * 360,
      rotSpeed: (Math.random() - 0.5) * 12
    });
  }

  function updateConfetti() {
    let aliveCount = 0;

    particles.forEach(p => {
      if (p.opacity > 0) {
        p.x += p.vx;
        p.y += p.vy;
        p.vy += p.gravity;
        p.opacity -= 0.015;
        p.rotation += p.rotSpeed;

        p.element.style.transform = `translate3d(${p.x}px, ${p.y}px, 0) rotate(${p.rotation}deg)`;
        p.element.style.opacity = p.opacity;
        aliveCount++;
      } else if (p.element.parentNode) {
        p.element.remove();
      }
    });

    if (aliveCount > 0) {
      requestAnimationFrame(updateConfetti);
    } else {
      container.remove();
    }
  }

  requestAnimationFrame(updateConfetti);
}

function animateValue(element, start, end, duration) {
  if (!element) return;
  let startTimestamp = null;
  const step = (timestamp) => {
    if (!startTimestamp) startTimestamp = timestamp;
    const progress = Math.min((timestamp - startTimestamp) / duration, 1);
    element.innerText = Math.floor(progress * (end - start) + start);
    if (progress < 1) {
      window.requestAnimationFrame(step);
    }
  };
  window.requestAnimationFrame(step);
}
