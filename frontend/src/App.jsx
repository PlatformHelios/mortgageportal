import { useEffect, useState } from "react";
import OnboardingApp from "./onboarding/OnboardingApp.jsx";
import ChangesApp from "./changes/ChangesApp.jsx";

// Each app has its own URL so each group of users can bookmark "their" app:
//   http://localhost:5173/#/onboarding
//   http://localhost:5173/#/changes
function appFromUrl() {
  return window.location.hash === "#/changes" ? "changes" : "onboarding";
}

export default function App() {
  const [app, setApp] = useState(appFromUrl());

  // Switch apps when the URL hash changes (clicking a nav link, back button, etc.).
  useEffect(() => {
    const onHashChange = () => setApp(appFromUrl());
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  return (
    <>
      <header className="topbar">
        <div className="brand">
          Mortgage Portal <span className="tag">Proof of concept · mock data</span>
        </div>
        <nav>
          <a href="#/onboarding" className={app === "onboarding" ? "active" : ""}>
            Loan Onboarding
          </a>
          <a href="#/changes" className={app === "changes" ? "active" : ""}>
            Change Reporting
          </a>
        </nav>
      </header>
      <main>{app === "changes" ? <ChangesApp /> : <OnboardingApp />}</main>
    </>
  );
}
