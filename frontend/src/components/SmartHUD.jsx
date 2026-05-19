import React from 'react';
import '../styles/MemoryVisualizer.css'; // Comparte los estilos del HUD

const SmartHUD = ({ lineText, memory, previousMemory }) => {
  if (!lineText) return null;
  let text = lineText.trim();

  const hudMemory = { ...previousMemory, ...memory };

  if (text.includes("vector<") || text.startsWith("cout") || text === "{" || text === "}") {
    return null;
  }

  let expr = null;
  let keyword = "";
  let content = null;

  if (text.startsWith("for")) {
    const insideFor = text.substring(text.indexOf("(") + 1, text.lastIndexOf(")"));
    const parts = insideFor.split(";");
    
    if (parts.length >= 3) {
      expr = parts[1].trim();
      keyword = "for";
      
      const incExpr = parts[2].trim(); 
      const varMatch = incExpr.match(/([a-zA-Z_]\w*)/);
      if (varMatch) {
        const varName = varMatch[1];
        
        if (memory[varName] === undefined && previousMemory[varName] !== undefined) {
          try {
            const keys = Object.keys(previousMemory);
            const values = keys.map(k => {
               let val = previousMemory[k];
               return val === "[Memoria sin inicializar]" ? 0 : val;
            });
            
            const simulateInc = new Function(...keys, `
              ${incExpr};
              return ${varName};
            `);
            
            hudMemory[varName] = simulateInc(...values);
          } catch (e) {
            hudMemory[varName] = Number(previousMemory[varName]) + 1;
          }
        }
      }
    }
  } else {
    const match = text.match(/(?:if|while)\s*\((.*)\)/);
    if (match) {
      expr = match[1].trim();
      keyword = text.startsWith("if") ? "if" : "while";
    }
  }

  const evaluateMath = (expression) => {
    if (!expression) return null;
    let p = expression;
    
    p = p.replace(/([a-zA-Z_]\w*)\s*\[(.*?)\]/g, (m, arrName, inner) => {
      const idx = evaluateMath(inner);
      if (hudMemory[arrName] && idx !== null && hudMemory[arrName][idx] !== undefined) {
        const val = hudMemory[arrName][idx];
        return val === "[Memoria sin inicializar]" ? 0 : val;
      }
      return m;
    });

    const sortedKeys = Object.keys(hudMemory).sort((a,b) => b.length - a.length);
    sortedKeys.forEach(k => {
      let val = hudMemory[k];
      if (val === "[Memoria sin inicializar]") val = 0; 
      if (typeof val === 'number' || typeof val === 'boolean') {
        p = p.replace(new RegExp(`\\b${k}\\b`, 'g'), val);
      }
    });

    try {
      let jsExpr = p.replace(/==/g, '===').replace(/!=/g, '!==');
      const res = Function(`"use strict"; return (${jsExpr})`)();
      if (typeof res === 'boolean') return res ? 'True' : 'False';
      if (!Number.isFinite(res)) return null;
      return res;
    } catch (e) { return null; }
  };

  const renderTokens = (str) => {
    const tokens = str.split(/(\s+|==|<=|>=|!=|\+=|-=|\*=|\/=|&&|\|\||[=+\-*/%<>()\[\]])/).filter(t => t.trim().length > 0);

    return tokens.map((token, idx) => {
      if (hudMemory[token] !== undefined && Array.isArray(hudMemory[token])) {
        return <span key={idx} className="hud-operator" style={{color:'#9cdcfe'}}>{token}</span>;
      }
      if (hudMemory[token] !== undefined) {
        return (
          <div key={idx} className="ghost-node">
            <div className="ghost-name">{token}</div>
            <div className="ghost-value">{hudMemory[token]}</div>
          </div>
        );
      }
      if (/^[a-zA-Z_]\w*$/.test(token) && !['if','while','for','cin','std'].includes(token)) {
        return (
          <div key={idx} className="ghost-node empty-ghost">
            <div className="ghost-name">{token}</div>
            <div className="ghost-value">?</div>
          </div>
        );
      }
      return <span key={idx} className="hud-operator">{token}</span>;
    });
  };

  if (expr) {
    const res = evaluateMath(expr);
    const color = res === 'True' ? '#4caf50' : '#f44747'; 
    content = (
      <>
        <span className="hud-keyword">{keyword}</span>
        {renderTokens(`(${expr})`)}
        {res !== null && (
          <>
            <span className="hud-arrow">➜</span>
            <span style={{color, fontWeight:'bold', fontSize:'18px'}}>{res}</span>
          </>
        )}
      </>
    );
  } else if (text.includes("=") && !text.includes("cin >>") && !text.includes("cout <<")) {
    const parts = text.split("=");
    const left = parts[0].trim().replace(/^(int|long|float|double|char|bool)\s+/, "").split(",").pop().trim();
    const right = parts.slice(1).join("=").split(",")[0].replace(";", "").trim();
    const res = evaluateMath(right);

    content = (
      <>
        {renderTokens(left)}
        <span className="hud-operator">=</span>
        {renderTokens(right)}
        {res !== null && (
          <>
            <span className="hud-arrow">➜</span>
            <span style={{color:'#b5cea8', fontWeight:'bold', fontSize:'18px'}}>{res}</span>
          </>
        )}
      </>
    );
  } else if (text.startsWith("cin >>")) {
    const target = text.replace("cin >>", "").replace(";", "").trim();
    content = (
      <>
        <span className="hud-keyword" style={{color: '#c586c0'}}>cin &gt;&gt;</span>
        {renderTokens(target)}
      </>
    );
  }

  if (!content) return null;
  return <div className="expression-hud">{content}</div>;
};

export default SmartHUD;
