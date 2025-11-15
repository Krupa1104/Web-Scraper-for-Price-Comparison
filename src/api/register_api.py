# src/api/register_api.py
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse
from src.models.product_model import ProductCreate, ProductResponse
from src.db.database import get_by_url, insert_product
import uuid

from src.api.compare_api import router as compare_router

app = FastAPI(title="Ctrl Freaks - PriceCompare API")

# Register compare API with version prefixes
app.include_router(compare_router, prefix="/v1")
app.include_router(compare_router, prefix="/api")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home_page():
    return """
    <html>
      <head>
        <title>Ctrl Freaks - PriceCompare</title>
        <style>
          body { font-family: 'Segoe UI'; text-align:center; margin-top:70px; background:#f7f9fb; }
          a { padding:12px 22px; background:#0078D7; color:white; border-radius:6px; text-decoration:none; }
          a:hover { background:#005fa3; }
        </style>
      </head>
      <body>
        <h1>Web Scraper for Price Comparison</h1>
        <h3>Ctrl Freaks | PES University</h3>
        <a href="/frontend">Launch Demo</a>
        <a href="/docs">Swagger Docs</a>
      </body>
    </html>
    """


@app.post("/v1/product", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def register_product(payload: ProductCreate):
    url_str = str(payload.url)

    existing = get_by_url(url_str)
    if existing:
        raise HTTPException(status_code=409, detail="Product already registered")

    # ⭐ AUTO-DETECT SOURCE
    if "amazon." in url_str:
        src = "amazon"
    elif "flipkart." in url_str:
        src = "flipkart"
    else:
        src = ""

    product_id = "p_" + uuid.uuid4().hex[:12]
    rec = insert_product(product_id=product_id, url=url_str, source=src)

    return {
        "productId": rec["product_id"],
        "status": "registered",
        "title": None,
        "source": src,
    }


@app.get("/frontend", response_class=HTMLResponse, include_in_schema=False)
def frontend_page():
    return """<html>
      <head>
        <title>Ctrl Freaks - PriceCompare</title>
        <style>
          body { font-family: 'Segoe UI', sans-serif; background:#f7f9fb; color:#333; text-align:center; margin-top:60px; }
          h2 { color:#0078D7; }
          .container { width:60%; margin:auto; background:white; padding:30px; border-radius:12px; box-shadow:0 0 10px rgba(0,0,0,0.1); }
          input { width:70%; padding:10px; border-radius:6px; border:1px solid #ccc; font-size:15px; }
          button { padding:10px 18px; border:none; background:#0078D7; color:white; font-size:15px; border-radius:6px; cursor:pointer; margin-left:6px; }
          button:hover { background:#005fa3; }
          table { width:80%; margin:20px auto; border-collapse:collapse; }
          th, td { padding:10px; border:1px solid #ddd; }
          th { background:#0078D7; color:white; }
          .cheapest { background:#d4edda; }
        </style>
      </head>
      <body>
        <div class="container">
          <h2>💰 PriceCompare Demo</h2>
          <p>Enter a product URL to register it and compare live prices.</p>

          <input type="text" id="urlInput" placeholder="https://www.flipkart.com/...">
          <button onclick="registerProduct()">Register & Compare</button>

          <div id="output"></div>
        </div>

        <script>
          async function registerProduct() {
            const url = document.getElementById('urlInput').value.trim();
            if (!url) { alert('Please enter a product URL'); return; }

            let src = url.includes("amazon.") ? "amazon" :
              url.includes("flipkart.") ? "flipkart" : "";

            const payload = { url: url, source: src };
            document.getElementById('output').innerHTML = '<p>⏳ Registering product...</p>';

            try {
              const regResp = await fetch('/v1/product', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'x-api-key': 'ctrlfreaks123'
                },
                body: JSON.stringify(payload)
              });

              const regData = await regResp.json();

              let productId = regData.productId;
              if (regResp.status === 409)
                  document.getElementById('output').innerHTML = '<p>⚠ Already registered. Fetching latest prices...</p>';
              else
                  document.getElementById('output').innerHTML = '<p>✅ Registered! Fetching live prices...</p>';

              await comparePrices(productId, url);

            } catch (err) {
              document.getElementById('output').innerHTML = '<p style="color:red;">Error: ' + err + '</p>';
            }
          }

          async function comparePrices(productId, url) {
            try {
              const response = await fetch(
                `/v1/compare?product_id=${productId}&url=${encodeURIComponent(url)}`,
                {
                  method: "GET",
                  headers: { "x-api-key": "ctrlfreaks123" }
                }
              );

              const data = await response.json();

              if (data.detail) {
                document.getElementById('output').innerHTML = '<p style="color:red;">Error: ' + data.detail + '</p>';
                return;
              }

              let rows = data.results.map(r => `
                <tr class="${r.source === data.cheapest_source ? 'cheapest' : ''}">
                  <td>${r.source}</td>
                  <td>${r.price ? '₹' + r.price : 'N/A'}</td>
                  <td>${r.timestamp}</td>
                </tr>
              `).join('');

              document.getElementById('output').innerHTML = `
                <h3>💰 Price Comparison Result</h3>
                <table>
                  <tr><th>Source</th><th>Price</th><th>Timestamp</th></tr>
                  ${rows}
                </table>
                <p><strong>Cheapest:</strong> ${data.cheapest_source} (₹${data.min_price})</p>
              `;
            } catch (err) {
              document.getElementById('output').innerHTML = '<p style="color:red;">Error fetching comparison: ' + err + '</p>';
            }
          }
        </script>
      </body>
    </html>"""
