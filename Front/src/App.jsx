import { useState, useEffect } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import './App.css'; // Importamos los nuevos estilos

// Registrar componentes
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

function App() {
  const [data, setData] = useState({ ear: 0, contador: 0, alerta: false });
  const [history, setHistory] = useState(new Array(20).fill(0));
  
  // IP DE TU RASPBERRY
  const API_URL = "http://192.168.31.172:5000"; 

  useEffect(() => {
    const interval = setInterval(() => {
      fetch(`${API_URL}/status`)
        .then(res => res.json())
        .then(val => {
          setData(val);
          setHistory(prev => {
            const newHist = [...prev, val.ear];
            if (newHist.length > 20) newHist.shift();
            return newHist;
          });
        })
        .catch(err => console.error("Error:", err));
    }, 200);
    return () => clearInterval(interval);
  }, []);

  // Configuración de la gráfica estilo "Neon"
  const chartData = {
    labels: history.map(() => ''),
    datasets: [
      {
        label: 'Apertura Ocular (EAR)',
        data: history,
        borderColor: data.alerta ? '#ff2a6d' : '#05d9e8', // Rojo si alerta, Cyan si normal
        backgroundColor: (context) => {
          const ctx = context.chart.ctx;
          const gradient = ctx.createLinearGradient(0, 0, 0, 200);
          gradient.addColorStop(0, data.alerta ? 'rgba(255, 42, 109, 0.5)' : 'rgba(5, 217, 232, 0.5)');
          gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
          return gradient;
        },
        fill: true,
        tension: 0.4,
        pointRadius: 0, // Ocultar puntos para línea limpia
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        min: 0,
        max: 0.4,
        grid: { color: '#333' },
        ticks: { color: '#888' }
      },
      x: { display: false } // Ocultar rejilla X
    },
    plugins: {
      legend: { display: false },
      tooltip: { 
        mode: 'index', 
        intersect: false,
        backgroundColor: 'rgba(0,0,0,0.8)',
        titleColor: '#fff',
        bodyColor: '#fff'
      }
    }
  };

  return (
    <div className={`dashboard-container ${data.alerta ? 'alert-mode' : ''}`}>
      <nav className="navbar">
        <div className="logo">FATIGUE<span>GUARD</span> AI</div>
        <div className="status-badge">
          <span className={`dot ${data.alerta ? 'red' : 'green'}`}></span>
          {data.alerta ? 'PELIGRO DETECTADO' : 'SISTEMA ONLINE'}
        </div>
      </nav>

      <main className="grid-layout">
        {/* VIDEO CARD */}
        <div className="card video-card">
          <div className="card-header">
            <h3>TRANSMISIÓN EN VIVO</h3>
            <span className="live-tag">● LIVE</span>
          </div>
          <div className="video-wrapper">
            {/* Clase 'rotated' para arreglar el video de lado */}
            <img 
              src={`${API_URL}/video_feed`} 
              alt="Driver Feed" 
              className="video-feed rotated" 
            />
            {/* Overlay para efecto tecnológico */}
            <div className="scan-line"></div>
            <div className="corner-brackets"></div>
          </div>
        </div>

        {/* STATS COLUMN */}
        <div className="stats-column">
          
          {/* ESTADO CARD */}
          <div className={`card status-card ${data.alerta ? 'danger' : 'safe'}`}>
            <h3>ESTADO DEL CONDUCTOR</h3>
            <div className="status-value">
              {data.alerta ? 'DURMIENDO' : 'DESPIERTO'}
            </div>
            <div className="status-sub">
              Contador de cuadros: <strong>{data.contador} / 15</strong>
            </div>
          </div>

          {/* DATOS CARD */}
          <div className="card metrics-card">
            <div className="metric">
              <span>Nivel EAR</span>
              <div className="digital-number">{data.ear.toFixed(2)}</div>
            </div>
            <div className="metric">
              <span>Umbral</span>
              <div className="digital-number">0.15</div>
            </div>
          </div>

          {/* GRAFICA CARD */}
          <div className="card chart-card">
            <h3>HISTORIAL EAR</h3>
            <div className="chart-container">
              <Line data={chartData} options={chartOptions} />
            </div>
          </div>

        </div>
      </main>
    </div>
  );
}

export default App;