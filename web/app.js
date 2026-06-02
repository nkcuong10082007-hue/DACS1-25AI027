let adminComboSearch = "";
let editingCombo = null;
let selectedComboImage = "";
let currentCombos = [];
let currentUser = null;
let currentPage = "login";
let adminTab = "products";
let adminBookingSearch = "";
let adminUserSearch = "";
let adminOrderSearch = "";
let adminShopPetSearch = "";
let selectedProductImage = "";
let selectedShopPetImage = "";
let editingPet = null;
let editingShopPet = null;
let editingProduct = null;
let currentOrderTab = "Tất cả";
let currentBookingTab = "spa";
let currentBookingStatusTab = "Tất cả";
let editingUser = null;

let cartCount = 0;
let bookingCount = 0;

let adminSpaSearch = "";
let adminHotelSearch = "";
let editingSpaService = null;
let editingHotelRoom = null;
let currentSpaServices = [];
let currentHotelRooms = [];


const cats = [
  "Tất cả",
  "Thức ăn cho chó",
  "Thức ăn cho mèo",
  "Pate",
  "Sữa",
  "Bánh thưởng",
  "Phụ kiện",
  "Đồ chơi",
  "Chăm sóc",
  "Khác"
];

const orderStatus = [
  "Đang xử lý",
  "Đã xác nhận",
  "Đang giao",
  "Đã giao"
];

const bookingStatus = [
  "Chờ xác nhận",
  "Đã xác nhận",
  "Đã huỷ"
];

const symptoms = [
  "Bỏ ăn",
  "Mệt mỏi",
  "Rụng lông",
  "Ngứa da",
  "Ít vận động",
  "Nôn mửa",
  "Tiêu chảy",
  "Khó thở"
];

const spaServices = [
  {
    name: "Tắm gội",
    icon: "🛁",
    prices: { small: 80000, medium: 120000, large: 170000 }
  },
  {
    name: "Cắt móng",
    icon: "💅",
    prices: { small: 50000, medium: 70000, large: 90000 }
  },
  {
    name: "Tỉa lông",
    icon: "✂️",
    prices: { small: 120000, medium: 180000, large: 250000 }
  },
  {
    name: "Combo làm đẹp",
    icon: "✨",
    prices: { small: 220000, medium: 320000, large: 430000 }
  },
  {
    name: "Nhuộm tóc",
    icon: "🎨",
    prices: { small: 180000, medium: 260000, large: 360000 }
  },
  {
    name: "Kiểm tra da lông",
    icon: "🩺",
    prices: { small: 90000, medium: 120000, large: 160000 }
  }
];

const hotelRooms = [
  {
    name: "Phòng tiêu chuẩn",
    icon: "🏠",
    price: 120000,
    desc: "Không gian sạch, phù hợp gửi ngắn ngày"
  },
  {
    name: "Phòng VIP",
    icon: "🌟",
    price: 220000,
    desc: "Rộng hơn, theo dõi và chăm sóc riêng"
  },
  {
    name: "Phòng thú lớn",
    icon: "🏡",
    price: 300000,
    desc: "Dành cho thú cưng kích thước lớn"
  }
];

const q = selector => document.querySelector(selector);

function isGuest() {
  return !currentUser;
}

function displayUserName() {
  return currentUser?.username || "guest";
}

function requireLogin(message = "Bạn cần đăng nhập để sử dụng chức năng này") {
  if (!currentUser) {
    toast(message);
    go("login");
    return false;
  }

  return true;
}

const money = value => Number(value || 0).toLocaleString("vi-VN") + "đ";

const safe = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;",
  "<": "&lt;",
  ">": "&gt;",
  '"': "&quot;",
  "'": "&#039;"
}[char]));

function toast(message) {
  alert(message);
}

function setTitle(title, subtitle = "Quản lý chăm sóc thú cưng hiện đại") {
  q("#title").innerText = title;
  q("#subtitle").innerText = subtitle;
}

function closeModal() {
  q("#modal").classList.add("hidden");
}

function modal(html) {
  q("#modal-content").innerHTML = html;
  q("#modal").classList.remove("hidden");
}
function openComboImage(src, title) {
  modal(`
    <div class="combo-preview-modal">
      <div class="combo-preview-head">
        <h2>${safe(title)}</h2>
        <button class="primary gray" onclick="closeModal()">Đóng</button>
      </div>

      <img src="${src}" alt="${safe(title)}">
    </div>
  `);
}
function badgeStatus(status) {
  let className = "warn";

  if (status === "Đã huỷ") {
    className = "bad";
  }

  if (status === "Đã giao" || status === "Đã xác nhận") {
    className = "good";
  }

  return `<span class="badge ${className}">${safe(status)}</span>`;
}

function nav() {
  const items = [
    ["home", "🏠", "Trang chủ"],
    ["shop", "🛒", "Cửa hàng"],
    ["orders", "📦", "Đơn hàng"],
    ["pets", "🐶", "Thú cưng"],
    ["health", "🩺", "Kiểm tra pet"],
    ["spa", "✨", "Spa"],
    ["hotel", "🏨", "Hotel"],
    ["bookings", "📅", "Lịch đặt"]
  ];

  if (currentUser?.role === "admin") {
    items.push(["admin", "⚙️", "Quản trị"]);
  }

  if (currentUser) {
    items.push(["logout", "↪", "Đăng xuất"]);
  } else {
    items.push(["login", "🔐", "Đăng nhập"]);
  }

  q("#nav").innerHTML = items.map(([id, icon, label]) => `
    <button class="${id === currentPage ? "active" : ""}" onclick="go('${id}')">
      <span>${icon}</span>
      ${label}
    </button>
  `).join("");

  q("#who").innerHTML = `
    <div class="top-actions">
      <button class="mini-cart-btn cart-btn" onclick="go('cart')" title="Giỏ hàng">
          🛒 Giỏ hàng
          <span id="cartCountBadge" class="cart-badge ${cartCount > 0 ? "" : "hidden"}">${cartCount}</span>
        </button>

      <div class="user-pill">
        ${safe(displayUserName())}
      </div>
    </div>
  `;
    updateCartCount();
}

async function go(page) {
  currentPage = page;
  nav();

  if (page === "logout") {
    await pywebview.api.logout();
    currentUser = null;
    return go("home");
  }

  if (page === "login") return loginView();
  if (page === "register") return registerView();
  if (page === "forgot") return forgotView();

  if (page === "home") return homeView();
  if (page === "shop") return shopView();
  if (page === "pets") return petsView();

 const protectedPages = [
  "cart",
  "orders",
  "bookings",
  "admin"
];

  if (protectedPages.includes(page) && !currentUser) {
    return go("login");
  }

  if (page === "cart") return cartView();
  if (page === "orders") return ordersView();
  if (page === "health") return healthView();
  if (page === "spa") return spaView();
  if (page === "hotel") return hotelView();
  if (page === "bookings") return bookingsView();

  if (page === "admin") {
    if (currentUser?.role !== "admin") {
      toast("Bạn không có quyền quản trị");
      return go("home");
    }

    return adminView();
  }
}

function loginView() {
  setTitle("Đăng nhập", "Chào mừng bạn đến với PetCare Studio");

  q("#view").innerHTML = `
    <div class="login-wrap">
      <h2>Chào mừng trở lại</h2>
      <p class="muted">Đăng nhập để quản lý shop, spa và hotel.</p>

      <input id="u" placeholder="Tên đăng nhập">
      <input id="p" type="password" placeholder="Mật khẩu">

      <button class="primary" onclick="login()">Đăng nhập</button>

      <div class="login-links">
        <button type="button" onclick="go('forgot')">
          Quên mật khẩu?
        </button>

        <span>Chưa có tài khoản?</span>

        <button type="button" onclick="go('register')">
          Đăng ký thành viên
        </button>
      </div>
    </div>
  `;
}

async function login() {
  const result = await pywebview.api.login(q("#u").value, q("#p").value);

  if (!result.ok) {
    return toast(result.msg);
  }

  currentUser = result.user;
  go("home");
}

function registerView() {
  setTitle("Đăng ký", "Tạo tài khoản khách hàng mới");

  q("#view").innerHTML = `
    <div class="login-wrap">
      <h2>Tạo tài khoản</h2>
      <input id="ru" placeholder="Tên đăng nhập">
      <input id="rp" type="password" placeholder="Mật khẩu">
      <input id="rc" placeholder="Gmail hoặc SĐT">
      <input id="ra" placeholder="Địa chỉ">
      <button class="primary" onclick="register()">Đăng ký</button>
    </div>
  `;
}

async function register() {
  const result = await pywebview.api.register(
    q("#ru").value,
    q("#rp").value,
    q("#rc").value,
    q("#ra").value
  );

  toast(result.msg);

  if (result.ok) {
    go("login");
  }
}

function forgotView() {
  setTitle("Quên mật khẩu", "Đổi mật khẩu bằng username và contact");

  q("#view").innerHTML = `
    <div class="login-wrap">
      <h2>Đặt lại mật khẩu</h2>
      <input id="fu" placeholder="Tên đăng nhập">
      <input id="fc" placeholder="Gmail hoặc SĐT">
      <input id="fp" type="password" placeholder="Mật khẩu mới">
      <button class="primary" onclick="forgot()">Đổi mật khẩu</button>
    </div>
  `;
}

async function forgot() {
  const result = await pywebview.api.forgot_password(
    q("#fu").value,
    q("#fc").value,
    q("#fp").value
  );

  toast(result.msg);

  if (result.ok) {
    go("login");
  }
}

function comboImageUrl(combo, index) {
  return combo?.image_url || `../assets/combo/combo${(index % 3) + 1}.png`;
}

