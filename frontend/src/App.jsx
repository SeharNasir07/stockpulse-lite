import { useEffect, useState } from "react";
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

const API = "http://localhost:8000/api";

function useApi(path) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    setError("");
    fetch(API + path)
      .then((r) => { if (!r.ok) throw new Error(); return r.json(); })
      .then((d) => active && setData(d))
      .catch(() => active && setError("Data load nahi hua. Backend check karo."));
    return () => { active = false; };
  }, [path]);
  return [data, error];
}

function Chart({ data, x, y, type }) {
  const C = type === "line" ? LineChart : BarChart;
  return (
    <ResponsiveContainer width="100%" height={300}>
      <C data={data || []}>
        <XAxis dataKey={x} /><YAxis width={90} /><Tooltip />
        {type === "line" ? <Line dataKey={y} stroke="#2563eb" /> : <Bar dataKey={y} fill="#2563eb" />}
      </C>
    </ResponsiveContainer>
  );
}

function Overview({ query }) {
  const [s, error] = useApi("/summary" + query);
  const [monthly] = useApi("/monthly" + query);
  const [countries] = useApi("/countries" + query);
  if (error) return <p>{error}</p>;
  if (!s) return <p>Loading...</p>;
  const cards = [["Revenue", s.revenue], ["Orders", s.orders], ["Units Sold", s.units],
    ["Avg Order Value", s.avg_order_value], ["Customers", s.customers], ["Repeat %", s.repeat_percent]];
  return (
    <>
      <div className="cards">
        {cards.map(([label, value]) => (
          <div className="card" key={label}>{label}<h2>{value.toLocaleString()}</h2></div>
        ))}
      </div>
      <h3>Monthly Revenue</h3><Chart data={monthly} x="Month" y="revenue" type="line" />
      <h3>Monthly Orders</h3><Chart data={monthly} x="Month" y="orders" type="line" />
      <h3>Top Countries</h3><Chart data={countries} x="country" y="revenue" />
    </>
  );
}

function Products({ query }) {
  const [search, setSearch] = useState("");
  const [low, setLow] = useState(false);
  const [sort, setSort] = useState("revenue");
  const [rows, error] = useApi(`/products${query}&search=${encodeURIComponent(search)}&low=${low}`);
  const sorted = [...(rows || [])].sort((a, b) =>
    sort === "name" ? a.name.localeCompare(b.name) : b[sort] - a[sort]);
  return (
    <>
      <input placeholder="Product search" value={search} onChange={(e) => setSearch(e.target.value)} />
      <button onClick={() => setLow(!low)}>{low ? "Top products dikhao" : "Low products dikhao"}</button>
      <p>{error || "Column ke naam par click karke sort karo"}</p>
      <table>
        <thead><tr>
          <th>Code</th>
          {["name", "revenue", "units"].map((k) => <th key={k} onClick={() => setSort(k)}>{k} ↕</th>)}
        </tr></thead>
        <tbody>
          {sorted.map((r) => (
            <tr key={r.StockCode}><td>{r.StockCode}</td><td>{r.name}</td><td>{r.revenue}</td><td>{r.units}</td></tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

function Predict() {
  const [code, setCode] = useState("85123A");
  const [result, setResult] = useState("");
  const run = async () => {
    try {
      const r = await fetch(`${API}/predict/${code.trim()}`);
      const d = await r.json();
      setResult(r.ok
        ? `${d.month} ki andazan revenue: ${d.predicted_revenue} (typical error ±${d.typical_error_mae})`
        : d.detail);
    } catch {
      setResult("Backend se connection nahi hua");
    }
  };
  return (
    <>
      <input value={code} onChange={(e) => setCode(e.target.value)} />
      <button onClick={run}>Predict</button>
      <p>{result}</p>
    </>
  );
}
function Assistant() {
  const [q, setQ] = useState("What is average order value?");
  const [res, setRes] = useState(null);
  const run = async () => {
    setRes({ answer: "Soch raha hoon..." });
    try {
      const r = await fetch(`${API}/ask?q=${encodeURIComponent(q)}`);
      if (!r.ok) throw new Error();
      setRes(await r.json());
    } catch {
      setRes({ answer: "Error aaya. Backend terminal check karo." });
    }
  };
  return (
    <>
      <input style={{ width: "70%" }} value={q} onChange={(e) => setQ(e.target.value)} />
      <button onClick={run}>Ask</button>
      {res && <p style={{ whiteSpace: "pre-line" }}>{res.answer}</p>}
      {res?.sources && <small>Sources: {res.sources.join(", ")}</small>}
    </>
  );
}
export default function App() {
  const [page, setPage] = useState("Overview");
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const query = `?start=${start}&end=${end}`;
  return (
    <main>
      <h1>StockPulse Lite</h1>
      {["Overview", "Products", "Predict","Assistant"].map((p) => (
        <button key={p} onClick={() => setPage(p)}>{p}</button>
      ))}
      {(page === "Overview" || page === "Products") && ( 
        <p>
          From <input type="month" value={start} onChange={(e) => setStart(e.target.value)} />
          To <input type="month" value={end} onChange={(e) => setEnd(e.target.value)} />
        </p>
      )}
      {page === "Overview" && <Overview query={query} />}
      {page === "Products" && <Products query={query} />}
      {page === "Predict" && <Predict />}
{page === "Assistant" && <Assistant />}
    </main>
  );
}