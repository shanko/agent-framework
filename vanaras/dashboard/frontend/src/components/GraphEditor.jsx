import React, { useState, useCallback, useRef } from 'react';
import ReactFlow, {
    ReactFlowProvider,
    addEdge,
    useEdgesState,
    Controls,
    Background,
    MiniMap,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { nodeTypes } from './CustomNodes';


let id = 3;
const getId = () => `${id++}`;

const GraphEditor = ({ onNodeSelect, nodes, onNodesChange, setNodes, edges, onEdgesChange, setEdges }) => {
    const reactFlowWrapper = useRef(null);
    const [reactFlowInstance, setReactFlowInstance] = useState(null);

    const onConnect = useCallback((params) => setEdges((eds) => addEdge(params, eds)), []);

    const onDragOver = useCallback((event) => {
        event.preventDefault();
        event.dataTransfer.dropEffect = 'move';
    }, []);

    const onDrop = useCallback(
        (event) => {
            event.preventDefault();

            const type = event.dataTransfer.getData('application/reactflow');
            const label = event.dataTransfer.getData('application/label');
            const role = event.dataTransfer.getData('application/role');

            // check if the dropped element is valid
            if (typeof type === 'undefined' || !type) {
                return;
            }

            const position = reactFlowInstance.screenToFlowPosition({
                x: event.clientX,
                y: event.clientY,
            });

            const newNode = {
                id: getId(),
                type,
                position,
                data: {
                    label: label || `${type} node`,
                    role: role || (type === 'agent' ? 'Agent' : undefined)
                },
            };

            // We need to use the setNodes from props (which might be the state setter or a wrapper)
            // If onNodesChange is used for dragging, we need setNodes for adding.
            // Ideally App.jsx passes setNodes.
            setNodes((nds) => nds.concat(newNode));
        },
        [reactFlowInstance, setNodes],
    );

    const onNodeClick = useCallback((event, node) => {
        onNodeSelect(node);
    }, [onNodeSelect]);

    const onPaneClick = useCallback(() => {
        onNodeSelect(null);
    }, [onNodeSelect]);

    return (
        <div className="w-full h-full" ref={reactFlowWrapper}>
            <ReactFlowProvider>
                <ReactFlow
                    nodes={nodes}
                    edges={edges}
                    onNodesChange={onNodesChange}
                    onEdgesChange={onEdgesChange}
                    onConnect={onConnect}
                    onInit={setReactFlowInstance}
                    onDrop={onDrop}
                    onDragOver={onDragOver}
                    onNodeClick={onNodeClick}
                    onPaneClick={onPaneClick}
                    nodeTypes={nodeTypes}
                    fitView
                    className="bg-black"
                >
                    <Background color="#27272a" gap={20} size={1} />
                    <Controls className="bg-zinc-800 border-zinc-700 fill-zinc-400 rounded-lg overflow-hidden shadow-xl" />
                    <MiniMap
                        nodeColor={(n) => {
                            if (n.type === 'agent') return '#f97316'; // Orange
                            if (n.type === 'task') return '#22c55e'; // Green
                            return '#fff';
                        }}
                        maskColor="rgba(0, 0, 0, 0.6)"
                        className="bg-zinc-900 border border-zinc-800 rounded-lg overflow-hidden shadow-xl"
                    />
                </ReactFlow>
            </ReactFlowProvider>
        </div>
    );
};

export default GraphEditor;