function comboAccentClass(index) {
  return ["combo-pink", "combo-mint", "combo-blue"][index % 3];
}

function comboTargetPage(combo) {
  return combo?.target_page === "hotel" ? "hotel" : "spa";
}

function comboFeatureIcon(feature) {
  const key = normalizeSearchText(feature);

  if (key.includes("tam")) return "🛁";
  if (key.includes("catmong") || key.includes("tia")) return "✂️";
  if (key.includes("luutru") || key.includes("phong")) return "🏠";
  if (key.includes("an")) return "🍖";
  if (key.includes("giam") || key.includes("camera")) return "📷";
  if (key.includes("khu")) return "🧴";

  return "🐾";
}

function openHomeComboImage(index) {
  const combo = currentCombos[index];

  if (!combo) {
    return;
  }

  openComboImage(comboImageUrl(combo, index), combo.label || combo.name || "Combo");
}

function todayIsoDate() {
  const now = new Date();
  const offsetMs = now.getTimezoneOffset() * 60000;

  return new Date(now.getTime() - offsetMs).toISOString().slice(0, 10);
}

function openComboBookingForm(index) {
  const combo = currentCombos[index];

  if (!combo) {
    return toast("Không tìm thấy combo");
  }

  if (!requireLogin("Vui lòng đăng nhập để đặt combo")) {
    return;
  }

  const kind = comboTargetPage(combo);

  modal(`
    <h2>Đặt lịch combo</h2>

    <div class="combo-booking-summary">
      <b>${safe(combo.label || "Combo")} - ${safe(combo.name)}</b>
      <div>${money(combo.price)}</div>
      <p class="muted">${kind === "spa" ? "Dịch vụ Spa" : "Dịch vụ Hotel"}</p>
    </div>

    <input id="comboBookingDate" type="date">

    <select id="comboPickupMethod" onchange="toggleComboPickupAddress()">
      <option value="Tự đưa qua">Tự đưa qua</option>
      <option value="Tới tận nhà đón">Tới tận nhà đón</option>
    </select>

    <textarea
      id="comboPickupAddress"
      class="hidden-address"
      placeholder="Nhập địa chỉ đón pet..."
    ></textarea>

    <button class="primary" onclick="saveComboBooking(${index})">
      Xác nhận đặt lịch
    </button>
  `);
}

function toggleComboPickupAddress() {
  const method = q("#comboPickupMethod")?.value;
  const address = q("#comboPickupAddress");

  if (!address) {
    return;
  }

  if (method === "Tới tận nhà đón") {
    address.classList.remove("hidden-address");
    address.focus();
  } else {
    address.classList.add("hidden-address");
  }
}

async function saveComboBooking(index) {
  const combo = currentCombos[index];

  if (!combo) {
    return toast("Không tìm thấy combo");
  }

  const kind = comboTargetPage(combo);
  const date = q("#comboBookingDate")?.value || "";
  const pickupMethod = q("#comboPickupMethod")?.value || "";
  const pickupAddress = q("#comboPickupAddress")?.value.trim() || "";

  if (!date) {
    return toast("Vui lòng chọn ngày hẹn");
  }

  if (pickupMethod === "Tới tận nhà đón" && !pickupAddress) {
    return toast("Vui lòng nhập địa chỉ đón pet");
  }

  const serviceName = [
    `${combo.label || "Combo"} - ${combo.name}`,
    pickupMethod ? `Hình thức: ${pickupMethod}` : "",
    pickupAddress ? `Địa chỉ đón: ${pickupAddress}` : ""
  ].filter(Boolean).join(" | ");

  try {
    const result = await pywebview.api.book_service(
      kind,
      serviceName,
      date,
      1,
      Number(combo.price || 0),
      ""
    );

    toast(result.ok ? "Đã đặt combo thành công" : result.msg);

    if (result.ok) {
      closeModal();
      currentBookingTab = kind;
      currentBookingStatusTab = "Chờ xác nhận";
      go("bookings");
    }
  } catch (error) {
    console.error(error);
    toast("Lỗi đặt combo: " + (error.message || error));
  }
}

function homeComboCard(combo, index) {
  const features = Array.isArray(combo.features) && combo.features.length
    ? combo.features.slice(0, 4)
    : ["Chăm sóc", "Dịch vụ", "Tiện ích", "PetCare"];

  return `
    <div class="clean-combo-card ${comboAccentClass(index)}">
      <div class="clean-combo-image" onclick="openHomeComboImage(${index})">
        <img src="${safe(comboImageUrl(combo, index))}" alt="${safe(combo.label || combo.name || "Combo")}">
      </div>

      <h3>${safe(combo.name)}</h3>

      <div class="clean-combo-icons">
        ${features.map(feature => `
          <div><span>${comboFeatureIcon(feature)}</span><p>${safe(feature)}</p></div>
        `).join("")}
      </div>

      <div class="clean-combo-bottom">
        <strong>${money(combo.price)}</strong>
        <button onclick="openComboBookingForm(${index})">🐾 Đặt combo</button>
      </div>
    </div>
  `;
}

function homeCombosSection(combos) {
  if (!Array.isArray(combos) || !combos.length) {
    return "";
  }

  return `
    <section class="hot-combo-section">
      <div class="section-head combo-title-modern">
        <h2>🔥 Combo hot</h2>
        <p>Chọn combo phù hợp để chăm sóc pet yêu của bạn</p>
      </div>

      <div class="clean-combo-grid">
        ${combos.map(homeComboCard).join("")}
      </div>
    </section>
  `;
}

async function homeView() {
  setTitle("", `Xin chào, ${displayUserName()}`);

  const [stats, combos] = await Promise.all([
  currentUser ? pywebview.api.stats() : Promise.resolve({}),
  pywebview.api.combos()
  ]);

  currentCombos = Array.isArray(combos) ? combos : [];

  q("#view").innerHTML = `
    <section class="hero hero-image-banner" onclick="go('shop')">
          <img
            class="home-banner-img"
            src="../assets/banner/pet-shop-banner.png"
            alt="PetCare banner"
          >
    </section>


    ${homeCombosSection(currentCombos)}
    ${currentUser?.role === "admin" ? `
      <br>
      <div class="grid">
        ${[
          ["👥", "Người dùng", stats.users],
          ["⏳", "Đơn chờ xử lý", stats.pending_orders],
          ["🗓️", "Booking chờ", stats.pending_bookings],
          ["💰", "Doanh thu", money(stats.revenue)],
          ["⚠️", "Sắp hết hàng", stats.low_stock]
        ].map(item => `
          <div class="card">
            <h3>${item[0]} ${item[1]}</h3>
            <div class="price">${item[2]}</div>
          </div>
        `).join("")}
      </div>
    ` : ""}
  `;
}

async function shopView() {
  setTitle("Cửa hàng", "Tìm kiếm, lọc danh mục và thêm vào giỏ");

  q("#view").innerHTML = `
    <div class="toolbar">
      <input id="kw" placeholder="Tìm sản phẩm">
      <select id="cat">
        ${cats.map(cat => `<option>${cat}</option>`).join("")}
      </select>
      <button class="primary" onclick="loadProducts()">Tìm</button>
    </div>
    <div id="productGrid" class="grid"></div>
  `;

  loadProducts();
}

async function loadProducts() {
  const products = await pywebview.api.products(
    q("#kw")?.value || "",
    q("#cat")?.value || "Tất cả"
  );

  q("#productGrid").innerHTML = products.length
    ? products.map(product => `
        <div class="card">
          ${product.image_url
            ? `<img class="product-img" src="${product.image_url}">`
            : `<div class="icon">🛍️</div>`
          }

          <h3>${safe(product.name)}</h3>
          <div class="price">${money(product.price)}</div>
          <p class="muted">${safe(product.category || "Khác")} • còn ${product.quantity}</p>

          <div class="row">
            <input class="small" id="qty-${product.id}" type="number" min="1" max="${product.quantity}" value="1">
            <button class="primary" onclick="addCart(${product.id})" ${product.quantity <= 0 ? "disabled" : ""}>
              Thêm
            </button>
          </div>
        </div>
      `).join("")
    : `<div class="empty">Không có sản phẩm.</div>`;
}

async function addCart(id) {
  const result = await pywebview.api.add_to_cart(
    id,
    document.getElementById("qty-" + id)?.value || 1
  );

  toast(result.msg);

  if (result.ok) {
    await updateCartCount();
  }
}

async function cartView() {
  if (!requireLogin("Vui lòng đăng nhập để xem giỏ hàng")) {
    return;
  }

  setTitle("Giỏ hàng", "Thanh toán có kiểm tra tồn kho");

  const items = await pywebview.api.cart();
  const profile = await pywebview.api.user_profile();
  const registeredAddress = (profile.address || "").trim();
  const total = items.reduce((sum, item) => sum + item.price * item.qty, 0);

  q("#view").innerHTML = items.length
    ? `
      <table class="table">
        <tr>
          <th>Sản phẩm</th>
          <th>Giá</th>
          <th>Số lượng</th>
          <th>Tạm tính</th>
        </tr>

        ${items.map(item => `
          <tr>
            <td>
              <b>${safe(item.name)}</b><br>
              <span class="muted">Còn ${item.stock}</span>
            </td>
            <td>${money(item.price)}</td>
            <td>
              <input type="number" min="0" max="${item.stock}" value="${item.qty}"
                     onchange="updateCart(${item.cart_id}, this.value)">
            </td>
            <td>${money(item.price * item.qty)}</td>
          </tr>
        `).join("")}
      </table>

      <div class="checkout-address-box">
        <h3>Địa chỉ giao hàng</h3>

        <label class="address-option">
          <input type="radio" name="shippingAddressType" value="registered" checked onchange="toggleShippingAddress()">
          <span>Dùng địa chỉ đã đăng ký</span>
        </label>

        <div class="registered-address">
          ${registeredAddress
            ? safe(registeredAddress)
            : `
              <textarea
                id="newRegisteredAddress"
                placeholder="Tài khoản chưa có địa chỉ đăng ký, nhập địa chỉ để lưu vào tài khoản..."
              ></textarea>
            `
          }
        </div>

        <label class="address-option">
          <input type="radio" name="shippingAddressType" value="other" onchange="toggleShippingAddress()">
          <span>Giao đến địa chỉ khác</span>
        </label>

        <textarea
          id="otherShippingAddress"
          class="hidden-address"
          placeholder="Nhập địa chỉ giao hàng khác..."
        ></textarea>

        <input type="hidden" id="registeredShippingAddress" value="${safe(registeredAddress)}">
      </div>

      <h2>Tổng: ${money(total)}</h2>
      <button class="primary green" onclick="checkout()">Thanh toán</button>
    `
    : `<div class="empty">Giỏ hàng trống.</div>`;

  toggleShippingAddress();
}

