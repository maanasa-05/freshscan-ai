import React from "react";

interface ProcessingProps {
  imageSrc?: string;
}

const Processing: React.FC<ProcessingProps> = ({ imageSrc }) => {
  return (
    <div className="processing-page">
      <div className="processing-container">
        {imageSrc && (
          <div className="processing-image-wrap">
            <img src={imageSrc} alt="Scanning" className="processing-preview" />
            <div className="scan-line" />
          </div>
        )}

        <div className="processing-info">
          <div className="spinner-ring" />
          <h2 className="processing-title">Analyzing Image</h2>
          <p className="processing-subtitle">
            Running AI classification and ripeness analysis…
          </p>

          <div className="processing-steps">
            <Step label="Validating image quality" delay={0} />
            <Step label="Running classification model" delay={600} />
            <Step label="Assessing ripeness stage" delay={1200} />
            <Step label="Preparing results" delay={1800} />
          </div>
        </div>
      </div>

      <style>{`
        .processing-page {
          min-height: 80vh;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: var(--spacing-6);
        }
        .processing-container {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--spacing-8);
          max-width: 480px;
          width: 100%;
        }
        .processing-image-wrap {
          position: relative;
          width: 220px;
          height: 220px;
          border-radius: var(--radius-xl);
          overflow: hidden;
          border: 2px solid rgba(52, 211, 153, 0.4);
          box-shadow: 0 0 32px rgba(52, 211, 153, 0.2);
        }
        .processing-preview {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        .scan-line {
          position: absolute;
          left: 0; right: 0;
          height: 3px;
          background: linear-gradient(90deg, transparent, var(--color-accent), transparent);
          animation: scan 1.6s ease-in-out infinite;
        }
        @keyframes scan {
          0%   { top: 0%; opacity: 0; }
          10%  { opacity: 1; }
          90%  { opacity: 1; }
          100% { top: 100%; opacity: 0; }
        }
        .processing-info {
          text-align: center;
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--spacing-4);
        }
        .spinner-ring {
          width: 56px; height: 56px;
          border: 4px solid rgba(52, 211, 153, 0.15);
          border-top-color: var(--color-accent);
          border-radius: 50%;
          animation: spin 0.9s linear infinite;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        .processing-title {
          font-size: var(--text-2xl);
          font-weight: 700;
          color: var(--color-text-primary);
          margin: 0;
        }
        .processing-subtitle {
          font-size: var(--text-sm);
          color: var(--color-text-secondary);
          margin: 0;
        }
        .processing-steps {
          display: flex;
          flex-direction: column;
          gap: var(--spacing-2);
          width: 100%;
          margin-top: var(--spacing-2);
        }
      `}</style>
    </div>
  );
};

interface StepProps {
  label: string;
  delay: number;
}

const Step: React.FC<StepProps> = ({ label, delay }) => {
  const [active, setActive] = React.useState(false);
  const [done, setDone] = React.useState(false);

  React.useEffect(() => {
    const t1 = setTimeout(() => setActive(true), delay);
    const t2 = setTimeout(() => { setActive(false); setDone(true); }, delay + 800);
    return () => { clearTimeout(t1); clearTimeout(t2); };
  }, [delay]);

  return (
    <div className={`step-row ${active ? "step-active" : ""} ${done ? "step-done" : ""}`}>
      <span className="step-dot" />
      <span className="step-label">{label}</span>
      <style>{`
        .step-row {
          display: flex; align-items: center; gap: var(--spacing-3);
          padding: var(--spacing-2) var(--spacing-4);
          border-radius: var(--radius-md);
          opacity: 0.35;
          transition: opacity 0.3s, background 0.3s;
          font-size: var(--text-sm);
          color: var(--color-text-secondary);
        }
        .step-active {
          opacity: 1;
          background: rgba(52, 211, 153, 0.08);
          color: var(--color-accent);
        }
        .step-done {
          opacity: 0.75;
          color: var(--color-text-secondary);
        }
        .step-dot {
          width: 8px; height: 8px;
          border-radius: 50%;
          background: currentColor;
          flex-shrink: 0;
        }
        .step-label { flex: 1; text-align: left; }
      `}</style>
    </div>
  );
};

export default Processing;
