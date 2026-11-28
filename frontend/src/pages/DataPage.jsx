import { Database, FileCode2, UploadCloud } from "lucide-react";
import { useRef, useState } from "react";
import StatusBadge from "../components/StatusBadge";
import { useApp } from "../state/AppContext";

export default function DataPage() {
  const { activeDataset, loadSample, importXml, busy } = useApp();
  const inputRef = useRef(null);
  const [validation, setValidation] = useState("");
  const upload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".xml")) { setValidation("Select an .xml file."); return; }
    setValidation("");
    try { await importXml(file); } catch (error) { setValidation(error.detail?.details?.join?.(" · ") || error.message); }
  };
  return <>
    <section className="page-heading"><div><span className="eyebrow">Input & validation</span><h1>Dataset workspace</h1><p>Load controlled sample data or import an ITC-style XML file. Invalid input never replaces the active dataset.</p></div>{activeDataset ? <StatusBadge tone="success">Validated</StatusBadge> : <StatusBadge>Not loaded</StatusBadge>}</section>
    <div className="two-column">
      <section className="panel action-panel"><div className="panel-header"><div className="title-icon blue"><Database /></div><div><h2>Built-in demonstration dataset</h2><p>Six courses, twelve classes, four rooms, five faculty, and twenty-four students.</p></div></div><button className="button primary wide" onClick={loadSample} disabled={busy}>{busy ? "Loading…" : "Load sample dataset"}</button><ul className="check-list"><li>Deterministic and reproducible</li><li>Includes a meaningful student overlap</li><li>Ready for generation and repair</li></ul></section>
      <section className="panel action-panel"><div className="panel-header"><div className="title-icon teal"><FileCode2 /></div><div><h2>Import ITC XML</h2><p>Files are parsed and checked before any database change is committed.</p></div></div><input ref={inputRef} hidden type="file" accept=".xml,application/xml,text/xml" onChange={upload} /><button className="button secondary wide" onClick={() => inputRef.current?.click()} disabled={busy}><UploadCloud size={17} />Choose XML file</button>{validation ? <p className="field-error">{validation}</p> : <p className="field-hint">Maximum 5 MB. Duplicate identifiers and broken references are rejected.</p>}</section>
    </div>
    {activeDataset ? <section className="panel record-summary"><div className="panel-header"><div><span className="eyebrow">Active source</span><h2>{activeDataset.name}</h2></div><StatusBadge tone="success">{activeDataset.source ?? "sample"}</StatusBadge></div><div className="record-counts">{Object.entries(activeDataset.counts).map(([key, value]) => <div key={key}><strong>{value}</strong><span>{key === "students" ? `${key}` : key}</span></div>)}</div><p className="checksum">Dataset checksum: <code>{activeDataset.checksum}</code></p><span className="sr-only">{activeDataset.counts.students} students</span></section> : null}
  </>;
}