async function updateCart(id, qty) {
  const result = await pywebview.api.update_cart(id, qty);

  if (result?.ok !== false) {
    await updateCartCount();
  }

  cartView();
}

async function updateCartCount() {
  if (!currentUser) {
    cartCount = 0;
  } else {
    try {
      cartCount = await pywebview.api.cart_count();
    } catch (error) {
      console.error(error);
      cartCount = 0;
    }
  }

  const badge = q("#cartCountBadge");

  if (badge) {
    badge.innerText = cartCount;
    badge.classList.toggle("hidden", cartCount <= 0);
  }
}

async function checkout() {
  const type = document.querySelector("input[name='shippingAddressType']:checked")?.value;
  const registeredAddress = q("#registeredShippingAddress")?.value.trim() || "";
  const newRegisteredAddress = q("#newRegisteredAddress")?.value.trim() || "";
  const otherAddress = q("#otherShippingAddress")?.value.trim() || "";

  const shippingAddress = type === "other"
    ? otherAddress
    : (registeredAddress || newRegisteredAddress);
  const saveAsRegisteredAddress = type === "registered" && !registeredAddress && Boolean(newRegisteredAddress);

  if (!shippingAddress) {
    toast("Vui lòng chọn hoặc nhập địa chỉ giao hàng");
    return;
  }

  if (!confirm(`Xác nhận thanh toán và giao đến địa chỉ:\n${shippingAddress}`)) {
    return;
  }

  const result = await pywebview.api.checkout(shippingAddress, saveAsRegisteredAddress);
  toast(result.msg);

  if (result.ok) {
    ordersView();
  }
}

function toggleShippingAddress() {
  const type = document.querySelector("input[name='shippingAddressType']:checked")?.value;
  const textarea = q("#otherShippingAddress");
  const newRegisteredAddress = q("#newRegisteredAddress");

  if (newRegisteredAddress) {
    if (type === "registered") {
      newRegisteredAddress.classList.remove("hidden-address");
      newRegisteredAddress.focus();
    } else {
      newRegisteredAddress.classList.add("hidden-address");
    }
  }

  if (textarea) {
    if (type === "other") {
      textarea.classList.remove("hidden-address");
      textarea.focus();
    } else {
      textarea.classList.add("hidden-address");
    }
  }
}

async function ordersView() {
  setTitle("Đơn hàng", "Theo dõi đơn hàng theo trạng thái");

  const orders = await pywebview.api.orders();
  const filteredOrders = filterUserOrdersByStatus(orders, currentOrderTab);

  q("#view").innerHTML = `
    <div class="order-tabs">
      ${["Tất cả", "Đang xử lý", "Đã xác nhận", "Đang giao", "Đã giao"].map(tab => `
        <button
          class="${currentOrderTab === tab ? "active" : ""}"
          onclick="setOrderTab('${tab}')"
        >
          ${tab}
        </button>
      `).join("")}
    </div>

    <div class="admin-count">
      Đang hiển thị ${filteredOrders.length}/${orders.length} đơn hàng
    </div>

    ${filteredOrders.length
      ? filteredOrders.map(order => `
          <div class="card user-order-card ${orderStatusClass(order.status)}">
            <div class="order-image-col">
              ${(order.items || []).map(item => `
                ${item.image_url
                  ? `<img class="order-product-img" src="${item.image_url}">`
                  : `<div class="order-product-placeholder">🛍️</div>`
                }
              `).join("")}
            </div>

            <div class="order-info-col">
              ${badgeStatus(order.status)}

              <h3>Đơn #${order.id}</h3>
              <p class="muted">${safe(order.created_at)}</p>

              <div class="price">${money(order.total)}</div>

              <div class="order-detail-list">
                ${(order.items || []).map(item => `
                  <p>${safe(item.name)} x ${item.qty} - ${money(item.price)}</p>
                `).join("")}
              </div>

              ${order.status === "Đang xử lý"
                ? `<button class="primary red" onclick="cancelOrder(${order.id})">Hủy đơn</button>`
                : ""
              }
            </div>
          </div>
        `).join("")
      : `<div class="empty">Không có đơn hàng trong trạng thái này.</div>`
    }
  `;
}

function setOrderTab(tab) {
  currentOrderTab = tab;
  ordersView();
}

function filterUserOrdersByStatus(orders, status) {
  if (status === "Tất cả") {
    return sortUserOrdersByStatus(orders);
  }

  return sortUserOrdersByStatus(
    orders.filter(order => order.status === status)
  );
}

function orderStatusRank(status) {
  const ranks = {
    "Đang xử lý": 1,
    "Đã xác nhận": 2,
    "Đang giao": 3,
    "Đã giao": 4
  };

  return ranks[status] || 99;
}

function sortUserOrdersByStatus(orders) {
  return [...orders].sort((a, b) => {
    const statusDiff = orderStatusRank(a.status) - orderStatusRank(b.status);

    if (statusDiff !== 0) {
      return statusDiff;
    }

    return Number(b.id) - Number(a.id);
  });
}

async function cancelOrder(id) {
  if (!confirm("Hủy đơn này?")) {
    return;
  }

  const result = await pywebview.api.cancel_order(id);
  toast(result.msg);
  ordersView();
}

async function petsView() {
  setTitle("Thú cưng", "Danh sách thú cưng của shop");

  const pets = await pywebview.api.shop_pets("");

  q("#view").innerHTML = `
    <div class="shop-pet-grid public-shop-pet-grid">
      ${pets.length ? pets.map(pet => `
        <div class="public-shop-pet-card">
        <div class="public-shop-pet-image clickable-shop-pet" onclick="openShopPetDetail(${pet.id})">
            ${pet.image_url
              ? `<img src="${pet.image_url}" alt="${safe(pet.name)}">`
              : `<div class="shop-pet-placeholder">🐾</div>`
            }
          </div>

          <div class="public-shop-pet-body">
            <h3>${safe(pet.name)}</h3>
            <div class="public-shop-pet-price">Giá: Liên hệ</div>
          </div>
        </div>
      `).join("") : `
        <div class="empty">Chưa có thú cưng nào trong shop.</div>
      `}
    </div>
  `;
}

async function openShopPetDetail(petId) {
  const pet = await pywebview.api.shop_pet_detail(petId);

  if (!pet) {
    toast("Không tìm thấy thú cưng");
    return;
  }

  setTitle(pet.name, "Thông tin chi tiết thú cưng của shop");

  q("#view").innerHTML = `
    <button class="primary gray shop-pet-back-btn" onclick="petsView()">← Quay lại</button>

    <div class="shop-pet-detail">
      <div class="shop-pet-detail-image">
        ${pet.image_url
          ? `<img src="${pet.image_url}" alt="${safe(pet.name)}">`
          : `<div class="shop-pet-placeholder">🐾</div>`
        }
      </div>

      <div class="shop-pet-detail-info">
        <h2>${safe(pet.name)}</h2>
        <div class="public-shop-pet-price">Giá: Liên hệ</div>
        <p>${safe(pet.description || "Chưa có mô tả.")}</p>
      </div>
    </div>
  `;
}

function searchShopPets() {
  adminShopPetSearch = q("#shopPetSearch")?.value || "";
  petsView();
}

function clearShopPetSearch() {
  adminShopPetSearch = "";
  petsView();
}

async function chooseShopPetImage() {
  const result = await pywebview.api.choose_image("shop_pets");

  if (!result.ok) {
    return toast(result.msg);
  }

  selectedShopPetImage = result.path;
  q("#shopPetImagePreview").innerHTML = `<img class="shop-pet-form-img" src="${result.url}">`;
}

function shopPetForm(pet = null) {
  editingShopPet = pet;
  selectedShopPetImage = pet?.image || "";

  modal(`
    <h2>${pet ? "Sửa" : "Thêm"} thú cưng của shop</h2>
    <div id="shopPetImagePreview">
      ${pet?.image_url ? `<img class="shop-pet-form-img" src="${pet.image_url}">` : ""}
    </div>

    <button class="primary gray" onclick="chooseShopPetImage()">Chọn ảnh</button>

    <input id="shopPetName" placeholder="Tên thú cưng" value="${safe(pet?.name || "")}">
    <textarea id="shopPetDescription" placeholder="Mô tả thú cưng">${safe(pet?.description || "")}</textarea>

    <button class="primary" onclick="saveShopPet()">Lưu thú cưng</button>
  `);
}

async function saveShopPet() {
  const result = await pywebview.api.admin_save_shop_pet(
    editingShopPet?.id || null,
    q("#shopPetName").value,
    q("#shopPetDescription").value,
    selectedShopPetImage
  );

  toast(result.msg);

  if (result.ok) {
    closeModal();
    petsView();
  }
}

