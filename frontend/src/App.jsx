import { BrowserRouter, Route, Routes } from "react-router-dom";
import AppShell from "./components/AppShell";
import { AppProvider } from "./state/AppContext";
import DashboardPage from "./pages/DashboardPage";
import DataPage from "./pages/DataPage";
import GeneratePage from "./pages/GeneratePage";
import TimetablePage from "./pages/TimetablePage";
import ConflictsPage from "./pages/ConflictsPage";
import RepairPage from "./pages/RepairPage";
import VersionsPage from "./pages/VersionsPage";
import EvaluationPage from "./pages/EvaluationPage";
import RoleSchedulePage from "./pages/RoleSchedulePage";

export default function App() {
  return <BrowserRouter><AppProvider><Routes><Route element={<AppShell />}><Route index element={<DashboardPage />} /><Route path="data" element={<DataPage />} /><Route path="generate" element={<GeneratePage />} /><Route path="timetable" element={<TimetablePage />} /><Route path="conflicts" element={<ConflictsPage />} /><Route path="repair" element={<RepairPage />} /><Route path="versions" element={<VersionsPage />} /><Route path="evaluation" element={<EvaluationPage />} /><Route path="role-schedule" element={<RoleSchedulePage />} /></Route></Routes></AppProvider></BrowserRouter>;
}

