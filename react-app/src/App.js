import { useEffect, useState } from "react";
import "./App.css";

const API_URL = "http://localhost:5000/events";

function formatDate(iso) {
  const date = new Date(iso);
  return date.toLocaleString("en-US", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: true,
    timeZone: "UTC",
    timeZoneName: "short"
  });
}

function EventCard({ event }) {
  let title = "";
  let subtitle = "";

  if (event.event_type === "PUSH") {
    title = `${event.author} pushed to ${event.to_branch}`;
  }

  if (event.event_type === "PULL_REQUEST") {
    title = `${event.author} submitted a pull request`;
    subtitle = `${event.from_branch} → ${event.to_branch}`;
  }

  if (event.event_type === "MERGE") {
    title = `${event.author} merged ${event.from_branch} into ${event.to_branch}`;
  }

  return (
    <div className={`event-card ${event.event_type.toLowerCase()}`}>
      <div className="event-badge">{event.event_type}</div>

      <div className="event-content">
        <div className="event-title">{title}</div>
        {subtitle && <div className="event-subtitle">{subtitle}</div>}
        <div className="event-time">{formatDate(event.timestamp)}</div>
      </div>
    </div>
  );
}

export default function App() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  async function fetchEvents() {
    try {
      const res = await fetch(API_URL);
      const data = await res.json();
      setEvents(data);
      setLoading(false);
    } catch (err) {
      console.error("Failed to fetch events", err);
    }
  }

  useEffect(() => {
    fetchEvents();
    const interval = setInterval(fetchEvents, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-container">
      <header className="header">
        <h1>GitHub Repository Activity</h1>
        <p>Live updates every 15 seconds</p>
      </header>

      {loading && <p className="status">Loading activity...</p>}

      {!loading && events.length === 0 && (
        <p className="status">No activity yet</p>
      )}

      <div className="timeline">
        {events.map((event, index) => (
          <EventCard key={index} event={event} />
        ))}
      </div>
    </div>
  );
}
