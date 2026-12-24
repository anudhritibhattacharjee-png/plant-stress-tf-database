import { Navigate, NavLink, Route, Routes } from "react-router-dom";
import { AboutPage } from "./pages/AboutPage.jsx";
import { DashboardPage } from "./pages/DashboardPage.jsx";
import { GlobalSearchPage } from "./pages/GlobalSearchPage.jsx";
import { NotFoundPage } from "./pages/NotFoundPage.jsx";
import { PublicationsPage } from "./pages/PublicationsPage.jsx";
import { TranscriptionFactorCatalogue } from "./pages/TranscriptionFactorCatalogue.jsx";
import { TranscriptionFactorProfile } from "./pages/TranscriptionFactorProfile.jsx";

export default function App() {
  return (
    <div className="app">
      <header className="site-header">
        <div className="header-inner">
          <NavLink className="brand" to="/" aria-label="PhytoStress TF Atlas home">
            <span className="brand-mark" aria-hidden="true">
              P
            </span>
            <span>PhytoStress TF Atlas</span>
          </NavLink>
          <nav className="main-nav" aria-label="Main navigation">
            <NavLink to="/" end>
              Dashboard
            </NavLink>
            <NavLink to="/search">Global Search</NavLink>
            <NavLink to="/transcription-factors">TF Catalogue</NavLink>
          </nav>
        </div>
      </header>

      <Routes>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="/search" element={<GlobalSearchPage />} />
        <Route path="/publications" element={<PublicationsPage />} />
        <Route
          path="/transcription-factors"
          element={<TranscriptionFactorCatalogue />}
        />
        <Route
          path="/transcription-factors/:tfId"
          element={<TranscriptionFactorProfile />}
        />
        <Route
          path="/explorer"
          element={<Navigate to="/transcription-factors" replace />}
        />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>

      <footer className="site-footer">
        <div className="footer-inner">
          <span>PhytoStress TF Atlas</span>
          <span>Plant stress response research resource</span>
          <NavLink className="footer-about-link" to="/about">
            About the Atlas
          </NavLink>
        </div>
      </footer>
    </div>
  );
}
