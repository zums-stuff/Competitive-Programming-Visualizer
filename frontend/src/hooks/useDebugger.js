import { useState } from 'react';
import { getExecutionTrace } from '../services/api';

export const useDebugger = (initialCode, initialInput) => {
  const [code, setCode] = useState(initialCode);
  const [inputText, setInputText] = useState(initialInput);
  
  // Estados del Viaje en el Tiempo
  const [timeline, setTimeline] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isRunning, setIsRunning] = useState(false);

  const handleRun = async () => {
    setIsProcessing(true);
    try {
      const data = await getExecutionTrace(code, inputText);
      if (data.trace && data.trace.length > 0) {
        setTimeline(data.trace);
        setCurrentIndex(0);
        setIsRunning(true);
      } else {
        alert("No se generó ninguna traza de ejecución.");
      }
    } catch (error) {
      alert("Error al conectar con el motor GDB.");
      console.error(error);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleStop = () => {
    setIsRunning(false);
    setTimeline([]);
    setCurrentIndex(0);
  };

  const handleNext = () => {
    if (currentIndex < timeline.length - 1) {
      setCurrentIndex(prev => prev + 1);
    }
  };

  const handlePrev = () => {
    if (currentIndex > 0) {
      setCurrentIndex(prev => prev - 1);
    }
  };

  const currentState = timeline[currentIndex] || {};
  const previousState = currentIndex > 0 ? timeline[currentIndex - 1] : {};
  const prevLineText = previousState.line ? code.split('\n')[previousState.line - 1] : "";

  return {
    code, setCode,
    inputText, setInputText,
    timeline, currentIndex,
    isProcessing, isRunning,
    currentState, previousState, prevLineText,
    handleRun, handleStop, handleNext, handlePrev
  };
};
