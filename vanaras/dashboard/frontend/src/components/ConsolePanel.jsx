import React, { useEffect, useState, useRef } from 'react';
import { Terminal, X, Trash2, Clock, List } from 'lucide-react';

const ConsolePanel = ({ isOpen, onClose, onGraphUpdate, nodes = [] }) => {
    const [logs, setLogs] = useState([]);
    const [activeTab, setActiveTab] = useState('logs'); // 'logs' or 'timeline'
    const bottomRef = useRef(null);

    useEffect(() => {
        const eventSource = new EventSource('/events');

        eventSource.onmessage = (event) => {
            try {
                const logData = JSON.parse(event.data);

                // Handle Graph Updates
                if (logData.type === 'graph_update' && onGraphUpdate) {
                    onGraphUpdate(logData);
                    return; // Don't show as log
                }

                // Handle Node Status Updates
                if (logData.type === 'node_status' && onGraphUpdate) {
                    onGraphUpdate(logData);
                    // We also want to log status changes in the timeline
                }

                // Handle Active Node Updates
                if (logData.type === 'active_node' && onGraphUpdate) {
                    onGraphUpdate(logData);
                    return;
                }

                setLogs((prev) => [...prev, { ...logData, timestamp: new Date().toISOString() }]);
            } catch (e) {
                // Handle plain text logs
                setLogs((prev) => [...prev, { message: event.data, timestamp: new Date().toISOString(), type: 'info' }]);
            }
        };

        eventSource.onerror = (err) => {
            console.error('EventSource failed:', err);
            eventSource.close();
        };

        return () => {
            eventSource.close();
        };
    }, []);

    useEffect(() => {
        if (activeTab === 'logs') {
            bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
        }
    }, [logs, activeTab]);

    const getNodeLabel = (nodeId) => {
        const node = nodes.find(n => n.id === nodeId);
        return node?.data?.label || 'Unknown Agent';
    };

    if (!isOpen) return null;

    return (
        <div className="absolute bottom-0 left-0 right-0 h-72 bg-zinc-900 border-t border-zinc-800 flex flex-col shadow-2xl z-30 transition-transform">
            <div className="flex items-center justify-between px-4 py-2 bg-zinc-900 border-b border-zinc-800">
                <div className="flex items-center gap-4">
                    <button
                        onClick={() => setActiveTab('logs')}
                        className={`flex items-center gap-2 text-sm font-medium transition-colors ${activeTab === 'logs' ? 'text-orange-500' : 'text-zinc-500 hover:text-zinc-300'}`}
                    >
                        <Terminal size={14} />
                        <span>Logs</span>
                    </button>
                    <button
                        onClick={() => setActiveTab('timeline')}
                        className={`flex items-center gap-2 text-sm font-medium transition-colors ${activeTab === 'timeline' ? 'text-orange-500' : 'text-zinc-500 hover:text-zinc-300'}`}
                    >
                        <Clock size={14} />
                        <span>Timeline</span>
                    </button>
                </div>
                <div className="flex items-center gap-2">
                    <button
                        onClick={() => setLogs([])}
                        className="p-1 hover:bg-zinc-800 rounded text-zinc-500 hover:text-red-400 transition-colors"
                        title="Clear Logs"
                    >
                        <Trash2 size={14} />
                    </button>
                    <button
                        onClick={onClose}
                        className="p-1 hover:bg-zinc-800 rounded text-zinc-500 hover:text-white transition-colors"
                    >
                        <X size={14} />
                    </button>
                </div>
            </div>

            <div className="flex-1 overflow-y-auto bg-black text-zinc-300 relative">
                {logs.length === 0 && (
                    <div className="absolute inset-0 flex items-center justify-center text-zinc-600 italic text-xs">
                        Waiting for execution events...
                    </div>
                )}

                {activeTab === 'logs' ? (
                    <div className="p-4 font-mono text-xs space-y-1">
                        {logs.map((log, index) => (
                            <div key={index} className="break-words border-b border-zinc-900/50 pb-1">
                                <span className="text-zinc-600 mr-2">[{new Date(log.timestamp).toLocaleTimeString()}]</span>
                                <span className={log.type === 'error' ? 'text-red-400' : log.type === 'success' ? 'text-green-400' : 'text-zinc-300'}>
                                    {log.message || JSON.stringify(log)}
                                </span>
                            </div>
                        ))}
                        <div ref={bottomRef} />
                    </div>
                ) : (
                    <div className="p-6">
                        <div className="relative border-l-2 border-zinc-800 ml-3 space-y-6">
                            {logs.filter(log => log.type === 'node_status').map((log, index) => {
                                const label = getNodeLabel(log.nodeId);
                                const isThinking = log.status === 'thinking';
                                const isSuccess = log.status === 'success';
                                const isError = log.status === 'error';

                                return (
                                    <div key={index} className="relative pl-6">
                                        <div className={`absolute -left-[9px] top-0 w-4 h-4 rounded-full border-2 bg-black ${isError ? 'border-red-500' :
                                                isSuccess ? 'border-green-500' :
                                                    'border-yellow-500'
                                            }`} />
                                        <div className="flex flex-col">
                                            {/* Timestamp removed as requested */}
                                            <span className={`text-sm font-medium ${isError ? 'text-red-400' :
                                                    isSuccess ? 'text-green-400' :
                                                        'text-yellow-500'
                                                }`}>
                                                {label} {isThinking ? 'is thinking...' : isSuccess ? 'completed task' : 'encountered an error'}
                                            </span>
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default ConsolePanel;
