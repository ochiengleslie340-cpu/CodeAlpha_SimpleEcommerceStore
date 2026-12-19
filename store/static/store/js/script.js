
function getCart() {
    return JSON.parse(localStorage.getItem("shopease_cart") || "[]");
}

function saveCart(cart) {
    localStorage.setItem("shopease_cart", JSON.stringify(cart));
}

function updateCartCount() {
    const cart = getCart();

    const count = cart.reduce(
        (total, item) => total + item.quantity,
        0
    );

    const counter = document.getElementById("cart-count");

    if (counter) {
        counter.textContent = count;
    }
}

function addToCart(id, name, price) {
    const cart = getCart();

    const existing = cart.find(item => item.id === id);

    if (existing) {
        existing.quantity += 1;
    } else {
        cart.push({
            id: id,
            name: name,
            price: Number(price),
            quantity: 1
        });
    }

    saveCart(cart);
    updateCartCount();

    alert(name + " added to your shopping cart!");
}

function displayCart() {
    const cartContainer = document.getElementById("cart-items");

    if (!cartContainer) return;

    const cart = getCart();

    if (cart.length === 0) {
        cartContainer.innerHTML = "<p>Your shopping cart is empty.</p>";
        document.getElementById("cart-total").textContent = "0.00";
        return;
    }

    let total = 0;

    cartContainer.innerHTML = cart.map((item, index) => {
        const subtotal = item.price * item.quantity;
        total += subtotal;

        return `
            <div class="cart-item">
                <div>
                    <h3>${escapeHTML(item.name)}</h3>
                    <p>KSh ${item.price.toFixed(2)} each</p>
                    <p>Subtotal: KSh ${subtotal.toFixed(2)}</p>
                </div>

                <div class="cart-controls">
                    <button onclick="changeQuantity(${index}, -1)">-</button>
                    <span>${item.quantity}</span>
                    <button onclick="changeQuantity(${index}, 1)">+</button>
                    <button onclick="removeFromCart(${index})">Remove</button>
                </div>
            </div>
        `;
    }).join("");

    document.getElementById("cart-total").textContent = total.toFixed(2);
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

function changeQuantity(index, amount) {
    const cart = getCart();

    if (!cart[index]) return;

    cart[index].quantity += amount;

    if (cart[index].quantity <= 0) {
        cart.splice(index, 1);
    }

    saveCart(cart);
    displayCart();
    updateCartCount();
}

function removeFromCart(index) {
    const cart = getCart();

    cart.splice(index, 1);

    saveCart(cart);
    displayCart();
    updateCartCount();
}

function checkout() {
    const cart = getCart();

    if (cart.length === 0) {
        alert("Your shopping cart is empty!");
        return;
    }

    window.location.href = "/checkout/";
}

function prepareCheckout() {
    const cart = getCart();
    const cartData = document.getElementById("cart-data");
    const checkoutTotal = document.getElementById("checkout-total");

    if (!cartData || !checkoutTotal) return;

    let total = 0;

    cart.forEach(item => {
        total += item.price * item.quantity;
    });

    cartData.value = JSON.stringify(cart);
    checkoutTotal.textContent = total.toFixed(2);

    const checkoutForm = document.getElementById("checkout-form");

    if (checkoutForm) {
        checkoutForm.addEventListener("submit", function () {
            cartData.value = JSON.stringify(getCart());
        });
    }
}

document.addEventListener("DOMContentLoaded", function () {
    updateCartCount();
    displayCart();
    prepareCheckout();
});
