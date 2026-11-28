import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../api/client";

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [role, setRole] = useState("Admin");
  const [connection, setConnection] = useState("checking");
  const [activeDataset, setActiveDataset] = useState(null);
  const [activeVersion, setActiveVersion] = useState(null);
  const [schedule, setSchedule] = useState(null);
  const [conflicts, setConflicts] = useState([]);
  const [selectedConflict, setSelectedConflict] = useState(null);
  const [suggestions, setSuggestions] = useState([]);
  const [whatIfResult, setWhatIfResult] = useState(null);
  const [notice, setNotice] = useState("");
  const [lastError, setLastError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.health().then(() => setConnection("connected")).catch(() => setConnection("offline"));
  }, []);

  const execute = async (action) => {
    setBusy(true);
    setLastError("");
    try {
      return await action();
    } catch (error) {
      setLastError(error.message ?? "Something went wrong");
      throw error;
    } finally {
      setBusy(false);
    }
  };

  const loadSample = () => execute(async () => {
    const data = await api.loadSample();
    setActiveDataset(data);
    setActiveVersion(null);
    setSchedule(null);
    setConflicts([]);
    setNotice("Sample dataset loaded");
    return data;
  });

  const importXml = (file) => execute(async () => {
    const data = await api.importDataset(file);
    setActiveDataset(data);
    setActiveVersion(null);
    setNotice("XML dataset validated and loaded");
    return data;
  });

  const generate = (config) => execute(async () => {
    const result = await api.generate({ dataset_id: activeDataset.id, ...config });
    setActiveVersion(result.version_id);
    setSchedule(result);
    setNotice("Schedule generated");
    return result;
  });

  const loadTimetable = () => execute(async () => {
    const result = await api.timetable(activeVersion);
    setSchedule((current) => ({ ...(current ?? {}), placements: result.items }));
    return result.items;
  });

  const loadConflicts = () => execute(async () => {
    const result = await api.conflicts(activeVersion);
    setConflicts(result.items);
    return result.items;
  });

  const findRepairs = (conflict) => execute(async () => {
    const result = await api.repairs(activeVersion, { conflict_id: conflict.id, limit: 3 });
    setSuggestions(result.items);
    return result.items;
  });

  const previewWhatIf = (edit) => execute(async () => {
    const result = await api.whatIf(activeVersion, edit);
    setWhatIfResult(result);
    return result;
  });

  const applyRepair = (repair) => execute(async () => {
    const result = await api.applyRepair(activeVersion, repair.id);
    setActiveVersion(result.version_id);
    setSchedule((current) => ({ ...(current ?? {}), version_id: result.version_id, metrics: result.metrics }));
    setConflicts([]);
    setSuggestions([]);
    setNotice(`Validated repair applied as version ${result.version_id}`);
    return result;
  });

  const value = useMemo(() => ({
    role, setRole, connection, activeDataset, activeVersion, setActiveVersion, schedule, setSchedule,
    conflicts, selectedConflict, setSelectedConflict, suggestions, whatIfResult, notice, setNotice, lastError, busy,
    loadSample, importXml, generate, loadTimetable, loadConflicts, previewWhatIf, findRepairs, applyRepair,
  }), [role, connection, activeDataset, activeVersion, schedule, conflicts, selectedConflict, suggestions, whatIfResult, notice, lastError, busy]);

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export const useApp = () => useContext(AppContext);
