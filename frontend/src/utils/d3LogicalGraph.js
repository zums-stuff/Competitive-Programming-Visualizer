import * as d3 from 'd3';

// --- FUERZA FÍSICA PERSONALIZADA (Repulsión Arista-Nodo) ---
function forceEdgeNodeCollision(radius) {
  let nodes, links;

  function force(alpha) {
    for (let i = 0; i < nodes.length; i++) {
      let n = nodes[i];
      for (let j = 0; j < links.length; j++) {
        let l = links[j];
        
        if (n.id === l.source.id || n.id === l.target.id) continue;

        let dx = l.target.x - l.source.x;
        let dy = l.target.y - l.source.y;
        let l2 = dx * dx + dy * dy;

        if (l2 === 0) continue;

        let t = ((n.x - l.source.x) * dx + (n.y - l.source.y) * dy) / l2;
        t = Math.max(0, Math.min(1, t)); 

        let closestX = l.source.x + t * dx;
        let closestY = l.source.y + t * dy;

        let distX = n.x - closestX;
        let distY = n.y - closestY;
        let distance = Math.sqrt(distX * distX + distY * distY);

        if (distance > 0 && distance < radius) {
          let strength = (radius - distance) / distance * alpha * 0.8;
          n.vx += distX * strength;
          n.vy += distY * strength;
        }
      }
    }
  }

  force.initialize = function(_nodes) { nodes = _nodes; };
  force.links = function(_links) { links = _links; return force; };
  return force;
}

