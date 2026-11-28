export default function MetricCard({ icon: Icon, label, value, helper, tone = "blue" }) {
  return (
    <article className={`metric-card metric-${tone}`}>
      <div className="metric-icon" aria-hidden="true">{Icon ? <Icon size={19} /> : null}</div>
      <div><p>{label}</p><strong>{value}</strong>{helper ? <small>{helper}</small> : null}</div>
    </article>
  );
}

