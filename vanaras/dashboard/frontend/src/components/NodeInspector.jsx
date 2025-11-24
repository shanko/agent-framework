import React, { useEffect, useState } from 'react';
import { X } from 'lucide-react';

const NodeInspector = ({ selectedNode, setNodes, setSelectedNode }) => {
    const [data, setData] = useState(selectedNode?.data || {});

    useEffect(() => {
        setData(selectedNode?.data || {});
    }, [selectedNode]);

    if (!selectedNode) {
        return (
            <aside className="w-80 bg-zinc-900 border-l border-zinc-800 p-6 flex flex-col items-center justify-center text-center shadow-xl z-20">
                <div className="text-zinc-600 mb-2">
                    <svg className="w-12 h-12 mx-auto opacity-20" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 15l-2 5L9 9l11 4-5 2zm0 0l5 5M7.188 2.239l.777 2.897M5.136 7.965l-2.898-.777M13.95 4.05l-2.122 2.122m-5.657 5.656l-2.12 2.122" />
                    </svg>
                </div>
                <h3 className="text-zinc-400 font-medium">No Node Selected</h3>
                <p className="text-xs text-zinc-500 mt-1">Click on a node to edit its properties.</p>
            </aside>
        );
    }

    const handleChange = (field, value) => {
        const newData = { ...data, [field]: value };
        setData(newData);

        // Update the actual node in the graph
        setNodes((nds) =>
            nds.map((node) => {
                if (node.id === selectedNode.id) {
                    return { ...node, data: newData };
                }
                return node;
            })
        );
    };

    return (
        <aside className="w-80 bg-zinc-900 border-l border-zinc-800 flex flex-col shadow-xl z-20">
            <div className="p-4 border-b border-zinc-800 flex justify-between items-center bg-zinc-900">
                <h2 className="font-bold text-zinc-200">Properties</h2>
                <button onClick={() => setSelectedNode(null)} className="text-zinc-400 hover:text-white transition-colors">
                    <X size={16} />
                </button>
            </div>

            <div className="p-4 space-y-4 overflow-y-auto flex-1">
                <div>
                    <label className="block text-xs font-bold text-zinc-500 uppercase mb-1">Label</label>
                    <input
                        type="text"
                        value={data.label || ''}
                        onChange={(e) => handleChange('label', e.target.value)}
                        className="w-full bg-zinc-800 border border-zinc-700 rounded px-3 py-2 text-sm text-white focus:border-orange-500 focus:outline-none transition-colors"
                    />
                </div>

                {selectedNode.type === 'agent' && (
                    <>
                        <div>
                            <label className="block text-xs font-bold text-zinc-500 uppercase mb-1">Role</label>
                            <input
                                type="text"
                                value={data.role || ''}
                                onChange={(e) => handleChange('role', e.target.value)}
                                className="w-full bg-zinc-800 border border-zinc-700 rounded px-3 py-2 text-sm text-white focus:border-orange-500 focus:outline-none transition-colors"
                            />
                        </div>
                        <div>
                            <label className="block text-xs font-bold text-zinc-500 uppercase mb-1">Goal</label>
                            <textarea
                                rows={3}
                                value={data.goal || ''}
                                onChange={(e) => handleChange('goal', e.target.value)}
                                className="w-full bg-zinc-800 border border-zinc-700 rounded px-3 py-2 text-sm text-white focus:border-orange-500 focus:outline-none resize-none transition-colors"
                                placeholder="What is this agent's main objective?"
                            />
                        </div>
                        <div>
                            <label className="block text-xs font-bold text-zinc-500 uppercase mb-1">Backstory</label>
                            <textarea
                                rows={4}
                                value={data.backstory || ''}
                                onChange={(e) => handleChange('backstory', e.target.value)}
                                className="w-full bg-zinc-800 border border-zinc-700 rounded px-3 py-2 text-sm text-white focus:border-orange-500 focus:outline-none resize-none transition-colors"
                                placeholder="Give the agent some personality..."
                            />
                        </div>
                    </>
                )}

                {selectedNode.type === 'task' && (
                    <>
                        <div>
                            <label className="block text-xs font-bold text-zinc-500 uppercase mb-1">Description (Prompt)</label>
                            <textarea
                                rows={6}
                                value={data.description || ''}
                                onChange={(e) => handleChange('description', e.target.value)}
                                className="w-full bg-zinc-800 border border-zinc-700 rounded px-3 py-2 text-sm text-white focus:border-orange-500 focus:outline-none resize-none font-mono text-xs transition-colors"
                                placeholder="Describe the task in detail..."
                            />
                        </div>
                        <div>
                            <label className="block text-xs font-bold text-zinc-500 uppercase mb-1">Expected Output</label>
                            <textarea
                                rows={2}
                                value={data.expected_output || ''}
                                onChange={(e) => handleChange('expected_output', e.target.value)}
                                className="w-full bg-zinc-800 border border-zinc-700 rounded px-3 py-2 text-sm text-white focus:border-orange-500 focus:outline-none resize-none transition-colors"
                                placeholder="What should the result look like?"
                            />
                        </div>
                        <div className="flex items-center gap-2 pt-2">
                            <input
                                type="checkbox"
                                id="human_input"
                                checked={data.human_input || false}
                                onChange={(e) => handleChange('human_input', e.target.checked)}
                                className="w-4 h-4 rounded border-zinc-700 bg-zinc-800 text-orange-500 focus:ring-orange-500 transition-colors"
                            />
                            <label htmlFor="human_input" className="text-sm text-zinc-300 select-none cursor-pointer">
                                Require Human Input
                            </label>
                        </div>
                    </>
                )}
            </div>

            <div className="p-4 border-t border-zinc-800 bg-zinc-900 text-[10px] text-zinc-500">
                ID: <span className="font-mono">{selectedNode.id}</span>
            </div>
        </aside>
    );
};

export default NodeInspector;
