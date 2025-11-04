import React, { useState } from 'react';
import './App.css';
import ChatInterface from './components/ChatInterface';
import Dashboard from './components/Dashboard';
import axios from 'axios';

// 规范化 API 基址，避免出现双斜杠
const rawBase = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const API_BASE_URL = rawBase.replace(/\/+$/, '');

function App() {
  const [messages, setMessages] = useState([]);
  const [visualizations, setVisualizations] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSendMessage = async (query) => {
    const userMessage = { role: 'user', content: query, timestamp: new Date() };
    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      // 后端需要 message 字段（已与后端对齐）
      const response = await axios.post(`${API_BASE_URL}/api/chat`, {
        message: query,
      }, {
        headers: { 'Content-Type': 'application/json' },
      });

      const { summary, data, visualization } = response.data || {};

      const assistantMessage = {
        role: 'assistant',
        content: summary ?? 'No summary returned.',
        data: data ?? {},
        visualization: visualization ?? {},
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, assistantMessage]);

      // 如果有可视化配置，加入仪表盘
      if (visualization && Object.keys(visualization).length > 0) {
        setVisualizations((prev) => [
          ...prev,
          {
            id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
            spec: visualization,
            title: visualization.description || 'Visualization',
          },
        ]);
      }
    } catch (error) {
      // 统一、可读的错误信息
      const detail = error.response?.data?.detail;
      const msg =
        typeof detail === 'string'
          ? detail
          : detail
          ? JSON.stringify(detail)
          : error.message || 'Unknown error';

      const errorMessage = {
        role: 'assistant',
        content: `Error: ${msg}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>SciSciNet Analysis Chatbot</h1>
        <p>Ask questions about scientific publications and get interactive visualizations</p>
      </header>

      <div className="app-content">
        <div className="chat-section">
          <ChatInterface
            messages={messages}
            onSendMessage={handleSendMessage}
            loading={loading}
          />
        </div>

        <div className="dashboard-section">
          <Dashboard visualizations={visualizations} />
        </div>
      </div>
    </div>
  );
}

export default App;
