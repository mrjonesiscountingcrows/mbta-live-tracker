const POLL_INTERVAL_MS = 10000;
const SVG_NS = "http://www.w3.org/2000/svg";

async function fetchVehicles() {
  try {
    const url = BRANCH ? `/api/vehicles/${ROUTE_ID}?branch=${BRANCH}` : `/api/vehicles/${ROUTE_ID}`;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    renderVehicles(await res.json());
  } catch (err) {
    console.error("Failed to fetch vehicles:", err);
  }
}

function renderVehicles(vehicles) {
  const group = document.getElementById("vehicles");
  group.innerHTML = "";

  for (const v of vehicles) {
    const arrow = document.createElementNS(SVG_NS, "polygon");
    arrow.setAttribute("points", "-13,-9 15,0 -13,9");
    arrow.setAttribute("class", `train direction-${v.direction_id}`);
    arrow.setAttribute("transform", `translate(${v.x}, ${v.y}) rotate(${v.angle})`);

    const title = document.createElementNS(SVG_NS, "title");
    title.textContent = `Train ${v.label} — ${v.status}`;
    arrow.appendChild(title);

    group.appendChild(arrow);
  }
}

fetchVehicles();
setInterval(fetchVehicles, POLL_INTERVAL_MS);
