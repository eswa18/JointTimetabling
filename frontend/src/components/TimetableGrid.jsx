import StatusBadge from "./StatusBadge";

const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
const starts = ["09:00", "10:00", "11:00", "14:00", "15:00"];

function ClassCard({ item }) {
  return <article className="class-card"><div><strong>{item.course_code}</strong><StatusBadge tone="info">{item.section}</StatusBadge></div><span>{item.course_name}</span><small>{item.room} · {item.faculty}</small></article>;
}

export default function TimetableGrid({ items }) {
  return <><div className="timetable-desktop"><div className="grid-head time-head">Time</div>{days.map((day) => <div className="grid-head" key={day}>{day}</div>)}{starts.flatMap((start) => [<div className="time-cell" key={`time-${start}`}>{start}</div>, ...days.map((day) => <div className="schedule-cell" key={`${day}-${start}`}>{items.filter((item) => item.day === day && item.start === start).map((item) => <ClassCard item={item} key={item.class_id} />)}</div>)])}</div><div className="timetable-mobile">{days.map((day) => <section key={day}><h3>{day}</h3>{items.filter((item) => item.day === day).length ? items.filter((item) => item.day === day).sort((a, b) => a.start.localeCompare(b.start)).map((item) => <div className="mobile-class" key={item.class_id}><time>{item.start}</time><ClassCard item={item} /></div>) : <p>No classes</p>}</section>)}</div></>;
}

