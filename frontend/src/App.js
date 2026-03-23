import { useEffect, useState } from "react";

function App() {
  const [data, setData] = useState([]);

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws");

    ws.onmessage = (event) => {
      setData(JSON.parse(event.data));
    };
  }, []);

  return (
    <div>
      <h1>Edge Stream Dashboard</h1>
      {data.map((d, i) => (
        <div key={i}>
          Device: {d.device.S} | Objects: {d.total.N} | Anomaly: {d.anomaly.BOOL.toString()}
        </div>
      ))}
    </div>
  );
}

export default App;