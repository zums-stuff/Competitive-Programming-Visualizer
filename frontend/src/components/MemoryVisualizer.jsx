import React, { useEffect, useRef } from 'react';
import SmartHUD from './SmartHUD';
import { drawMemoryGraph } from '../utils/d3Graph';
import '../styles/MemoryVisualizer.css';

const MemoryVisualizer = ({ memory, previousMemory, metadata, currentLineText }) => {
  const svgRef = useRef();
  const wrapperRef = useRef();
  const nodesStateRef = useRef(new Map()); 

  useEffect(() => {
    if (!memory || Object.keys(memory).length === 0) return;

    // Delegamos todo el dibujo y cálculo a nuestra nueva utilidad
    const simulation = drawMemoryGraph(
      svgRef.current, 
      wrapperRef.current, 
      memory, 
      metadata, 
      nodesStateRef
    );

    return () => simulation.stop();
  }, [memory, metadata]); 

  if (!memory || Object.keys(memory).length === 0) {
    return <div className="empty-memory">{"Esperando inicialización..."}</div>;
  } 

  return (
    <div ref={wrapperRef} className="memory-board-spatial">
      <svg ref={svgRef}></svg>
      <SmartHUD lineText={currentLineText} memory={memory} previousMemory={previousMemory} />
      <div className="spatial-controls">
        <span>Mouse Left: Move Around | Mouse Wheel: Zoom | Mouse Left (on a node): Move Node Around</span>
      </div>
    </div>
  );
};

export default MemoryVisualizer;
