const $ = (id) => document.getElementById(id);

// Auto-fill showroom price when a car model is chosen
$("car").addEventListener("change", (e) => {
  if (e.target.value) $("present_price").value = e.target.value;
});

// Animate a number counting up
function countUp(el, to, decimals = 2, ms = 700) {
  const start = performance.now();
  (function tick(now) {
    const t = Math.min((now - start) / ms, 1);
    const eased = 1 - Math.pow(1 - t, 3);
    el.textContent = (to * eased).toFixed(decimals);
    if (t < 1) requestAnimationFrame(tick);
  })(start);
}

$("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = $("go");
  $("err").hidden = true;
  btn.disabled = true;
  btn.textContent = "Predicting…";

  const payload = {
    present_price: $("present_price").value,
    year: $("year").value,
    kms: $("kms").value,
    owner: $("owner").value,
    fuel: $("fuel").value,
    transmission: $("transmission").value,
    seller: $("seller").value,
  };

  try {
    const res = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const d = await res.json();
    if (!d.ok) throw new Error(d.error);

    $("idle").hidden = true;
    $("out").hidden = false;
    // restart animation
    $("out").style.animation = "none"; void $("out").offsetWidth; $("out").style.animation = "";

    countUp($("price"), d.price);
    $("inr").textContent = "≈ ₹ " + Math.round(d.price * 100000).toLocaleString("en-IN");
    $("low").textContent = "₹" + d.low.toFixed(2) + "L";
    $("high").textContent = "₹" + d.high.toFixed(2) + "L";
    $("retained").textContent = d.retained + "%";
    $("age").textContent = window.CURRENT_YEAR - Number(payload.year);

    // place marker by where the price sits within the range
    const pos = ((d.price - d.low) / (d.high - d.low)) * 100;
    $("marker").style.left = Math.min(Math.max(pos, 5), 95) + "%";
  } catch (err) {
    $("err").textContent = err.message || "Something went wrong. Please try again.";
    $("err").hidden = false;
  } finally {
    btn.disabled = false;
    btn.textContent = "Predict price";
  }
});
