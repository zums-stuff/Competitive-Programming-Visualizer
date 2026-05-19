import React, { useEffect, useRef } from 'react';
import { updateLogicalGraph } from '../utils/d3LogicalGraph'; // <-- Cambiamos draw por update
import '../styles/MemoryVisualizer.css'; 

const StructureVisualizer = ({ memory, metadata }) => {
  const svgRef = useRef();
  const wrapperRef = useRef();
  
  // NUEVO: Usamos referencias para mantener el estado de D3 vivo entre pasos
  const simulationRef = useRef(null);
  const nodesRef = useRef([]); // Guarda las posiciones x, y de los nodos
  const linksRef = useRef([]); // Guarda los enlaces

  useEffect(() => {
    // Si no hay memoria o no hay etiqueta de grafo, detenemos cualquier simulación activa
    if (!memory || Object.keys(memory).length === 0 || !metadata?.structures) {
        if (simulationRef.current) {
            simulationRef.current.stop();
            simulationRef.current = null;
        }
        return;
    }

    // EL FIX: En lugar de borrar y dibujar, llamamos a una función que "actualiza"
    // Le pasamos las referencias para que mantenga los estados anteriores.
    simulationRef.current = updateLogicalGraph(
      svgRef.current, 
      wrapperRef.current, 
      memory, 
      metadata,
      simulationRef, // Mandamos la referencia de la simulación
      nodesRef,      // Mandamos la referencia de los nodos antiguos
      linksRef       // Mandamos la referencia de los enlaces antiguos
    );

    // Al desmontar el componente, nos aseguramos de detener la simulación
    return () => {
      if (simulationRef.current) simulationRef.current.stop();
    };
  }, [memory, metadata]); // Se ejecuta cuando cambian los datos

  // Pantallas de espera
  if (!memory || Object.keys(memory).length === 0) {
    return <div className="empty-memory">{"Esperando datos..."}</div>;
  } 
  
  if (!metadata?.structures || Object.keys(metadata.structures).length === 0) {
    return (
      <div className="empty-memory" style={{ textAlign: 'center', padding: '20px' }}>
        Añade <br/> <span style={{color: '#c586c0'}}>// @viz graph tu_variable</span> <br/> en tu código C++ para ver la estructura.
      </div>
    );
  }

  return (
    <div ref={wrapperRef} className="memory-board-spatial" style={{ width: '100%', height: '100%' }}>
      <svg ref={svgRef}></svg>
      <div className="spatial-controls">
        <span>Mouse Left: Arrastrar Nodos | Rueda: Zoom</span>
      </div>
    </div>
  );
};

export default StructureVisualizer;
