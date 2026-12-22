(() => {
  const navTabs = document.querySelectorAll(".nav-tab");
  const views = {
    store: document.getElementById("view-store"),
    bundle: document.getElementById("view-bundle"),
    orders: document.getElementById("view-orders"),
    admin: document.getElementById("view-admin"),
  };

  const productsGrid = document.getElementById("products-grid");
  const catPills = document.querySelectorAll(".pill");
  const searchInput = document.getElementById("search-input");
  const brandFilter = document.getElementById("brand-filter");
  const sortSelect = document.getElementById("sort-select");

  const cartOpenBtn = document.getElementById("cart-open-btn");
  const cartCloseBtn = document.getElementById("cart-close-btn");
  const cartOverlay = document.getElementById("cart-overlay");
  const cartDrawer = document.getElementById("cart-drawer");
  const cartBadge = document.getElementById("cart-badge");
  const cartItemsEl = document.getElementById("cart-items");
  const cartSubtotalEl = document.getElementById("cart-subtotal");
  const cartDiscountEl = document.getElementById("cart-discount");
  const cartTotalEl = document.getElementById("cart-total");
  const comboNote = document.getElementById("combo-note");
  const customerNameInput = document.getElementById("customer-name");
  const checkoutBtn = document.getElementById("checkout-btn");

  const bundleMice = document.getElementById("bundle-mice");
  const bundlePads = document.getElementById("bundle-pads");
  const bundleKbs = document.getElementById("bundle-kbs");
  const bundleOld = document.getElementById("bundle-old");
  const bundleTotal = document.getElementById("bundle-total");
  const bundleSave = document.getElementById("bundle-save");
  const addBundleBtn = document.getElementById("add-bundle-btn");

  const ordersList = document.getElementById("orders-list");
  const adminForm = document.getElementById("admin-form");
  const toastEl = document.getElementById("toast");

  const modal = document.getElementById("product-modal");
  const modalCloseBtn = document.getElementById("modal-close-btn");
  const mImg = document.getElementById("m-img");
  const mBrand = document.getElementById("m-brand");
  const mTitle = document.getElementById("m-title");
  const mRating = document.getElementById("m-rating");
  const mSummary = document.getElementById("m-summary");
  const mSpecs = document.getElementById("m-specs");
  const mPrice = document.getElementById("m-price");
  const mAddBtn = document.getElementById("m-add-btn");

  let activeCat = "All";
  let allProducts = [];
  let selectedBundle = { Mice: null, Mousepads: null, Keyboards: null };
  let activeModalProduct = null;
  let searchTimer = null;
  let toastTimer = null;

  const fmt = (n) => `₹${Number(n || 0).toLocaleString("en-IN")}`;

  function showToast(msg, isError = false) {
    toastEl.textContent = msg;
    toastEl.classList.toggle("error", isError);
    toastEl.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.add("hidden"), 3000);
  }

  function switchTab(target) {
    navTabs.forEach((t) => t.classList.toggle("active", t.dataset.tab === target));
    Object.entries(views).forEach(([k, el]) => el.classList.toggle("hidden", k !== target));
    if (target === "bundle") renderBundleBuilder();
    if (target === "orders") fetchOrders();
  }

  function openCart() {
    cartOverlay.classList.remove("hidden");
    cartDrawer.classList.remove("hidden");
  }

  function closeCart() {
    cartOverlay.classList.add("hidden");
    cartDrawer.classList.add("hidden");
  }

  function populateBrands(brands) {
    const prev = brandFilter.value;
    brandFilter.replaceChildren();
    const allOpt = document.createElement("option");
    allOpt.value = "All";
    allOpt.textContent = "All Brands";
    brandFilter.appendChild(allOpt);
    brands.forEach((b) => {
      const opt = document.createElement("option");
      opt.value = b;
      opt.textContent = b;
      brandFilter.appendChild(opt);
    });
    if ([...brandFilter.options].some((o) => o.value === prev)) {
      brandFilter.value = prev;
    }
  }

  function renderProducts(products) {
    productsGrid.replaceChildren();
    if (!products.length) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.textContent = "No peripherals match your filter.";
      productsGrid.appendChild(empty);
      return;
    }

    products.forEach((p) => {
      const card = document.createElement("article");
      card.className = "product-card";

      const media = document.createElement("div");
      media.className = "card-media";
      const img = document.createElement("img");
      img.src = p.image_url;
      img.alt = `${p.brand} ${p.name}`;
      img.loading = "lazy";
      const badge = document.createElement("span");
      badge.className = "card-badge";
      badge.textContent = p.badge;
      media.append(img, badge);
      media.addEventListener("click", () => openModal(p));

      const body = document.createElement("div");
      body.className = "card-body";

      const meta = document.createElement("div");
      meta.className = "meta-row";
      const bText = document.createElement("span");
      bText.textContent = `${p.brand} • ${p.category}`;
      const rText = document.createElement("span");
      rText.className = "rating";
      rText.textContent = `★ ${p.rating.toFixed(1)}`;
      meta.append(bText, rText);

      const h3 = document.createElement("h3");
      h3.textContent = p.name;

      const summary = document.createElement("p");
      summary.className = "card-summary";
      summary.textContent = p.summary;

      const chips = document.createElement("div");
      chips.className = "spec-chips";
      Object.values(p.specs).slice(0, 2).forEach((val) => {
        const span = document.createElement("span");
        span.className = "spec-chip";
        span.textContent = String(val);
        chips.appendChild(span);
      });

      const foot = document.createElement("div");
      foot.className = "card-foot";
      const price = document.createElement("span");
      price.className = "price";
      price.textContent = fmt(p.price_inr);

      const actions = document.createElement("div");
      actions.className = "card-actions";
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-sm add";
      addBtn.textContent = "+ Cart";
      addBtn.addEventListener("click", () => updateCart(p.id, 1));
      actions.appendChild(addBtn);

      if (p.is_custom) {
        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn-sm";
        delBtn.textContent = "✕";
        delBtn.title = "Delete custom product";
        delBtn.addEventListener("click", async () => {
          const res = await fetch(`/api/products/${p.id}`, { method: "DELETE" });
          const data = await res.json();
          if (res.ok) {
            renderCart(data.cart);
            populateBrands(data.brands);
            showToast("Custom product removed.");
            fetchProducts();
          }
        });
        actions.appendChild(delBtn);
      }

      foot.append(price, actions);
      body.append(meta, h3, summary, chips, foot);
      card.append(media, body);
      productsGrid.appendChild(card);
    });
  }

  function openModal(p) {
    activeModalProduct = p;
    mImg.src = p.image_url;
    mImg.alt = `${p.brand} ${p.name}`;
    mBrand.textContent = `${p.brand} • ${p.category}`;
    mTitle.textContent = p.name;
    mRating.textContent = `★ ${p.rating.toFixed(1)} / 5.0`;
    mSummary.textContent = p.summary;
    mPrice.textContent = fmt(p.price_inr);

    mSpecs.replaceChildren();
    Object.entries(p.specs).forEach(([k, v]) => {
      const box = document.createElement("div");
      box.className = "spec-box";
      const lbl = document.createElement("span");
      lbl.textContent = k;
      const val = document.createElement("strong");
      val.textContent = String(v);
      box.append(lbl, val);
      mSpecs.appendChild(box);
    });
    modal.classList.remove("hidden");
  }

  function renderCart(cart) {
    cartBadge.textContent = String(cart.count || 0);
    cartSubtotalEl.textContent = fmt(cart.subtotal_inr);
    cartDiscountEl.textContent = `-${fmt(cart.discount_inr)}`;
    cartTotalEl.textContent = fmt(cart.total_inr);
    comboNote.classList.toggle("hidden", !cart.combo_discount_active);

    cartItemsEl.replaceChildren();
    if (!cart.items.length) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.textContent = "Your cart is empty. Add a mouse, pad, or keyboard!";
      cartItemsEl.appendChild(empty);
      return;
    }

    cart.items.forEach((item) => {
      const row = document.createElement("div");
      row.className = "cart-item";

      const img = document.createElement("img");
      img.src = item.image_url;
      img.alt = item.name;

      const info = document.createElement("div");
      info.className = "cart-info";
      const h4 = document.createElement("h4");
      h4.textContent = item.name;
      const small = document.createElement("small");
      small.textContent = `${item.brand} • ${fmt(item.price_inr)}`;
      info.append(h4, small);

      const qty = document.createElement("div");
      qty.className = "qty-ctrl";
      const minus = document.createElement("button");
      minus.type = "button";
      minus.textContent = "−";
      minus.addEventListener("click", () => updateCart(item.product_id, -1));
      const num = document.createElement("span");
      num.textContent = String(item.qty);
      const plus = document.createElement("button");
      plus.type = "button";
      plus.textContent = "+";
      plus.addEventListener("click", () => updateCart(item.product_id, 1));
      qty.append(minus, num, plus);

      row.append(img, info, qty);
      cartItemsEl.appendChild(row);
    });
  }

  function updateBundleTotals() {
    const picks = Object.values(selectedBundle).filter(Boolean);
    const raw = picks.reduce((s, p) => s + p.price_inr, 0);
    const full = picks.length === 3;
    const discount = full ? Math.round(raw * 0.1) : 0;
    bundleOld.textContent = fmt(raw);
    bundleOld.classList.toggle("hidden", !full);
    bundleTotal.textContent = fmt(raw - discount);
    bundleSave.textContent = full ? `Save ${fmt(discount)} (10% OFF)` : `Pick ${3 - picks.length} more for 10% OFF`;
  }

  function renderBundleColumn(container, category) {
    container.replaceChildren();
    const list = allProducts.filter((p) => p.category === category);
    if (!selectedBundle[category] && list.length) selectedBundle[category] = list[0];

    list.forEach((p) => {
      const opt = document.createElement("div");
      opt.className = `bundle-option${selectedBundle[category]?.id === p.id ? " selected" : ""}`;
      const img = document.createElement("img");
      img.src = p.image_url;
      img.alt = p.name;
      const text = document.createElement("div");
      const name = document.createElement("strong");
      name.textContent = `${p.brand} ${p.name}`;
      const pr = document.createElement("span");
      pr.textContent = fmt(p.price_inr);
      text.append(name, pr);
      opt.append(img, text);
      opt.addEventListener("click", () => {
        selectedBundle[category] = p;
        renderBundleColumn(container, category);
        updateBundleTotals();
      });
      container.appendChild(opt);
    });
  }

  function renderBundleBuilder() {
    renderBundleColumn(bundleMice, "Mice");
    renderBundleColumn(bundlePads, "Mousepads");
    renderBundleColumn(bundleKbs, "Keyboards");
    updateBundleTotals();
  }

  function renderOrders(orders) {
    ordersList.replaceChildren();
    if (!orders.length) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.textContent = "No orders placed yet. Complete a checkout in the Cart!";
      ordersList.appendChild(empty);
      return;
    }
    orders.forEach((o) => {
      const card = document.createElement("article");
      card.className = "order-card";
      const left = document.createElement("div");
      const h3 = document.createElement("strong");
      h3.textContent = `${o.order_code} — ${o.customer_name}`;
      const items = document.createElement("div");
      items.className = "muted";
      items.style.fontSize = "0.86rem";
      items.textContent = o.items.map((i) => `${i.qty}× ${i.name}`).join(", ");
      left.append(h3, items);

      const right = document.createElement("div");
      right.style.textAlign = "right";
      const total = document.createElement("strong");
      total.style.fontSize = "1.12rem";
      total.textContent = fmt(o.total_inr);
      const disc = document.createElement("div");
      disc.className = "emerald";
      disc.style.fontSize = "0.78rem";
      disc.textContent = o.discount_inr > 0 ? `Saved ${fmt(o.discount_inr)}` : "Standard Order";
      right.append(total, disc);

      card.append(left, right);
      ordersList.appendChild(card);
    });
  }

  async function fetchProducts() {
    const params = new URLSearchParams({
      category: activeCat,
      brand: brandFilter.value,
      q: searchInput.value.trim(),
      sort: sortSelect.value,
    });
    const res = await fetch(`/api/products?${params.toString()}`);
    const data = await res.json();
    if (activeCat === "All" && brandFilter.value === "All" && !searchInput.value.trim()) {
      allProducts = data.products;
    }
    populateBrands(data.brands);
    renderProducts(data.products);
  }

  async function fetchOrders() {
    const res = await fetch("/api/orders");
    const data = await res.json();
    renderOrders(data.orders);
  }

  async function updateCart(productId, delta) {
    const res = await fetch("/api/cart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId, delta }),
    });
    const data = await res.json();
    if (!res.ok) return showToast(data.error || "Could not update cart.", true);
    renderCart(data.cart);
    if (delta > 0) showToast(data.cart.combo_discount_active ? "Added! 10% Full Setup discount unlocked!" : "Added to cart!");
  }

  navTabs.forEach((t) => t.addEventListener("click", () => switchTab(t.dataset.tab)));
  document.getElementById("shop-now-btn").addEventListener("click", () => {
    document.getElementById("catalog-anchor").scrollIntoView({ behavior: "smooth" });
  });
  document.getElementById("hero-bundle-btn").addEventListener("click", () => switchTab("bundle"));

  cartOpenBtn.addEventListener("click", openCart);
  cartCloseBtn.addEventListener("click", closeCart);
  cartOverlay.addEventListener("click", closeCart);

  modalCloseBtn.addEventListener("click", () => modal.classList.add("hidden"));
  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.classList.add("hidden");
  });
  mAddBtn.addEventListener("click", () => {
    if (activeModalProduct) {
      updateCart(activeModalProduct.id, 1);
      modal.classList.add("hidden");
    }
  });

  catPills.forEach((pill) => {
    pill.addEventListener("click", () => {
      activeCat = pill.dataset.cat;
      catPills.forEach((p) => p.classList.toggle("active", p === pill));
      fetchProducts();
    });
  });

  searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(fetchProducts, 180);
  });
  brandFilter.addEventListener("change", fetchProducts);
  sortSelect.addEventListener("change", fetchProducts);

  addBundleBtn.addEventListener("click", async () => {
    const ids = Object.values(selectedBundle).filter(Boolean).map((p) => p.id);
    const res = await fetch("/api/cart/bundle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_ids: ids }),
    });
    const data = await res.json();
    if (!res.ok) return showToast(data.error || "Could not add bundle.", true);
    renderCart(data.cart);
    showToast("Complete setup added with 10% OFF!");
    openCart();
  });

  checkoutBtn.addEventListener("click", async () => {
    const res = await fetch("/api/checkout", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ customer_name: customerNameInput.value.trim() }),
    });
    const data = await res.json();
    if (!res.ok) return showToast(data.error || "Checkout failed.", true);
    renderCart(data.cart);
    renderOrders(data.orders);
    closeCart();
    showToast(`Order ${data.order.order_code} confirmed!`);
    switchTab("orders");
  });

  adminForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      name: adminForm.name.value.trim(),
      brand: adminForm.brand.value.trim(),
      category: adminForm.category.value,
      price_inr: Number(adminForm.price_inr.value),
      badge: adminForm.badge.value.trim(),
      image_url: adminForm.image_url.value,
      spec_key: adminForm.spec_key.value.trim(),
      spec_val: adminForm.spec_val.value.trim(),
      summary: adminForm.summary.value.trim(),
    };
    const res = await fetch("/api/products", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) return showToast(data.error || "Could not publish product.", true);
    adminForm.reset();
    showToast(`Published ${data.product.brand} ${data.product.name}!`);
    activeCat = "All";
    brandFilter.value = "All";
    searchInput.value = "";
    catPills.forEach((p) => p.classList.toggle("active", p.dataset.cat === "All"));
    await fetchProducts();
    switchTab("store");
  });

  (async () => {
    const res = await fetch("/api/bootstrap");
    const data = await res.json();
    allProducts = data.products;
    populateBrands(data.brands);
    renderProducts(data.products);
    renderCart(data.cart);
    renderOrders(data.orders);
  })();
})();
