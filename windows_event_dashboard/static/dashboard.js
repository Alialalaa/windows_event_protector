// Loads data from the API and refreshes it every 10 seconds.
const form = document.getElementById("filters");
const statusText = document.getElementById("status");
let latestRequest = 0; // used to ignore slow, outdated replies

const chart = new Chart(document.getElementById("chart"), {
  type: "line",
  data: { labels: [], datasets: [{ label: "Events", data: [], borderColor: "#5EEAD4",
    backgroundColor: "rgba(20,184,166,0.25)", fill: true }] },
  options: {
    maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    scales: {
      x: { ticks: { color: "#A7B8B2" }, grid: { color: "#0B3D36" } },
      y: { beginAtZero: true, ticks: { color: "#A7B8B2", precision: 0 }, grid: { color: "#0F766E" } }
    }
  }
});

async function getJSON(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error((await response.json()).error);
  return response.json();
}

// textContent (not innerHTML) stops event text from running as code.
function addCell(row, content) {
  const cell = row.insertCell();
  cell.textContent = content;
  return cell;
}

async function refresh() {
  const requestNumber = ++latestRequest;
  const query = new URLSearchParams(new FormData(form)).toString();
  try {
    const [events, stats] = await Promise.all([
      getJSON("/api/events?" + query), getJSON("/api/stats?" + query)]);
    if (requestNumber !== latestRequest) return;

    document.getElementById("total").textContent = stats.total;
    document.querySelectorAll("[data-severity]").forEach(box => {
      box.textContent = stats.severity[box.dataset.severity] || 0;
    });
    chart.data.labels = stats.timeline.map(item => item.day);
    chart.data.datasets[0].data = stats.timeline.map(item => item.count);
    chart.update("none");

    const body = document.getElementById("rows");
    body.replaceChildren();
    for (const event of events) {
      const row = body.insertRow();
      addCell(row, event.timestamp);
      const link = document.createElement("a");
      link.href = "/events/" + event.id;
      link.textContent = event.event_id;
      addCell(row, "").append(link);
      addCell(row, event.computer);
      addCell(row, event.category);
      addCell(row, event.severity).className = event.severity;
      addCell(row, event.description);
    }
    if (!events.length) {
      addCell(body.insertRow(), "No events match. Clear the filters or send new events.").colSpan = 6;
    }
    statusText.textContent = "Updated " + new Date().toLocaleTimeString();
  } catch (error) {
    statusText.textContent = "Could not load events: " + error.message;
  }
}

form.addEventListener("input", refresh);
form.addEventListener("submit", e => e.preventDefault());
form.addEventListener("reset", () => setTimeout(refresh)); // wait for fields to clear
setInterval(refresh, 10000);
refresh();
