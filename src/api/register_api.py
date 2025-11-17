# src/api/register_api.py
# pragma: no cover
import json
from fastapi import Response
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse
from src.models.product_model import ProductCreate, ProductResponse
from src.db.database import get_by_url, insert_product, db_client
from src.scraper.amazon_scraper import scrape_amazon
from src.scraper.flipkart_scraper import scrape_flipkart
import uuid

from src.api.compare_api import router as compare_router

app = FastAPI(title="Ctrl Freaks - PriceCompare API")

# Register compare API
app.include_router(compare_router, prefix="/v1")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home_page():
    return """
    <html>
      <head>
        <title>Ctrl Freaks - PriceCompare</title>

        <style>
          body {
            margin: 0;
            padding: 0;
            font-family: 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #1e3a8a, #3b82f6);
            height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
          }

          .card {
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(12px);
            padding: 45px 55px;
            border-radius: 18px;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.25);
            animation: fadeIn 0.9s ease;
          }

          h1 {
            font-size: 42px;
            margin-bottom: 10px;
            font-weight: 700;
          }

          h3 {
            margin-top: 0;
            margin-bottom: 35px;
            font-weight: 500;
            opacity: 0.9;
          }

          .btn {
            padding: 14px 26px;
            background: #234BFF;
            color: white;
            border-radius: 10px;
            text-decoration: none;
            font-size: 18px;
            margin: 10px;
            display: inline-block;
            transition: 0.25s;
          }

          .btn:hover {
            background: #1027b3;
            transform: translateY(-3px);
            box-shadow: 0 6px 16px rgba(0,0,0,0.25);
          }

          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
          }
        </style>
      </head>

      <body>
        <div class="card">
          <h1>Web Scraper for Price Comparison</h1>
          <h3>Ctrl Freaks • PES University</h3>

          <a class="btn" href="/frontend">Launch Demo</a>
          <a class="btn" href="/docs">Swagger Docs</a>
        </div>
      </body>
    </html>
    """


