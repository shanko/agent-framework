import React, { useState } from 'react';
import { useNodesState, useEdgesState } from 'reactflow'; // Import this
import GraphEditor from './components/GraphEditor';
import Sidebar from './components/Sidebar';
import NodeInspector from './components/NodeInspector';
import ConsolePanel from './components/ConsolePanel';
import { Activity, Play, Save, Terminal, Download } from 'lucide-react';

const initialNodes = [
    {
        id: '1',
        type: 'task',
        position: { x: 100, y: 150 },
        data: {
            label: 'User Request',
            description: 'Create a ping pong game in Python',
            expected_output: 'A detailed plan and python code'
        }
    },
    {
        id: '2',
        type: 'agent',
        position: { x: 400, y: 150 },
        data: {
            label: 'Manager',
            role: 'Manager',
            goal: 'Oversee the project and coordinate agents',
            backstory: 'You are an experienced project manager.'
        }
    },
    {
        id: '3',
        type: 'task',
        position: { x: 700, y: 150 },
        data: {
            label: 'Execute Script',
            description: 'Run the generated python code',
            expected_output: 'Execution results'
        }
    },
];

const initialEdges = [
    { id: 'e1-2', source: '1', target: '2', animated: true },
    { id: 'e2-3', source: '2', target: '3', animated: true },
];

function App() {
    const [isExecuting, setIsExecuting] = useState(false);
    const [isConsoleOpen, setIsConsoleOpen] = useState(false);
    const [selectedNode, setSelectedNode] = useState(null);
    const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
    const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);

    const handleRun = async () => {
        setIsExecuting(true);
        setIsConsoleOpen(true); // Open console on run
        try {
            const response = await fetch('/api/execute', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ nodes, edges }),
            });
            const data = await response.json();
            console.log('Execution started:', data);
        } catch (error) {
            console.error('Failed to execute pipeline:', error);
        } finally {
            setIsExecuting(false);
        }
    };

    const handleGraphUpdate = (update) => {
        if (update.type === 'active_node') {
            setNodes((nds) =>
                nds.map((node) => ({
                    ...node,
                    data: {
                        ...node.data,
                        active: node.id === update.nodeId
                    }
                }))
            );
            return;
        }

        if (update.type === 'node_status') {
            setNodes((nds) =>
                nds.map((node) => {
                    if (node.id === update.nodeId) {
                        return {
                            ...node,
                            data: {
                                ...node.data,
                                status: update.status // 'thinking', 'success', 'error'
                            }
                        };
                    }
                    return node;
                })
            );
            return;
        }

        if (update.nodes) {
            setNodes((nds) => [...nds, ...update.nodes]);
        }
        if (update.edges) {
            setEdges((eds) => [...eds, ...update.edges]);
        }
    };

    const handleExport = () => {
        const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify({ nodes, edges }, null, 2));
        const downloadAnchorNode = document.createElement('a');
        downloadAnchorNode.setAttribute("href", dataStr);
        downloadAnchorNode.setAttribute("download", "vanaras_workflow.json");
        document.body.appendChild(downloadAnchorNode);
        downloadAnchorNode.click();
        downloadAnchorNode.remove();
    };

    return (
        <div className="h-screen flex flex-col overflow-hidden bg-black text-white font-sans">
            {/* Header */}
            <header className="h-14 border-b border-zinc-800 flex items-center justify-between px-4 bg-zinc-900/80 backdrop-blur-md z-10">
                <div className="flex items-center gap-3">
                    <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-orange-500 to-pink-600 flex items-center justify-center font-bold text-white shadow-lg">V</div>
                    <h1 className="text-lg font-semibold tracking-tight text-zinc-100">Vanaras <span className="text-zinc-500 font-normal">Workflow</span></h1>
                </div>
                <div className="flex items-center gap-2">
                    <button
                        onClick={() => setIsConsoleOpen(!isConsoleOpen)}
                        className={`p-2 rounded hover:bg-zinc-800 transition-colors ${isConsoleOpen ? 'text-orange-500' : 'text-zinc-400'}`}
                        title="Toggle Console"
                    >
                        <Terminal size={18} />
                    </button>
                    <button
                        onClick={handleExport}
                        className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-zinc-400 hover:text-white hover:bg-zinc-800 rounded transition-colors"
                    >
                        <Download size={16} />
                        Export
                    </button>
                    <button className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-zinc-400 hover:text-white hover:bg-zinc-800 rounded transition-colors">
                        <Save size={16} />
                        Save
                    </button>
                    <button
                        onClick={handleRun}
                        className={`flex items-center gap-2 px-4 py-1.5 rounded-full text-sm font-bold transition-all ${isExecuting ? 'bg-zinc-800 cursor-not-allowed text-zinc-500' : 'bg-orange-600 hover:bg-orange-500 text-white shadow-lg shadow-orange-900/20'
                            }`}
                        disabled={isExecuting}
                    >
                        {isExecuting ? <Activity className="animate-spin" size={16} /> : <Play size={16} />}
                        {isExecuting ? 'Running...' : 'Execute'}
                    </button>
                </div>
            </header>

            {/* Main Content */}
            <main className="flex-1 flex overflow-hidden relative">
                <Sidebar />
                <div className="flex-1 relative flex flex-row">
                    <div className="flex-1 h-full relative">
                        <GraphEditor
                            onNodeSelect={setSelectedNode}
                            nodes={nodes}
                            setNodes={setNodes}
                            onNodesChange={onNodesChange}
                            edges={edges}
                            setEdges={setEdges}
                            onEdgesChange={onEdgesChange}
                        />
                        <ConsolePanel
                            isOpen={isConsoleOpen}
                            onClose={() => setIsConsoleOpen(false)}
                            onGraphUpdate={handleGraphUpdate}
                            nodes={nodes}
                        />
                    </div>
                    <NodeInspector
                        selectedNode={selectedNode}
                        setNodes={setNodes}
                        setSelectedNode={setSelectedNode}
                    />
                </div>
            </main>
        </div>
    );
}

export default App;
