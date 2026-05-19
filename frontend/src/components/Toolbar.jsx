import React from 'react';

const Toolbar = ({ isRunning, isProcessing, onRun, onStep, onPrev, onStop, currentStep, totalSteps }) => {
  return (
    <div className="toolbar">
      <div className="toolbar-title">CPCFI Visualizer</div>
      
      {isRunning && (
        <div className="step-counter" style={{ color: '#aaa', fontSize: '13px', marginLeft: '15px' }}>
          Paso {currentStep + 1} de {totalSteps}
        </div>
      )}

      <div className="toolbar-controls">
        {!isRunning ? (
          <button onClick={onRun} disabled={isProcessing} className="btn-start">
            {isProcessing ? "Preprocesando..." : "▶ Iniciar Depuración"}
          </button>
        ) : (
          <>
            <button onClick={onPrev} disabled={currentStep === 0} className="btn-step">
              ◀ Anterior
            </button>
            <button onClick={onStep} disabled={currentStep === totalSteps - 1} className="btn-step">
              Siguiente ▶
            </button>
            <button onClick={onStop} className="btn-stop">
              ■ Detener
            </button>
          </>
        )}
      </div>
    </div>
  );
};

export default Toolbar;