async function deleteShopPet(id) {
  if (!confirm("Xóa thú cưng này khỏi shop?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_shop_pet(id);
  toast(result.msg);

  if (result.ok) {
    petsView();
  }
}

async function healthView() {
  setTitle("Trợ lý chăm sóc pet", "Kiểm tra nhanh triệu chứng và lưu lịch sử");

  const history = await pywebview.api.health_history();

  q("#view").innerHTML = `
    <div class="health-layout">
      <div class="health-panel">
        <h2>Thông tin kiểm tra</h2>

        <div class="health-form-grid">
          <input id="healthPet" placeholder="Nhập tên thú cưng">
          <input id="healthWeight" type="number" min="0.1" step="0.1" placeholder="Cân nặng kg">
          <input id="healthAge" type="number" min="0" placeholder="Tuổi">
        </div>

        <div class="health-symptom-grid">
          ${symptoms.map(symptom => `
            <label class="health-check">
              <input type="checkbox" value="${symptom}">
              <span>${symptom}</span>
            </label>
          `).join("")}
        </div>

        <button class="primary health-main-btn" onclick="analyzeHealth()">
          Kiểm tra ngay
        </button>
      </div>

      <div id="healthResultBox" class="health-result-box">
        <div class="health-empty-state">
          <div class="health-empty-icon">🩺</div>
          <h3>Chưa có kết quả</h3>
          <p>Nhập thông tin pet và chọn triệu chứng để kiểm tra nhanh.</p>
        </div>
      </div>
    </div>

    <div class="health-history-head">
      <h2>Lịch sử kiểm tra</h2>
    </div>

    <div class="health-history-grid">
      ${history.length ? history.map(item => `
        <div class="health-history-card ${healthLevelClass(item.level)}">
          <div class="health-history-top">
            <span>${safe(item.date || "")}</span>
            <b>${healthLevelLabel(item.level)}</b>
          </div>

          <h3>${safe(item.pet_name)}</h3>

          <p class="muted">
            ${item.weight}kg • ${item.age} tuổi
          </p>

          <p>${safe(item.symptoms || "")}</p>

          <pre>${safe(item.result || "")}</pre>
        </div>
      `).join("") : `
        <div class="empty">Chưa có lịch sử kiểm tra.</div>
      `}
    </div>
  `;
}

function fillHealthPet() {
  const option = q("#healthPet")?.selectedOptions?.[0];

  if (!option) {
    return;
  }

  q("#healthWeight").value = option.dataset.weight || "";
  q("#healthAge").value = option.dataset.age || "";
}

async function analyzeHealth() {
  const selected = [...document.querySelectorAll(".health-check input:checked")]
    .map(item => item.value);

  const result = await pywebview.api.analyze_health(
    q("#healthPet").value,
    q("#healthWeight").value,
    q("#healthAge").value,
    selected
  );

  toast(result.msg);

  if (!result.ok) {
    return;
  }

  q("#healthResultBox").innerHTML = `
    <div class="health-result-card ${healthLevelClass(result.level)}">
      <div class="health-result-status">
        <span>${healthLevelIcon(result.level)}</span>
        <div>
          <p>Mức độ</p>
          <h2>${safe(result.level_label)}</h2>
        </div>
      </div>

      <div class="health-suggestion-list">
        <h3>Gợi ý chăm sóc</h3>

        ${(result.suggestions || []).map(item => `
          <p>• ${safe(item)}</p>
        `).join("")}
      </div>

      ${(result.services || []).length ? `
        <div class="health-service-actions">
          <h3>Dịch vụ phù hợp</h3>

          ${result.services.map(service => `
            <button class="primary" onclick="go('${service.page}')">
              ${safe(service.label)}
            </button>
          `).join("")}
        </div>
      ` : ""}
    </div>
  `;

  setTimeout(healthView, 900);
}
function weightTier(weight) {
  weight = Number(weight || 0);

  if (weight < 5) {
    return "small";
  }

  if (weight < 15) {
    return "medium";
  }

  return "large";
}
function spaServiceImage(service) {
  const name = normalizeSearchText(service.name);

 if (name.includes("tamgoi")) return "../assets/spa/tam_goi.png";
  if (name.includes("catmong")) return "../assets/spa/cat_mong.png";
  if (name.includes("tialong")) return "../assets/spa/cat_long.png";
  if (name.includes("combolamdep")) return "../assets/spa/lam_dep.png";
  if (name.includes("nhuomtoc")) return "../assets/spa/nhuom_toc.png";
  if (name.includes("kiemtradalong")) return "../assets/spa/kiemtradalong.png";

  return "../assets/spa/spa_banner.png";
}
function spaTierLabel(tier) {
  if (tier === "small") {
    return "Pet nhỏ";
  }

  if (tier === "medium") {
    return "Pet vừa";
  }

  return "Pet lớn";
}

function updateSpaPrices() {
  const weight = Number(q("#spaWeight")?.value || 0);
  const tier = weightTier(weight);

  currentSpaServices.forEach((service, index) => {
    const priceBox = q(`#spaPrice-${index}`);
    const tierBox = q(`#spaTier-${index}`);

    if (!priceBox || !tierBox) {
      return;
    }

    if (weight <= 0) {
      priceBox.innerText = "Nhập cân nặng để xem giá";
      tierBox.innerText = "Pet nhỏ: dưới 5kg • vừa: 5-15kg • lớn: trên 15kg";
      return;
    }

    const price = Number(service[`price_${tier}`] || 0);

    priceBox.innerText = money(price);
    tierBox.innerText = `${spaTierLabel(tier)} • ${weight}kg`;
  });
}
async function spaView() {
  setTitle("Spa", "Danh sách dịch vụ spa");

  const pets = currentUser ? await pywebview.api.pets() : [];
  currentSpaServices = await pywebview.api.spa_services();

  q("#view").innerHTML = `
    <div class="panel spa-booking-panel">
      <div class="row">
      <input
        id="spaWeight"
          type="number"
          min="0.1"
          step="0.1"
          placeholder="Nhập cân nặng pet"
          oninput="updateSpaPrices()"
        >

        <input id="spaDate" type="date">
      </div>
    </div>

    <br>

    <div class="grid service-list-grid">
      ${currentSpaServices.map((service, index) => `
        <div class="card spa-service-card">
          <div class="spa-card-image">
            ${spaServiceImage(service)
              ? `<img src="${spaServiceImage(service)}" alt="${safe(service.name)}">`
              : `<div class="icon">${safe(service.icon || "✨")}</div>`
            }
          </div>

          <h3>${safe(service.name)}</h3>

          <p class="muted">
            ${safe(service.description || "Giá thay đổi theo cân nặng")}
          </p>

          <div class="spa-dynamic-price" id="spaPrice-${index}">
            Nhập cân nặng để xem giá
          </div>

          <p class="muted spa-price-note" id="spaTier-${index}">
            Pet nhỏ: dưới 5kg • vừa: 5-15kg • lớn: trên 15kg
          </p>

          <button class="primary" onclick="bookSpa(${index})">Đặt lịch</button>
        </div>
      `).join("")}
    </div>
  `;



  updateSpaPrices();
}

async function bookSpa(index) {
   if (!requireLogin("Vui lòng đăng nhập để đặt lịch spa")) {
      return;
    }
  const service = currentSpaServices[index];

  if (!service) {
    return toast("Không tìm thấy dịch vụ spa");
  }

  const weight = Number(q("#spaWeight")?.value || 0);

  if (weight <= 0) {
    return toast("Vui lòng nhập cân nặng pet");
  }

  const tier = weightTier(weight);
  const total = Number(service[`price_${tier}`] || 0);

  const result = await pywebview.api.book_service(
    "spa",
    service.name,
    q("#spaDate")?.value || "",
    1,
    total,
    ""
  );

  toast(`${result.msg}${result.ok ? " - " + money(total) : ""}`);
}

async function hotelView() {
  setTitle("Hotel", "Danh sách phòng hotel thú cưng");

  const pets = currentUser ? await pywebview.api.pets() : [];
  currentHotelRooms = await pywebview.api.hotel_rooms();

  q("#view").innerHTML = `
    <div class="row">
      <input id="hotelDate" type="date">
      <input id="hotelDays" type="number" min="1" value="1">
    </div>

    <br>

    <div class="grid service-list-grid">
      ${currentHotelRooms.map((room, index) => `
        <div class="card hotel-room-card">
  <div class="hotel-room-cover">
    ${room.image_url
      ? `<img src="${room.image_url}" alt="${safe(room.name)}">`
      : `<div class="icon">${safe(room.icon || "🏨")}</div>`
    }
  </div>

  <h3>${safe(room.name)}</h3>

  <p>${safe(room.description || "")}</p>

  <div class="price">${money(room.price)}/ngày</div>

  <div class="hotel-room-actions">
    <button class="primary gray" onclick="openHotelReference(${index})">
      Xem phòng
    </button>

    <button class="primary green" onclick="bookHotel(${index})">
      Đặt phòng
    </button>
  </div>
</div>
      `).join("")}
    </div>
  `;
}
function openHotelReference(index) {
  const room = currentHotelRooms[index];

  if (!room) {
    return toast("Không tìm thấy phòng");
  }

  modal(`
    <div class="hotel-reference-modal">
      <div class="combo-preview-head">
        <h2>${safe(room.name)}</h2>
        <button class="primary gray" onclick="closeModal()">Đóng</button>
      </div>

      ${room.reference_image_url
        ? `<img src="${room.reference_image_url}" alt="${safe(room.name)}">`
        : `<div class="empty">Chưa có ảnh tham khảo cho phòng này.</div>`
      }
    </div>
  `);
}
async function bookHotel(index) {
  if (!requireLogin("Vui lòng đăng nhập để đặt phòng hotel")) {
      return;
    }
  const room = currentHotelRooms[index];

  if (!room) {
    return toast("Không tìm thấy phòng hotel");
  }

  const days = Number(q("#hotelDays").value || 1);
  const total = Number(room.price || 0) * days;

  const result = await pywebview.api.book_service(
    "hotel",
    room.name,
    q("#hotelDate").value,
    days,
    total,
    ""
  );

  toast(`${result.msg}${result.ok ? " - " + money(total) : ""}`);
}

async function bookingsView() {
  setTitle("Lịch đặt", "Spa và hotel đã đặt");

  const rows = await pywebview.api.bookings();
  const typeRows = rows.filter(booking => booking.type === currentBookingTab);
  const filteredRows = currentBookingStatusTab === "Tất cả"
    ? typeRows
    : typeRows.filter(booking => booking.status === currentBookingStatusTab);

  q("#view").innerHTML = `
    <div class="booking-tabs">
      <button
        class="${currentBookingTab === "spa" ? "active" : ""}"
        onclick="setBookingTab('spa')"
      >
        Spa
      </button>

      <button
        class="${currentBookingTab === "hotel" ? "active" : ""}"
        onclick="setBookingTab('hotel')"
      >
        Hotel
      </button>
    </div>

    <div class="booking-tabs booking-status-tabs">
      ${["Tất cả", ...bookingStatus].map(status => `
        <button
          class="${currentBookingStatusTab === status ? "active" : ""}"
          onclick="setBookingStatusTab('${status}')"
        >
          ${status}
        </button>
      `).join("")}
    </div>

    <div class="admin-count">
      Đang hiển thị ${filteredRows.length}/${typeRows.length} lịch ${currentBookingTab === "spa" ? "spa" : "hotel"}
    </div>

    ${filteredRows.length
      ? filteredRows.map(booking => `
          <div class="card booking-card ${bookingStatusClass(booking.status)}" style="margin-bottom:14px">
            ${badgeStatus(booking.status)}

            <h3>
              ${booking.type === "spa" ? "Spa" : "Hotel"}:
              ${safe(booking.service)}
            </h3>

            <p class="muted">
  Pet: ${safe(booking.pet_name || "-")}
  • Ngày hẹn: ${safe(booking.date)}
  • ${booking.days} ngày
</p>

${booking.pickup_method ? `
  <p class="muted">
    Hình thức: ${safe(booking.pickup_method)}
    ${booking.pickup_address ? `• Địa chỉ đón: ${safe(booking.pickup_address)}` : ""}
  </p>
` : ""}

            <div class="price">${money(booking.total)}</div>

            ${booking.status === "Chờ xác nhận"
              ? `<button class="primary red" onclick="cancelBooking(${booking.id})">Hủy lịch</button>`
              : ""
            }
          </div>
        `).join("")
      : `<div class="empty">Chưa có lịch ${currentBookingTab === "spa" ? "spa" : "hotel"} nào.</div>`
    }
  `;
}

function setBookingTab(tab) {
  currentBookingTab = tab;
  bookingsView();
}

function setBookingStatusTab(status) {
  currentBookingStatusTab = status;
  bookingsView();
}

async function cancelBooking(id) {
  if (!confirm("Hủy lịch này?")) {
    return;
  }

  const result = await pywebview.api.cancel_booking(id);
  toast(result.msg);
  bookingsView();
}

function adminTabs() {
  return `
    <div class="tabs">
      ${[
      ["products", "Sản phẩm"],
      ["orders", "Đơn hàng"],
      ["bookings", "Booking"],
      ["combos", "Combo"],
      ["shopPets", "Thú cưng shop"],
      ["spaAdmin", "Spa"],
      ["hotelAdmin", "Hotel"],
      ["users", "User"]
    ].map(tab => `
        <button class="${adminTab === tab[0] ? "active" : ""}"
                onclick="adminTab='${tab[0]}'; adminView()">
          ${tab[1]}
        </button>
      `).join("")}
    </div>
  `;
}

async function adminView() {
  setTitle("Quản trị", "Quản lý dữ liệu toàn hệ thống");

  q("#view").innerHTML = adminTabs() + `<div id="adminBody"></div>`;

  if (adminTab === "products") return adminProducts();
  if (adminTab === "orders") return adminOrders();
  if (adminTab === "bookings") return adminBookings();
  if (adminTab === "combos") return adminCombos();
  if (adminTab === "shopPets") return adminShopPets();
  if (adminTab === "spaAdmin") return adminSpaServices();
  if (adminTab === "hotelAdmin") return adminHotelRooms();
  if (adminTab === "users") return adminUsers();
}

async function adminProducts() {
  const products = await pywebview.api.products("", "Tất cả");

  q("#adminBody").innerHTML = `
    <div class="admin-product-tools">
      <button class="primary" onclick="productForm()">+ Thêm sản phẩm</button>

      <input
        id="adminProductSearch"
        class="admin-search-input"
        placeholder="Tìm theo tên sản phẩm, giá, tồn kho, danh mục..."
        onkeydown="if(event.key === 'Enter') filterAdminProducts()"
      >

      <button class="primary" onclick="filterAdminProducts()">Tìm</button>
      <button class="primary gray" onclick="clearAdminProductSearch()">Xóa lọc</button>
    </div>

    <div id="adminProductCount" class="admin-count"></div>

    <table class="table admin-products-table">
      <tr>
        <th>Sản phẩm</th>
        <th>Giá</th>
        <th>Tồn</th>
        <th>Danh mục</th>
        <th>Sửa</th>
        <th>Xóa</th>
      </tr>

      ${products.map(product => `
        <tr
          class="admin-product-row"
          data-name="${safe(product.name).toLowerCase()}"
          data-price="${String(product.price)}"
          data-stock="${String(product.quantity)}"
          data-category="${safe(product.category).toLowerCase()}"
        >
          <td>${safe(product.name)}</td>
          <td>${money(product.price)}</td>
          <td>${product.quantity}</td>
          <td>${safe(product.category)}</td>

          <td class="action-cell">
            <button class="primary purple action-btn" onclick='productForm(${JSON.stringify(product)})'>
              Sửa
            </button>
          </td>

          <td class="action-cell">
            <button class="primary red action-btn" onclick="deleteProduct(${product.id})">
              Xóa
            </button>
          </td>
        </tr>
      `).join("")}
    </table>
  `;

  updateAdminProductCount();
}

function normalizeSearchText(value) {
  return String(value || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[.,đ₫\s]/g, "");
}

function filterAdminProducts() {
  const keywordRaw = q("#adminProductSearch")?.value || ""; // lấy nội dung người dùng nhập trong ô search
  const keyword = normalizeSearchText(keywordRaw);
  const rows = [...document.querySelectorAll(".admin-product-row")]; // lấy tất cả dòng sản phẩm trong bảng admin

  rows.forEach(row => {
    const source = normalizeSearchText([
      row.dataset.name,
      row.dataset.price,
      row.dataset.stock,
      row.dataset.category
    ].join(" "));

    row.style.display = source.includes(keyword) ? "" : "none";
  });

  updateAdminProductCount();
}

function clearAdminProductSearch() {
  const input = q("#adminProductSearch");

  if (input) {
    input.value = "";
  }

  document.querySelectorAll(".admin-product-row").forEach(row => {
    row.style.display = "";
  });

  updateAdminProductCount();
}

function updateAdminProductCount() {
  const rows = [...document.querySelectorAll(".admin-product-row")];
  const visible = rows.filter(row => row.style.display !== "none").length;
  const count = q("#adminProductCount");

  if (count) {
    count.innerText = `Đang hiển thị ${visible}/${rows.length} sản phẩm`;
  }
}


async function chooseProductImage() {
  const result = await pywebview.api.choose_image("products");

  if (!result.ok) {
    return toast(result.msg);
  }

  selectedProductImage = result.path;
  q("#productImagePreview").innerHTML = `<img class="product-img" src="${result.url}">`;
}

function productForm(product = null) {
  editingProduct = product;
  selectedProductImage = product?.image || "";

  modal(`
    <h2>${product ? "Sửa" : "Thêm"} sản phẩm</h2>

    <div id="productImagePreview">
      ${product?.image_url ? `<img class="product-img" src="${product.image_url}">` : ""}
    </div>

    <button class="primary gray" onclick="chooseProductImage()">Chọn ảnh</button>

    <input id="pn" placeholder="Tên" value="${safe(product?.name || "")}">
    <input id="pp" type="number" placeholder="Giá" value="${product?.price || ""}">
    <input id="pq" type="number" placeholder="Tồn kho" value="${product?.quantity || ""}">

    <select id="pc">
      ${cats.filter(cat => cat !== "Tất cả").map(cat => `
        <option ${product?.category === cat ? "selected" : ""}>${cat}</option>
      `).join("")}
    </select>

    <button class="primary" onclick="saveProduct()">Lưu</button>
  `);
}

async function saveProduct() {
  const result = await pywebview.api.admin_save_product(
    editingProduct?.id || null,
    q("#pn").value,
    q("#pp").value,
    q("#pq").value,
    q("#pc").value,
    selectedProductImage
  );

  toast(result.msg);

  if (result.ok) {
    closeModal();
    adminProducts();
  }
}

async function deleteProduct(id) {
  if (!confirm("Xóa sản phẩm?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_product(id);
  toast(result.msg);
  adminProducts();
}

async function adminOrders() {
  const orders = await pywebview.api.admin_orders();
  const sortedOrders = sortOrdersByStatus(orders);
  const filteredOrders = filterOrdersByKeyword(sortedOrders, adminOrderSearch);

  q("#adminBody").innerHTML = `
    <div class="admin-order-tools">
      <input
        id="adminOrderSearch"
        class="admin-search-input"
        placeholder="Tìm theo khách, trạng thái, chi tiết đơn hàng..."
        value="${safe(adminOrderSearch)}"
        onkeydown="if(event.key === 'Enter') searchAdminOrders()"
      >

      <button class="primary" onclick="searchAdminOrders()">Tìm</button>
      <button class="primary gray" onclick="clearAdminOrderSearch()">Xóa lọc</button>
    </div>

    <div class="admin-count">
      Đang hiển thị ${filteredOrders.length}/${orders.length} đơn hàng
    </div>

    <table class="table admin-orders-table">
      <tr>
        <th>Đơn</th>
        <th>Khách</th>
        <th>SĐT</th>
        <th>Địa chỉ giao hàng</th>
        <th>Tổng</th>
        <th>Trạng thái</th>
        <th>Chi tiết</th>
        <th>Xóa</th>
      </tr>

      ${filteredOrders.map(order => `
        <tr class="order-row ${orderStatusClass(order.status)}">
          <td>
            #${order.id}<br>
            <span class="muted">${safe(order.created_at)}</span>
          </td>

          <td>${safe(order.username)}</td>
          <td>${safe(order.customer_contact || "-")}</td>

          <td class="shipping-address-cell">
              ${safe(order.shipping_address || "-")}
          </td>
          <td>${money(order.total)}</td>

          <td>
            <select
              class="order-status-select ${orderStatusClass(order.status)}"
              onchange="adminOrderStatus(${order.id}, this.value)"
            >
              ${orderStatus.map(status => `
                <option ${order.status === status ? "selected" : ""}>${status}</option>
              `).join("")}
            </select>
          </td>

          <td>
            ${(order.items || []).map(item => `
              ${safe(item.name)} x ${item.qty}
            `).join("<br>")}
          </td>

          <td class="action-cell">
            <button class="primary red action-btn" onclick="deleteAdminOrder(${order.id})">
              Xóa
            </button>
          </td>
        </tr>
      `).join("")}
    </table>
  `;
}

function orderStatusClass(status) {
  if (status === "Đang xử lý") {
    return "status-processing";
  }

  if (status === "Đã xác nhận") {
    return "status-confirmed";
  }

  if (status === "Đang giao") {
    return "status-shipping";
  }

  if (status === "Đã giao") {
    return "status-done";
  }

  //if (status === "Đã huỷ" || status === "Đã hủy") {
  //  return "status-cancelled";
  //}

  return "";
}

function orderStatusRank(status) {
  const ranks = {
    "Đang xử lý": 1,
    "Đã xác nhận": 2,
    "Đang giao": 3,
    "Đã giao": 4
  };

  return ranks[status] || 99;
}

function sortOrdersByStatus(orders) {
  return [...orders].sort((a, b) => {
    const statusDiff = orderStatusRank(a.status) - orderStatusRank(b.status);

    if (statusDiff !== 0) {
      return statusDiff;
    }

    return Number(b.id) - Number(a.id);
  });
}

function normalizeSearchText(value) {
  return String(value || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[.,đ₫\s]/g, "");
}

function filterOrdersByKeyword(orders, keywordRaw) {
  const keyword = normalizeSearchText(keywordRaw);

  if (!keyword) {
    return orders;
  }

  return orders.filter(order => {
    const detail = (order.items || [])
      .map(item => `${item.name} ${item.qty} ${item.price}`)
      .join(" ");

    const source = normalizeSearchText([
      order.id,
      order.username,
      order.total,
      order.status,
      order.created_at,
      detail
    ].join(" "));

    return source.includes(keyword);
  });
}

function searchAdminOrders() {
  adminOrderSearch = q("#adminOrderSearch")?.value || "";
  adminOrders();
}

function clearAdminOrderSearch() {
  adminOrderSearch = "";
  adminOrders();
}

async function deleteAdminOrder(orderId) {
  if (!confirm("Bạn có chắc muốn xóa đơn hàng này không?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_order(orderId);
  toast(result.msg);

  if (result.ok) {
    adminOrders();
  }
}

function orderStatusClass(status) {
 if (status === "Đang xử lý") {
    return "status-processing";
  }

  if (status === "Đã xác nhận") {
    return "status-confirmed";
  }

  if (status === "Đang giao") {
    return "status-shipping";
  }

  if (status === "Đã giao") {
    return "status-done";
  }

  if (status === "Đã huỷ" || status === "Đã hủy") {
    return "status-cancelled";
  }

  return "";
}

async function adminOrderStatus(id, status) {
  const result = await pywebview.api.admin_update_order_status(id, status);
  toast(result.msg);
  adminOrders();
}

async function adminBookings() {
  const bookings = await pywebview.api.admin_bookings();
  const sortedBookings = sortBookingsByStatus(bookings);
  const filteredBookings = filterBookingsByKeyword(sortedBookings, adminBookingSearch);

  q("#adminBody").innerHTML = `
    <div class="admin-booking-tools">
      <input
        id="adminBookingSearch"
        class="admin-search-input"
        placeholder="Tìm theo loại phòng, dịch vụ, khách đặt, trạng thái, giá tiền..."
        value="${safe(adminBookingSearch)}"
        onkeydown="if(event.key === 'Enter') searchAdminBookings()"
      >

      <button class="primary" onclick="searchAdminBookings()">Tìm</button>
      <button class="primary gray" onclick="clearAdminBookingSearch()">Xóa lọc</button>
    </div>

    <div class="admin-count">
      Đang hiển thị ${filteredBookings.length}/${bookings.length} booking
    </div>

    <table class="table admin-bookings-table">
      <tr>
        <th>Lịch</th>
        <th>Khách</th>
        <th>Pet</th>
        <th>Tổng</th>
        <th>Trạng thái</th>
        <th>Xóa</th>
      </tr>

      ${filteredBookings.map(booking => `
        <tr class="booking-row ${bookingStatusClass(booking.status)}">
          <td>
            #${booking.id} ${safe(booking.type)}<br>
            ${safe(booking.service)}<br>
            <span class="muted">${safe(booking.date)}</span>
          </td>

          <td>${safe(booking.username)}</td>

          <td>${safe(booking.pet_name || "-")}</td>

          <td>${money(booking.total)}</td>

          <td>
            <select
              class="booking-status-select ${bookingStatusClass(booking.status)}"
              onchange="adminBookingStatus(${booking.id}, this.value)"
            >
              ${bookingStatus.map(status => `
                <option ${booking.status === status ? "selected" : ""}>${status}</option>
              `).join("")}
            </select>
          </td>

          <td class="action-cell">
            <button class="primary red action-btn" onclick="deleteAdminBooking(${booking.id})">
              Xóa
            </button>
          </td>
        </tr>
      `).join("")}
    </table>
  `;
}

function bookingStatusClass(status) {
  if (status === "Chờ xác nhận") {
    return "booking-pending";
  }

  if (status === "Đã xác nhận") {
    return "booking-confirmed";
  }

  if (status === "Đã huỷ" || status === "Đã hủy") {
    return "booking-cancelled";
  }

  return "";
}

function bookingStatusRank(status) {
  const ranks = {
    "Chờ xác nhận": 1,
    "Đã xác nhận": 2,
    "Đã huỷ": 3,
    "Đã hủy": 3
  };

  return ranks[status] || 99;
}

function sortBookingsByStatus(bookings) {
  return [...bookings].sort((a, b) => {
    const statusDiff = bookingStatusRank(a.status) - bookingStatusRank(b.status);

    if (statusDiff !== 0) {
      return statusDiff;
    }

    return Number(b.id) - Number(a.id);
  });
}

function filterBookingsByKeyword(bookings, keywordRaw) {
  const keyword = normalizeSearchText(keywordRaw);

  if (!keyword) {
    return bookings;
  }

  return bookings.filter(booking => {
    const source = normalizeSearchText([
      booking.id,
      booking.type,
      booking.service,
      booking.username,
      booking.pet_name,
      booking.total,
      booking.status,
      booking.date,
      booking.created_at
    ].join(" "));

    return source.includes(keyword);
  });
}

function searchAdminBookings() {
  adminBookingSearch = q("#adminBookingSearch")?.value || "";
  adminBookings();
}

function clearAdminBookingSearch() {
  adminBookingSearch = "";
  adminBookings();
}

async function deleteAdminBooking(bookingId) {
  if (!confirm("Bạn có chắc muốn xóa booking này không?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_booking(bookingId);
  toast(result.msg);

  if (result.ok) {
    adminBookings();
  }
}

function normalizeSearchText(value) {
  return String(value || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[.,đ₫\s]/g, "");
}

async function adminBookingStatus(id, status) {
  const result = await pywebview.api.admin_update_booking_status(id, status);
  toast(result.msg);
  adminBookings();
}

async function adminUsers() {
  const users = await pywebview.api.admin_users();
  const filteredUsers = filterUsersByKeyword(users, adminUserSearch);

  q("#adminBody").innerHTML = `
    <div class="admin-user-tools">
      <button class="primary" onclick="userForm()">+ Thêm user</button>

      <input
        id="adminUserSearch"
        class="admin-search-input"
        placeholder="Tìm theo tên khách, contact, địa chỉ, role..."
        value="${safe(adminUserSearch)}"
        onkeydown="if(event.key === 'Enter') searchAdminUsers()"
      >

      <button class="primary" onclick="searchAdminUsers()">Tìm</button>
      <button class="primary gray" onclick="clearAdminUserSearch()">Xóa lọc</button>
    </div>

    <div class="admin-count">
      Đang hiển thị ${filteredUsers.length}/${users.length} user
    </div>

    <table class="table admin-users-table">
      <tr>
        <th>ID</th>
        <th>Username</th>
        <th>Contact</th>
        <th>Địa chỉ</th>
        <th>Role</th>
        <th>Sửa</th>
        <th>Xóa</th>
      </tr>

      ${filteredUsers.map(user => `
        <tr>
          <td>${user.id}</td>
          <td>${safe(user.username)}</td>
          <td>${safe(user.contact || "")}</td>
          <td>${safe(user.address || "")}</td>
          <td>
            <span class="badge ${user.role === "admin" ? "warn" : "good"}">
              ${safe(user.role)}
            </span>
          </td>

          <td class="action-cell">
            <button class="primary purple action-btn" onclick='userForm(${JSON.stringify(user)})'>
              Sửa
            </button>
          </td>

          <td class="action-cell">
              ${currentUser && user.username === currentUser.username
                ? `<span class="muted">Đang dùng</span>`
                : `<button class="primary red action-btn" onclick="deleteAdminUser(${user.id})">Xóa</button>`
              }
           </td>
        </tr>
      `).join("")}
    </table>
  `;
}

function userForm(user = null) {
  editingUser = user;

  modal(`
    <h2>${user ? "Sửa user" : "Thêm user"}</h2>

    <input
      id="userUsername"
      placeholder="Username"
      value="${safe(user?.username || "")}"
    >

    <input
      id="userPassword"
      type="password"
      placeholder="${user ? "Mật khẩu mới (bỏ trống nếu không đổi)" : "Mật khẩu"}"
    >

    <input
      id="userContact"
      placeholder="Gmail hoặc SĐT"
      value="${safe(user?.contact || "")}"
    >

    <input
      id="userAddress"
      placeholder="Địa chỉ"
      value="${safe(user?.address || "")}"
    >

    <select id="userRole">
      <option value="user" ${user?.role === "user" ? "selected" : ""}>user</option>
      <option value="admin" ${user?.role === "admin" ? "selected" : ""}>admin</option>
    </select>

    <button class="primary" onclick="saveUser()">Lưu user</button>
  `);
}

async function saveUser() {
  const result = await pywebview.api.admin_save_user(
    editingUser?.id || null,
    q("#userUsername").value,
    q("#userPassword").value,
    q("#userContact").value,
    q("#userAddress").value,
    q("#userRole").value
  );

  toast(result.msg);

  if (result.ok) {
    closeModal();
    adminUsers();

    if (editingUser && currentUser && editingUser.username === currentUser.username) {
      currentUser = await pywebview.api.me();
      nav();
    }
  }
}

function filterUsersByKeyword(users, keywordRaw) {
  const keyword = normalizeSearchText(keywordRaw);

  if (!keyword) {
    return users;
  }

  return users.filter(user => {
    const source = normalizeSearchText([
      user.id,
      user.username,
      user.contact,
      user.address,
      user.role
    ].join(" "));

    return source.includes(keyword);
  });
}

function searchAdminUsers() {
  adminUserSearch = q("#adminUserSearch")?.value || "";
  adminUsers();
}

function clearAdminUserSearch() {
  adminUserSearch = "";
  adminUsers();
}

async function deleteAdminUser(userId) {
  if (!confirm("Bạn có chắc muốn xóa user này không? Dữ liệu giỏ hàng, đơn hàng, booking, thú cưng và sức khỏe của user cũng sẽ bị xóa.")) {
    return;
  }

  const result = await pywebview.api.admin_delete_user(userId);
  toast(result.msg);

  if (result.ok) {
    adminUsers();
  }
}

function normalizeSearchText(value) {
  return String(value || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[.,đ₫\s]/g, "");
}

async function adminSpaServices() {
  const rows = await pywebview.api.admin_spa_services(adminSpaSearch);

  q("#adminBody").innerHTML = `
    <div class="admin-product-tools">
      <button class="primary" onclick="spaServiceForm()">+ Thêm dịch vụ Spa</button>

      <input
        id="adminSpaSearch"
        class="admin-search-input"
        placeholder="Tìm theo tên dịch vụ, icon, giá, mô tả..."
        value="${safe(adminSpaSearch)}"
        onkeydown="if(event.key === 'Enter') searchAdminSpaServices()"
      >

      <button class="primary" onclick="searchAdminSpaServices()">Tìm</button>
      <button class="primary gray" onclick="clearAdminSpaSearch()">Xóa lọc</button>
    </div>

    <div class="admin-count">
      Đang hiển thị ${rows.length} dịch vụ spa
    </div>

    <table class="table admin-products-table">
      <tr>
        <th>Dịch vụ</th>
        <th>Nhỏ</th>
        <th>Vừa</th>
        <th>Lớn</th>
        <th>Mô tả</th>
        <th>Sửa</th>
        <th>Xóa</th>
      </tr>

      ${rows.map(service => `
        <tr>
          <td>${safe(service.icon || "✨")} ${safe(service.name)}</td>
          <td>${money(service.price_small)}</td>
          <td>${money(service.price_medium)}</td>
          <td>${money(service.price_large)}</td>
          <td>${safe(service.description || "")}</td>

          <td class="action-cell">
            <button class="primary purple action-btn" onclick='spaServiceForm(${JSON.stringify(service)})'>
              Sửa
            </button>
          </td>

          <td class="action-cell">
            <button class="primary red action-btn" onclick="deleteSpaService(${service.id})">
              Xóa
            </button>
          </td>
        </tr>
      `).join("")}
    </table>
  `;
}

async function adminShopPets() {
  const pets = await pywebview.api.shop_pets(adminShopPetSearch);

  q("#adminBody").innerHTML = `
    <div class="admin-product-tools">
      <button class="primary" onclick="shopPetForm()">+ Thêm thú cưng</button>

      <input
        id="adminShopPetSearch"
        class="admin-search-input"
        placeholder="Tìm theo tên hoặc mô tả thú cưng..."
        value="${safe(adminShopPetSearch)}"
        onkeydown="if(event.key === 'Enter') searchAdminShopPets()"
      >

      <button class="primary" onclick="searchAdminShopPets()">Tìm</button>
      <button class="primary gray" onclick="clearAdminShopPetSearch()">Xóa lọc</button>
    </div>

    <div class="admin-count">
      Đang hiển thị ${pets.length} thú cưng của shop
    </div>

    <div class="shop-pet-grid">
      ${pets.length ? pets.map(pet => `
        <div class="shop-pet-card">
          <div class="shop-pet-media">
            ${pet.image_url
              ? `<img src="${pet.image_url}" alt="${safe(pet.name)}">`
              : `<div class="shop-pet-placeholder">🐾</div>`
            }
          </div>

          <div class="shop-pet-body">
            <h3 class="clickable-shop-pet-name" onclick="openShopPetDetail(${pet.id})">
              ${safe(pet.name)}
            </h3>
            <p>${safe(pet.description || "")}</p>

            <div class="shop-pet-actions">
              <button class="primary purple" onclick='shopPetForm(${JSON.stringify(pet)})'>Sửa</button>
              <button class="primary red" onclick="deleteShopPet(${pet.id})">Xóa</button>
            </div>
          </div>
        </div>
      `).join("") : `
        <div class="empty">Chưa có thú cưng nào trong shop.</div>
      `}
    </div>
  `;
}

function searchAdminShopPets() {
  adminShopPetSearch = q("#adminShopPetSearch")?.value || "";
  adminShopPets();
}

function clearAdminShopPetSearch() {
  adminShopPetSearch = "";
  adminShopPets();
}

async function chooseShopPetImage() {
  const result = await pywebview.api.choose_image("shop_pets");

  if (!result.ok) {
    return toast(result.msg);
  }

  selectedShopPetImage = result.path;
  q("#shopPetImagePreview").innerHTML = `<img class="shop-pet-form-img" src="${result.url}">`;
}

function shopPetForm(pet = null) {
  editingShopPet = pet;
  selectedShopPetImage = pet?.image || "";

  modal(`
    <h2>${pet ? "Sửa" : "Thêm"} thú cưng của shop</h2>

    <div id="shopPetImagePreview">
      ${pet?.image_url ? `<img class="shop-pet-form-img" src="${pet.image_url}">` : ""}
    </div>

    <button class="primary gray" onclick="chooseShopPetImage()">Chọn ảnh</button>

    <input id="shopPetName" placeholder="Tên thú cưng" value="${safe(pet?.name || "")}">

    <textarea id="shopPetDescription" placeholder="Mô tả thú cưng">${safe(pet?.description || "")}</textarea>

    <button class="primary" onclick="saveShopPet()">Lưu thú cưng</button>
  `);
}

async function saveShopPet() {
  const result = await pywebview.api.admin_save_shop_pet(
    editingShopPet?.id || null,
    q("#shopPetName").value,
    q("#shopPetDescription").value,
    selectedShopPetImage
  );

  toast(result.msg);

  if (result.ok) {
    closeModal();
    adminShopPets();
  }
}

async function deleteShopPet(id) {
  if (!confirm("Xóa thú cưng này khỏi shop?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_shop_pet(id);
  toast(result.msg);

  if (result.ok) {
    adminShopPets();
  }
}

function spaServiceForm(service = null) {
  editingSpaService = service;

  modal(`
    <h2>${service ? "Sửa dịch vụ Spa" : "Thêm dịch vụ Spa"}</h2>

    <input id="spaName" placeholder="Tên dịch vụ" value="${safe(service?.name || "")}">
    <input id="spaIcon" placeholder="Icon" value="${safe(service?.icon || "✨")}">

    <div class="row">
      <input id="spaSmall" type="number" placeholder="Giá pet nhỏ" value="${service?.price_small || ""}">
      <input id="spaMedium" type="number" placeholder="Giá pet vừa" value="${service?.price_medium || ""}">
      <input id="spaLarge" type="number" placeholder="Giá pet lớn" value="${service?.price_large || ""}">
    </div>

    <textarea id="spaDesc" placeholder="Mô tả dịch vụ">${safe(service?.description || "")}</textarea>

    <button class="primary" onclick="saveSpaService()">Lưu dịch vụ</button>
  `);
}

async function saveSpaService() {
  const result = await pywebview.api.admin_save_spa_service(
    editingSpaService?.id || null,
    q("#spaName").value,
    q("#spaIcon").value,
    q("#spaSmall").value,
    q("#spaMedium").value,
    q("#spaLarge").value,
    q("#spaDesc").value
  );

  toast(result.msg);

  if (result.ok) {
    closeModal();
    adminSpaServices();
  }
}

async function deleteSpaService(id) {
  if (!confirm("Xóa dịch vụ Spa này?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_spa_service(id);
  toast(result.msg);

  if (result.ok) {
    adminSpaServices();
  }
}

function searchAdminSpaServices() {
  adminSpaSearch = q("#adminSpaSearch")?.value || "";
  adminSpaServices();
}

function clearAdminSpaSearch() {
  adminSpaSearch = "";
  adminSpaServices();
}

async function adminHotelRooms() {
  const rows = await pywebview.api.admin_hotel_rooms(adminHotelSearch);

  q("#adminBody").innerHTML = `
    <div class="admin-product-tools">
      <button class="primary" onclick="hotelRoomForm()">+ Thêm phòng Hotel</button>

      <input
        id="adminHotelSearch"
        class="admin-search-input"
        placeholder="Tìm theo tên phòng, icon, giá, mô tả..."
        value="${safe(adminHotelSearch)}"
        onkeydown="if(event.key === 'Enter') searchAdminHotelRooms()"
      >

      <button class="primary" onclick="searchAdminHotelRooms()">Tìm</button>
      <button class="primary gray" onclick="clearAdminHotelSearch()">Xóa lọc</button>
    </div>

    <div class="admin-count">
      Đang hiển thị ${rows.length} phòng hotel
    </div>

    <table class="table admin-products-table">
      <tr>
        <th>Phòng</th>
        <th>Giá/ngày</th>
        <th>Mô tả</th>
        <th>Sửa</th>
        <th>Xóa</th>
      </tr>

      ${rows.map(room => `
        <tr>
          <td>${safe(room.icon || "🏨")} ${safe(room.name)}</td>
          <td>${money(room.price)}</td>
          <td>${safe(room.description || "")}</td>

          <td class="action-cell">
            <button class="primary purple action-btn" onclick='hotelRoomForm(${JSON.stringify(room)})'>
              Sửa
            </button>
          </td>

          <td class="action-cell">
            <button class="primary red action-btn" onclick="deleteHotelRoom(${room.id})">
              Xóa
            </button>
          </td>
        </tr>
      `).join("")}
    </table>
  `;
}

function hotelRoomForm(room = null) {
  editingHotelRoom = room;

  modal(`
    <h2>${room ? "Sửa phòng Hotel" : "Thêm phòng Hotel"}</h2>

    <input id="hotelName" placeholder="Tên phòng" value="${safe(room?.name || "")}">
    <input id="hotelIcon" placeholder="Icon" value="${safe(room?.icon || "🏨")}">
    <input id="hotelPrice" type="number" placeholder="Giá theo ngày" value="${room?.price || ""}">

    <textarea id="hotelDesc" placeholder="Mô tả phòng">${safe(room?.description || "")}</textarea>

    <button class="primary" onclick="saveHotelRoom()">Lưu phòng</button>
  `);
}

async function saveHotelRoom() {
  const result = await pywebview.api.admin_save_hotel_room(
    editingHotelRoom?.id || null,
    q("#hotelName").value,
    q("#hotelIcon").value,
    q("#hotelPrice").value,
    q("#hotelDesc").value
  );

  toast(result.msg);

  if (result.ok) {
    closeModal();
    adminHotelRooms();
  }
}

async function deleteHotelRoom(id) {
  if (!confirm("Xóa phòng Hotel này?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_hotel_room(id);
  toast(result.msg);

  if (result.ok) {
    adminHotelRooms();
  }
}

function searchAdminHotelRooms() {
  adminHotelSearch = q("#adminHotelSearch")?.value || "";
  adminHotelRooms();
}

function clearAdminHotelSearch() {
  adminHotelSearch = "";
  adminHotelRooms();
}

async function bootApp() {
  try {
    if (!window.pywebview || !pywebview.api) {
      setTimeout(bootApp, 200);
      return;
    }

    currentUser = await pywebview.api.me();
    go("home");
  } catch (error) {
    console.error(error);
    currentUser = null;
    go("home");
  }
}

window.addEventListener("pywebviewready", bootApp);
window.addEventListener("DOMContentLoaded", () => {
  setTimeout(bootApp, 300);
});
async function adminCombos() {
  const rows = await pywebview.api.admin_combos(adminComboSearch);

  q("#adminBody").innerHTML = `
    <div class="admin-product-tools">
      <button class="primary" onclick="comboForm()">+ Thêm combo</button>

      <input
        id="adminComboSearch"
        class="admin-search-input"
        placeholder="Tìm theo tên combo, giá, nơi đặt..."
        value="${safe(adminComboSearch)}"
        onkeydown="if(event.key === 'Enter') searchAdminCombos()"
      >

      <button class="primary" onclick="searchAdminCombos()">Tìm</button>
      <button class="primary gray" onclick="clearAdminComboSearch()">Xóa lọc</button>
    </div>

    <div class="admin-count">
      Đang hiển thị ${rows.length} combo
    </div>

    <table class="table admin-products-table">
      <tr>
        <th>Combo</th>
        <th>Giá</th>
        <th>Đặt tại</th>
        <th>Ảnh</th>
        <th>Sửa</th>
        <th>Xóa</th>
      </tr>

      ${rows.map(combo => `
        <tr>
          <td>
            <b>${safe(combo.label)}</b><br>
            ${safe(combo.name)}
          </td>
          <td>${money(combo.price)}</td>
          <td>${safe(combo.target_page)}</td>
          <td>
            ${combo.image_url ? `<img class="product-img" src="${combo.image_url}">` : "-"}
          </td>

          <td class="action-cell">
            <button class="primary purple action-btn" onclick='comboForm(${JSON.stringify(combo)})'>
              Sửa
            </button>
          </td>

          <td class="action-cell">
            <button class="primary red action-btn" onclick="deleteCombo(${combo.id})">
              Xóa
            </button>
          </td>
        </tr>
      `).join("")}
    </table>
  `;
}

async function chooseComboImage() {
  const result = await pywebview.api.choose_image("combo");

  if (!result.ok) {
    return toast(result.msg);
  }

  selectedComboImage = result.path;
  q("#comboImagePreview").innerHTML = `<img class="product-img" src="${result.url}">`;
}

function comboForm(combo = null) {
  editingCombo = combo;
  selectedComboImage = combo?.image || "";

  modal(`
    <h2>${combo ? "Sửa combo" : "Thêm combo"}</h2>

    <div id="comboImagePreview">
      ${combo?.image_url ? `<img class="product-img" src="${combo.image_url}">` : ""}
    </div>

    <button class="primary gray" onclick="chooseComboImage()">Chọn ảnh</button>

    <input id="comboLabel" placeholder="Nhãn combo" value="${safe(combo?.label || "COMBO")}">
    <input id="comboName" placeholder="Tên combo" value="${safe(combo?.name || "")}">
    <input id="comboPrice" type="number" placeholder="Giá" value="${combo?.price || ""}">

    <select id="comboTarget">
      <option value="spa" ${combo?.target_page === "spa" ? "selected" : ""}>Spa</option>
      <option value="hotel" ${combo?.target_page === "hotel" ? "selected" : ""}>Hotel</option>
    </select>

    <textarea id="comboFeatures" placeholder="Mỗi dòng là 1 tiện ích">${safe((combo?.features || []).join("\\n"))}</textarea>

    <button class="primary" onclick="saveCombo()">Lưu combo</button>
  `);
}

async function saveCombo() {
  const result = await pywebview.api.admin_save_combo(
    editingCombo?.id || null,
    q("#comboLabel").value,
    q("#comboName").value,
    q("#comboPrice").value,
    selectedComboImage,
    q("#comboTarget").value,
    q("#comboFeatures").value
  );

  toast(result.msg);

  if (result.ok) {
    closeModal();
    adminCombos();
  }
}

async function deleteCombo(id) {
  if (!confirm("Xóa combo này?")) {
    return;
  }

  const result = await pywebview.api.admin_delete_combo(id);
  toast(result.msg);

  if (result.ok) {
    adminCombos();
  }
}

function searchAdminCombos() {
  adminComboSearch = q("#adminComboSearch")?.value || "";
  adminCombos();
}

function clearAdminComboSearch() {
  adminComboSearch = "";
  adminCombos();
}
function healthLevelClass(level) {
  if (level === "danger") return "health-danger";
  if (level === "warning") return "health-warning";
  return "health-normal";
}

function healthLevelLabel(level) {
  if (level === "danger") return "Cần đi khám sớm";
  if (level === "warning") return "Cần theo dõi";
  return "Ổn định";
}

function healthLevelIcon(level) {
  if (level === "danger") return "🚨";
  if (level === "warning") return "⚠️";
  return "✅";
}