@app.post("/v1/product", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def register_product(payload: ProductCreate):

    url_str = str(payload.url)

    # Check duplicate
    existing = get_by_url(url_str)
    if existing:
        return Response(
            content=json.dumps({
                "productId": existing["product_id"],
                "status": "already_registered",
                "title": existing.get("title"),
                "source": existing.get("source")
            }),
            media_type="application/json",
            status_code=200
        )

    # SCRAPE title at registration
    if "amazon." in url_str:
        src = "amazon"
        scraped = scrape_amazon(url_str)
    elif "flipkart." in url_str:
        src = "flipkart"
        scraped = scrape_flipkart(url_str)
    else:
        src = ""
        scraped = {"title": None}

    title = scraped.get("title")

    product_id = "p_" + uuid.uuid4().hex[:12]

    # Store title in DB
    rec = insert_product(
        product_id=product_id,
        url=url_str,
        source=src,
        title=title
    )

    return {
        "productId": rec["product_id"],
        "status": "registered",
        "title": title,
        "source": src,
    }


@app.get("/frontend", response_class=HTMLResponse, include_in_schema=False)
def frontend_page():
    return """
<!DOCTYPE html>
<html>
<head>
<title>Ctrl Freaks - PriceCompare</title>

<style>
  body {
    font-family: 'Segoe UI', sans-serif;
    background:#eef1f5;
    color:#333; margin:0; padding:0;
    transition:0.3s;
  }
  .dark-mode { background:#0f172a; color:#f1f5f9; }

  h2 { color:#216BFF; margin-bottom:6px; }

  .card {
    width:60%; margin:40px auto;
    background:white; padding:35px;
    border-radius:16px;
    box-shadow:0 4px 20px rgba(0,0,0,0.08);
    animation: fadeIn 0.5s;
  }
  .dark-mode .card {
    background:#1e293b;
    box-shadow:0 4px 20px rgba(255,255,255,0.08);
  }

  @keyframes fadeIn {
    from { opacity:0; transform:translateY(10px); }
    to { opacity:1; transform:translateY(0); }
  }

  input {
    width:70%; padding:12px;
    border-radius:10px;
    border:1px solid #ccc;
    font-size:15px;
  }
  .dark-mode input {
    background:#334155; color:white;
    border:1px solid #475569;
  }

  button {
    padding:12px 22px;
    border:none;
    background:#216BFF; color:white;
    font-size:16px;
    border-radius:10px;
    cursor:pointer;
    transition:0.2s;
  }
  button:hover {
    background:#1540c8;
    transform:translateY(-2px);
  }

  table {
    width:100%; margin-top:20px;
    border-collapse:collapse;
    border-radius:8px; overflow:hidden;
  }
  th, td {
    padding:12px;
    border:1px solid #ddd;
    font-size:15px;
  }
  th { background:#216BFF; color:white; }
  .dark-mode th { background:#1e40af; }
  .cheapest { background:#d4edda; }
  .dark-mode .cheapest { background:#14532d; }

  .toggle-btn {
    position:fixed; top:10px; right:10px;
    background:#216BFF;
    padding:8px 14px; color:white;
    border-radius:10px;
    cursor:pointer;
    box-shadow:0 2px 6px rgba(0,0,0,0.2);
  }
</style>
</head>

<body>

<div class="toggle-btn" onclick="toggleDarkMode()">🌙 Dark Mode</div>

<!-- MAIN DEMO CARD -->
<div class="card">
  <h2>💰 PriceCompare Demo</h2>
  <p>Enter a product URL to register and compare prices.</p>

  <input type="text" id="urlInput" placeholder="Paste Amazon or Flipkart URL...">
  <button onclick="registerProduct()">Register & Compare</button>

  <div id="output" style="margin-top:20px;"></div>
</div>

<!-- REGISTERED PRODUCTS -->
<div class="card">
  <h2>📦 Registered Products</h2>
  <button onclick="loadProducts()">Refresh</button>

  <table id="productsTable">
    <tr>
      <th>ID</th><th>Title</th><th>Source</th><th>URL</th>
    </tr>
  </table>
</div>

<script>

function toggleDarkMode() {
  document.body.classList.toggle("dark-mode");
}

// REGISTER PRODUCT
async function registerProduct() {
  const url = document.getElementById('urlInput').value.trim();
  if (!url) return alert("Enter a product URL!");

  let source = url.includes("amazon.") ? "amazon" :
               url.includes("flipkart.") ? "flipkart" : "";

  const payload = { url, source };

  document.getElementById('output').innerHTML = "⏳ Registering...";

  const reg = await fetch('/v1/product', {
    method:'POST',
    headers:{ "Content-Type":"application/json", "x-api-key":"ctrlfreaks123" },
    body: JSON.stringify(payload)
  });

  const data = await reg.json();
  const pid = data.productId;

  document.getElementById('output').innerHTML =
    data.status === "already_registered"
    ? "⚠ Already registered. Fetching prices..."
    : "✅ Registered! Fetching prices...";

  comparePrices(pid);
}

// COMPARE
async function comparePrices(pid) {
  const resp = await fetch(`/v1/compare?product_id=${pid}`, {
    headers:{ "x-api-key":"ctrlfreaks123" }
  });

  const data = await resp.json();

  if (!resp.ok) {
    document.getElementById('output').innerHTML = "❌ " + data.detail;
    return;
  }

  let rows = data.results.map(r => `
    <tr class="${r.source === data.cheapest_source ? 'cheapest' : ''}">
      <td>${r.source}</td>
      <td>₹${r.price}</td>
      <td>${r.timestamp}</td>
    </tr>
  `).join('');

  document.getElementById('output').innerHTML = `
    <h3>💹 Price Comparison Result</h3>
    <table>
      <tr><th>Source</th><th>Price</th><th>Timestamp</th></tr>
      ${rows}
    </table>
    <p><strong>Cheapest:</strong> ${data.cheapest_source} — ₹${data.min_price}</p>
  `;
}

// LOAD REGISTERED PRODUCTS
async function loadProducts() {
  const resp = await fetch("/debug/db-products");
  const list = await resp.json();

  let table = document.getElementById("productsTable");
  table.innerHTML = `
    <tr><th>ID</th><th>Title</th><th>Source</th><th>URL</th></tr>
  `;

  list.forEach(p => {
    table.innerHTML += `
      <tr>
        <td>${p.product_id}</td>
        <td>${p.title || "-"}</td>
        <td>${p.source}</td>
        <td><a href="${p.url}" target="_blank">Open</a></td>
      </tr>
    `;
  });
}
</script>

</body>
</html>
    """

