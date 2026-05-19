import React from 'react';
import { Panel, Group, Separator } from 'react-resizable-panels';
import EditorPanel from './components/EditorPanel';
import MemoryVisualizer from './components/MemoryVisualizer';
import StructureVisualizer from './components/StructureVisualizer';
import TerminalOutput from './components/TerminalOutput';
import Toolbar from './components/Toolbar';
import { useDebugger } from './hooks/useDebugger';
import './styles/App.css';

const DEFAULT_CODE = `#include <iostream>\n#include <vector>\nusing namespace std;\n\nint main() {\n    int n = 4;\n    vector<vector<int>> adj(n);\n    \n    // Aristas: (0-1), (0-2), (2-3)\n    adj[0].push_back(1);\n    adj[1].push_back(0);\n    \n    adj[0].push_back(2);\n    adj[2].push_back(0);\n    \n    adj[2].push_back(3);\n    adj[3].push_back(2);\n    \n    return 0;\n}`;

function App() {
  const {
    code, setCode,
    inputText, setInputText,
    timeline, currentIndex,
    isProcessing, isRunning,
    currentState, previousState, prevLineText,
    handleRun, handleStop, handleNext, handlePrev
  } = useDebugger(DEFAULT_CODE, "");

  return (
    <div className="ide-container">
      <Toolbar 
        isRunning={isRunning} 
        isProcessing={isProcessing}
        onRun={handleRun} 
        onStep={handleNext} 
        onPrev={handlePrev}
        onStop={handleStop} 
        currentStep={currentIndex}
        totalSteps={timeline.length}
      />
      
      <main className="workspace">
        <Group orientation="horizontal">
          
          {/* COLUMNA 1: Código y Entrada */}
          <Panel defaultSize={30} minSize={20} className="left-panel">
            <Group orientation="vertical">
              <Panel defaultSize={70} minSize={30} className="editor-wrapper">
                <EditorPanel 
                  code={code} 
                  setCode={setCode} 
                  currentLine={currentState.line || null} 
                  isRunning={isRunning} 
                />
              </Panel>
              <Separator className="resize-handle-horizontal" />
              <Panel defaultSize={30} minSize={20} className="input-wrapper">
                <h3>Entrada Estándar (stdin)</h3>
                <textarea 
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  placeholder="Casos de prueba aquí..."
                  readOnly={isRunning}
                />
              </Panel>
            </Group>
          </Panel>

          {/* MANIJA DE REDIMENSIÓN VERTICAL */}
          <Separator className="resize-handle-vertical" />

          {/* COLUMNA 2: Memoria Física (Matriz) y Terminal */}
          <Panel defaultSize={35} minSize={20} className="center-panel">
             <Group orientation="vertical">
              <Panel defaultSize={80} minSize={30} className="memory-wrapper">
                <h3>Estado de la Memoria</h3>
                <MemoryVisualizer 
                  memory={currentState.locals || {}} 
                  previousMemory={previousState?.locals || {}}
                  metadata={currentState.metadata || null} 
                  currentLineText={prevLineText} 
                />
              </Panel>
              <Separator className="resize-handle-horizontal" />
              <Panel defaultSize={20} minSize={10} className="terminal-wrapper">
                <h3>Salida (stdout)</h3>
                <TerminalOutput stdout={currentState.stdout || ""} />
              </Panel>
            </Group>
          </Panel>

          {/* MANIJA DE REDIMENSIÓN VERTICAL */}
          <Separator className="resize-handle-vertical" />

          {/* COLUMNA 3: Estructura Lógica (Grafo/Árbol) */}
          <Panel defaultSize={35} minSize={20} className="right-panel">
            <div className="structure-wrapper" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <h3 style={{ padding: '10px', margin: 0, backgroundColor: '#1e1e1e', borderBottom: '1px solid #333' }}>
                Representación Lógica
              </h3>
              <div style={{ flex: 1, position: 'relative' }}>
                <StructureVisualizer 
                  memory={currentState.locals || {}} 
                  metadata={currentState.metadata || null} 
                  currentLineText={prevLineText}
                />
              </div>
            </div>
          </Panel>

        </Group>
      </main>
    </div>
  );
}

export default App;
