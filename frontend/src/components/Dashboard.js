import React, { useEffect, useRef } from 'react';
import * as vegaEmbed from 'vega-embed';
import './Dashboard.css';

const Dashboard = ({ visualizations }) => {
  const containerRef = useRef(null);

  useEffect(() => {
    if (visualizations.length > 0 && containerRef.current) {
      containerRef.current.innerHTML = '';
      
      visualizations.forEach((viz, idx) => {
        const vizContainer = document.createElement('div');
        vizContainer.className = 'visualization-container';
        vizContainer.id = `viz-${viz.id}`;
        containerRef.current.appendChild(vizContainer);

        vegaEmbed.default(`#viz-${viz.id}`, viz.spec, {
          actions: true,
          tooltip: true,
          renderer: 'svg'
        }).catch(err => {
          console.error('Error rendering visualization:', err);
        });
      });
    }
  }, [visualizations]);

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>Visualizations</h2>
        <p>Interactive charts generated from your queries</p>
      </div>
      <div className="dashboard-content" ref={containerRef}>
        {visualizations.length === 0 && (
          <div className="empty-dashboard">
            <p>No visualizations yet. Ask a question to generate charts!</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;

