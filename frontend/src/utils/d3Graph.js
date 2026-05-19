import * as d3 from 'd3';

export const drawMemoryGraph = (svgElement, wrapperElement, memory, metadata, nodesStateRef) => {
  const width = wrapperElement.clientWidth || 800;
  const height = wrapperElement.clientHeight || 600;

  const currentTransform = d3.zoomTransform(svgElement);
  const spawnX = (width / 2 - currentTransform.x) / currentTransform.k;
  const spawnY = (height / 2 - currentTransform.y) / currentTransform.k;

  // NUEVO: Constante para el espaciado entre filas
  const rowPadding = 10; //

  // 1. Detección Inteligente de Tipos de Datos (Escalabilidad)
  const nodesData = Object.entries(memory).map(([id, value]) => {
    const isArray = Array.isArray(value);
    // Verificamos si es un arreglo 2D (Matriz)
    const isMatrix = isArray && value.length > 0 && Array.isArray(value[0]);
    
    const type = isMatrix ? 'matrix' : (isArray ? 'array' : (typeof value === 'object' && value !== null ? 'struct' : 'primitive'));
    
    let widthCalc = 60;
    let heightCalc = 60;

    if (isMatrix) {
      // Dimensiones de la matriz para la física
      const rows = value.length;
      const maxCols = Math.max(...value.map(row => Array.isArray(row) ? row.length : 0), 1);
      widthCalc = maxCols * 40 + 20; // +20 para el índice izquierdo
      // MODIFICADO: Ajuste de altura para incluir el padding entre filas
      heightCalc = rows * (40 + rowPadding) + 40;   // +40 para el título y el índice superior
    } else if (isArray) {
      widthCalc = value.length * 40;
    }

    const existingNode = nodesStateRef.current.get(id);

    return {
      id, value, type,
      width: widthCalc, height: heightCalc,
      x: existingNode ? existingNode.x : spawnX + (Math.random() * 20 - 10),
      y: existingNode ? existingNode.y : spawnY + (Math.random() * 20 - 10),
      fx: existingNode ? existingNode.fx : null, 
      fy: existingNode ? existingNode.fy : null,
      vx: existingNode ? existingNode.vx : 0,
      vy: existingNode ? existingNode.vy : 0
    };
  });

  d3.select(svgElement).selectAll("*").remove();

  const svg = d3.select(svgElement)
    .attr("width", "100%")
    .attr("height", "100%")
    .style("background-color", "#0f0f0f");

  const g = svg.append("g");

  const zoom = d3.zoom()
    .scaleExtent([0.2, 3])
    .on("zoom", (event) => g.attr("transform", event.transform));
  svg.call(zoom);
  svg.call(zoom.transform, currentTransform);

  const simulation = d3.forceSimulation(nodesData)
    .force("charge", d3.forceManyBody().strength(-20)) 
    .alphaDecay(0.05)
    .on("tick", ticked);

  const node = g.selectAll(".node")
    .data(nodesData)
    .enter().append("g")
    .attr("class", "node")
    .call(d3.drag()
      .on("start", (event, d) => {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x; d.fy = d.y;
      })
      .on("drag", (event, d) => {
        d.fx = event.x; d.fy = event.y;
      })
      .on("end", (event, d) => {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null; d.fy = null;
      }));

  // Renderizado de Primitivos
  const primitives = node.filter(d => d.type === 'primitive');
  primitives.append("rect")
    .attr("width", 40).attr("height", 50).attr("x", -20).attr("y", -25)
    .attr("rx", 6).attr("fill", "#1e1e1e").attr("stroke", "#333");
  primitives.append("path")
    .attr("d", "M-20,-15 Q-20,-25 -14,-25 L14,-25 Q20,-25 20,-15 L20,-5 L-20,-5 Z")
    .attr("fill", "#2d2d2d");
  primitives.append("text")
    .attr("y", -12).attr("text-anchor", "middle").attr("fill", "#569cd6")
    .style("font-size", "10px").style("font-family", "monospace").style("font-weight", "bold")
    .text(d => d.id);
  primitives.append("text")
    .attr("y", 15).attr("text-anchor", "middle").attr("fill", "#b5cea8")
    .style("font-size", "14px").style("font-family", "monospace")
    .text(d => d.value === "[Memoria sin inicializar]" ? "?" : d.value);

  // Renderizado de Arrays 1D
  const arrays = node.filter(d => d.type === 'array');
  const cellWidth = 40;
  arrays.each(function(d) {
    const arrayGroup = d3.select(this);
    const startX = -(d.width / 2);
    const arrayPointers = metadata?.pointers?.[d.id] || [];
    const activePointers = arrayPointers.filter(p => memory[p] !== undefined);

    d.value.forEach((val, i) => {
      const cellX = startX + (i * cellWidth);
      const isGarbage = val === "[Memoria sin inicializar]";

      arrayGroup.append("rect")
        .attr("x", cellX).attr("y", -20).attr("width", cellWidth).attr("height", 40)
        .attr("fill", "#1e1e1e").attr("stroke", "#444");

      arrayGroup.append("text")
        .attr("x", cellX + (cellWidth / 2)).attr("y", 5).attr("text-anchor", "middle")
        .attr("fill", isGarbage ? "#f44747" : "#d4d4d4")
        .style("font-size", "14px").style("font-family", "monospace")
        .text(isGarbage ? "?" : val);

      arrayGroup.append("text")
        .attr("x", cellX + (cellWidth / 2)).attr("y", -28).attr("text-anchor", "middle")
        .attr("fill", "#666").style("font-size", "11px").style("font-family", "monospace")
        .text(i);

      const cellPointers = activePointers.filter(p => memory[p] === i);
      cellPointers.forEach((pName, pIndex) => {
        const pointerY = 35 + (pIndex * 18); 
        arrayGroup.append("rect")
          .attr("x", cellX + (cellWidth / 2) - 12).attr("y", pointerY)
          .attr("width", 24).attr("height", 14).attr("rx", 3).attr("fill", "#c586c0");
        arrayGroup.append("text")
          .attr("x", cellX + (cellWidth / 2)).attr("y", pointerY + 10).attr("text-anchor", "middle")
          .attr("fill", "white").style("font-size", "10px").style("font-family", "monospace")
          .style("font-weight", "bold").text(pName);
        arrayGroup.append("path")
          .attr("d", `M${cellX + (cellWidth / 2)},${pointerY} L${cellX + (cellWidth / 2) - 4},${pointerY - 5} L${cellX + (cellWidth / 2) + 4},${pointerY - 5} Z`)
          .attr("fill", "#c586c0");
      });
    });
  });

  // NUEVO: Renderizado de Matrices y Listas de Adyacencia (Arreglos Dentados)
  const matrices = node.filter(d => d.type === 'matrix');
  matrices.each(function(d) {
    const group = d3.select(this);
    const cellW = 40;
    const cellH = 40;
    
    const startX = -(d.width / 2) + 15; 
    const startY = -(d.height / 2) + 20; 

    // Título de la matriz / grafo
    group.append("text")
      .attr("x", 0).attr("y", startY - 15).attr("text-anchor", "middle")
      .attr("fill", "#569cd6").style("font-size", "14px")
      .style("font-family", "monospace").style("font-weight", "bold")
      .text(d.id);

    // FIX: Calcular la columna máxima absoluta para dibujar los índices superiores correctamente
    const maxCols = Math.max(...d.value.map(row => Array.isArray(row) ? row.length : 0), 1);

    // Dibujar los índices de columna (X) una sola vez arriba
    for (let c = 0; c < maxCols; c++) {
      const cellX = startX + (c * cellW);
      group.append("text")
        .attr("x", cellX + (cellW / 2)).attr("y", startY - 5)
        .attr("text-anchor", "middle").attr("fill", "#666")
        .style("font-size", "11px").style("font-family", "monospace")
        .text(c);
    }

    // Dibujar las celdas y los índices de fila
    d.value.forEach((row, r) => {
      if (!Array.isArray(row)) return;

      // MODIFICADO: Cálculo de la coordenada Y para incluir el padding acumulado
      const currentRowY = startY + (r * (cellH + rowPadding)); //

      // Índice de fila (Y) -> Representa el Nodo origen (u)
      group.append("text")
        .attr("x", startX - 15).attr("y", currentRowY + 25) //
        .attr("text-anchor", "middle").attr("fill", "#666")
        .style("font-size", "11px").style("font-family", "monospace")
        .text(r);

      row.forEach((val, c) => {
        const cellX = startX + (c * cellW);
        const cellY = currentRowY; // MODIFICADO
        const isGarbage = val === "[Memoria sin inicializar]";

        group.append("rect")
          .attr("x", cellX).attr("y", cellY).attr("width", cellW).attr("height", cellH)
          .attr("fill", "#1e1e1e").attr("stroke", "#444");

        // El valor -> Representa el Nodo destino (v) o el peso
        group.append("text")
          .attr("x", cellX + (cellW / 2)).attr("y", cellY + 25)
          .attr("text-anchor", "middle")
          .attr("fill", isGarbage ? "#f44747" : "#d4d4d4")
          .style("font-size", "14px").style("font-family", "monospace")
          .text(isGarbage ? "?" : val);
      });
    });
  });

  // Motor Físico (sin cambios, usa el ancho/alto calculado dinámicamente)
  function ticked() {
    const padding = 20; 

    for (let i = 0; i < nodesData.length; i++) {
      for (let j = i + 1; j < nodesData.length; j++) {
        let a = nodesData[i], b = nodesData[j];
        let dx = a.x - b.x, dy = a.y - b.y;
        if (dx === 0) dx = 0.01;
        if (dy === 0) dy = 0.01;

        let minX = (a.width + b.width) / 2 + padding;
        let minY = (a.height + b.height) / 2 + padding;

        if (Math.abs(dx) < minX && Math.abs(dy) < minY) {
          let overlapX = minX - Math.abs(dx), overlapY = minY - Math.abs(dy);
          if (overlapX < overlapY) {
            let adjust = (overlapX / 2) * Math.sign(dx);
            if (a.fx === null) a.x += adjust;
            if (b.fx === null) b.x -= adjust;
          } else {
            let adjust = (overlapY / 2) * Math.sign(dy);
            if (a.fy === null) a.y += adjust;
            if (b.fy === null) b.y -= adjust;
          }
        }
      }
    }
    node.attr("transform", d => `translate(${d.x},${d.y})`);
    nodesData.forEach(n => nodesStateRef.current.set(n.id, n));
  }

  return simulation;
};