// --- MOTOR GRÁFICO PRINCIPAL ---
export const updateLogicalGraph = (svgElement, wrapperElement, memory, metadata, simulationRef, nodesRef, linksRef) => {
  if (!metadata?.structures) return null;
  let graphVarName = null;
  for (const [varName, type] of Object.entries(metadata.structures)) {
    if (type === 'graph' && memory[varName]) {
      graphVarName = varName;
      break;
    }
  }
  if (!graphVarName) return null;
  
  const adjList = memory[graphVarName];
  if (!Array.isArray(adjList)) return null;

  const width = wrapperElement.clientWidth || 400;
  const height = wrapperElement.clientHeight || 400;

  let svg = d3.select(svgElement);
  svg.attr("width", "100%").attr("height", "100%").style("background-color", "#0f0f0f");

  // EL FIX: Forzamos la actualización de la flecha fuera del condicional
  // Usamos un triángulo cerrado y sólido L-L-L-Z
  let defs = svg.select("defs");
  if (defs.empty()) defs = svg.append("defs");

  let marker = defs.select("#arrow");
  if (marker.empty()) marker = defs.append("marker").attr("id", "arrow");

  marker.attr("viewBox", "0 -5 10 10")
    .attr("refX", 10) // Usamos refX=10, el tip de la flecha (10,0), para la junta exacta
    .attr("refY", 0)
    .attr("markerWidth", 7)
    .attr("markerHeight", 7)
    .attr("orient", "auto");

  let markerPath = marker.select("path");
  if (markerPath.empty()) markerPath = marker.append("path");

  markerPath.attr("fill", "#555").attr("d", "M 0,-5 L 10,0 L 0,5 Z"); // Sólido y cerrado

  let g = svg.select("g.main-container");
  
  if (g.empty()) {
    g = svg.append("g").attr("class", "main-container");
    const zoom = d3.zoom()
      .scaleExtent([0.1, 4])
      .on("zoom", (e) => g.attr("transform", e.transform));
    svg.call(zoom);

    g.append("g").attr("class", "links-group");
    g.append("g").attr("class", "nodes-group");
  }

  const linksGroup = g.select("g.links-group");
  const nodesGroup = g.select("g.nodes-group");

  const idealNodesMap = new Map();
  const linkMap = new Map();

  adjList.forEach((neighbors, u) => {
    if (!idealNodesMap.has(u)) idealNodesMap.set(u, { id: u });
    if (Array.isArray(neighbors)) {
      neighbors.forEach(v => {
        if (v !== "[Memoria sin inicializar]") {
          if (!idealNodesMap.has(v)) idealNodesMap.set(v, { id: v });
          
          const minNode = Math.min(u, v);
          const maxNode = Math.max(u, v);
          const edgeId = `${minNode}-${maxNode}`;

          if (!linkMap.has(edgeId)) {
            linkMap.set(edgeId, { source: u, target: v, id: edgeId, isBidirectional: false });
          } else {
            const existingLink = linkMap.get(edgeId);
            existingLink.isBidirectional = true;
          }
        }
      });
    }
  });

  const idealNodes = Array.from(idealNodesMap.values());
  const idealLinks = Array.from(linkMap.values());
  const oldNodes = nodesRef.current;
  
  const finalNodes = idealNodes.map(newNode => {
    const oldNode = oldNodes.find(n => n.id === newNode.id);
    if (oldNode) {
        return { ...newNode, x: oldNode.x, y: oldNode.y, vx: oldNode.vx, vy: oldNode.vy };
    }
    return { ...newNode, x: width / 2, y: height / 2 }; 
  });

  nodesRef.current = finalNodes;
  linksRef.current = idealLinks;

  let simulation = simulationRef.current;

  if (!simulation) {
    const edgeRepulsionForce = forceEdgeNodeCollision(35).links(idealLinks);

    simulation = d3.forceSimulation(finalNodes)
      .force("link", d3.forceLink(idealLinks).id(d => d.id).distance(100))
      .force("charge", d3.forceManyBody().strength(-200)) 
      .force("edgeRepulsion", edgeRepulsionForce)
      .force("x", d3.forceX(width / 2).strength(0.05))
      .force("y", d3.forceY(height / 2).strength(0.05));
    
    simulationRef.current = simulation;
  } else {
    simulation.nodes(finalNodes);
    simulation.force("link").links(idealLinks);
    simulation.force("edgeRepulsion").links(idealLinks);
    simulation.alpha(0.3).restart(); 
  }

  const link = linksGroup.selectAll("path.link-edge").data(idealLinks, d => d.id);
  link.exit().remove();
  
  const finalLinkSelection = link.enter().append("path")
    .attr("class", "link-edge")
    .attr("stroke", "#555")
    .attr("stroke-width", 2)
    .attr("fill", "none")
    .merge(link)
    .attr("marker-end", d => d.isBidirectional ? null : "url(#arrow)");

  const node = nodesGroup.selectAll("g.node-element").data(finalNodes, d => d.id);
  node.exit().remove();
  
  const nodeEnter = node.enter().append("g")
    .attr("class", "node-element")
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

  nodeEnter.append("circle")
    .attr("r", 20)
    .attr("fill", "#1e1e1e")
    .attr("stroke", "#c586c0")
    .attr("stroke-width", 2);

  nodeEnter.append("text")
    .attr("dy", 5)
    .attr("text-anchor", "middle")
    .attr("fill", "#d4d4d4")
    .style("font-size", "16px")
    .style("font-family", "monospace")
    .style("font-weight", "bold")
    .text(d => d.id);

  const finalNodeSelection = nodeEnter.merge(node);

  simulation.on("tick", ticked);

  function ticked() {
    finalLinkSelection.attr("d", d => {
        const x1 = d.source.x;
        const y1 = d.source.y;
        const x2 = d.target.x;
        const y2 = d.target.y;

        const dx = x2 - x1;
        const dy = y2 - y1;
        const dr = Math.sqrt(dx * dx + dy * dy);

        // Si es bidireccional, lo dibujamos como línea recta para mantener la simetría
        if (d.isBidirectional) {
            return `M${x1},${y1}L${x2},${y2}`;
        }

        // LÓGICA DE CURVATURA Y JUNTA EXACTA PARA GRAFOS DIRIGIDOS
        
        // 1. Punto de control Bezier
        const midX = (x1 + x2) / 2;
        const midY = (y1 + y2) / 2;
        const normX = -dy / (dr || 1);
        const normY = dx / (dr || 1);
        const curvatureOffset = 15; 
        const cx = midX + (normX * curvatureOffset);
        const cy = midY + (normY * curvatureOffset);

        // 2. EL FIX DEFINITIVO: Detenemos la línea exactamante en el borde del nodo
        const nodeRadius = 20;
        const targetX_fixed = x2 - (dx / (dr || 1) * nodeRadius);
        const targetY_fixed = y2 - (dy / (dr || 1) * nodeRadius);

        // 3. Retornamos el comando SVG curvo con el endpoint fijo
        return `M${x1},${y1} Q${cx},${cy} ${targetX_fixed},${targetY_fixed}`;
    });

    finalNodeSelection.attr("transform", d => `translate(${d.x},${d.y})`);
  }

  return simulation;
};
