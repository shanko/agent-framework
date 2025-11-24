import React, { memo } from 'react';
import { Handle, Position } from 'reactflow';
import { Bot, FileText, Brain, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';

const StatusIcon = ({ status }) => {
    if (status === 'thinking') return <Loader2 size={14} className="text-yellow-500 animate-spin" />;
    if (status === 'success') return <CheckCircle size={14} className="text-green-500" />;
    if (status === 'error') return <AlertCircle size={14} className="text-red-500" />;
    return null;
};

const AgentNode = ({ data, selected }) => {
    const statusColor = data.status === 'error' ? 'border-red-500' :
        data.status === 'success' ? 'border-green-500' :
            data.status === 'thinking' ? 'border-yellow-500' :
                data.active ? 'border-green-500' :
                    selected ? 'border-orange-500' : 'border-zinc-700';

    return (
        <div className={`px-4 py-2 shadow-lg rounded-lg bg-zinc-800 border-2 min-w-[150px] transition-all duration-300 ${statusColor} ${data.active ? 'shadow-[0_0_20px_rgba(34,197,94,0.4)] scale-105' : 'hover:border-zinc-600'}`}>
            <Handle type="target" position={Position.Top} className="w-3 h-3 bg-zinc-500" />
            <div className="flex items-center">
                <div className={`rounded-lg p-1.5 flex justify-center items-center bg-zinc-900/50 mr-3 ${data.active ? 'animate-pulse' : ''}`}>
                    <Bot size={18} className={data.active ? 'text-green-400' : 'text-orange-500'} />
                </div>
                <div className="flex-1">
                    <div className="flex items-center justify-between gap-2">
                        <div className="text-sm font-bold text-zinc-100">{data.label}</div>
                        <StatusIcon status={data.status} />
                    </div>
                    <div className="text-[10px] uppercase tracking-wider font-semibold text-zinc-500">{data.role}</div>
                </div>
            </div>
            <Handle type="source" position={Position.Bottom} className="w-3 h-3 bg-zinc-500" />
        </div>
    );
};

const TaskNode = ({ data, selected }) => {
    const statusColor = data.status === 'error' ? 'border-red-500' :
        data.status === 'success' ? 'border-green-500' :
            data.status === 'thinking' ? 'border-yellow-500' :
                data.active ? 'border-green-500' :
                    selected ? 'border-green-500' : 'border-zinc-700';

    return (
        <div className={`px-4 py-2 shadow-lg rounded-lg bg-zinc-800 border-2 min-w-[150px] transition-all duration-300 ${statusColor} ${data.active ? 'shadow-[0_0_20px_rgba(34,197,94,0.4)] scale-105' : 'hover:border-zinc-600'}`}>
            <Handle type="target" position={Position.Top} className="w-3 h-3 bg-zinc-500" />
            <div className="flex items-center">
                <div className={`rounded-lg p-1.5 flex justify-center items-center bg-zinc-900/50 mr-3 ${data.active ? 'animate-pulse' : ''}`}>
                    <FileText size={18} className={data.active ? 'text-green-400' : 'text-green-500'} />
                </div>
                <div className="flex-1">
                    <div className="flex items-center justify-between gap-2">
                        <div className="text-sm font-bold text-zinc-100">{data.label}</div>
                        <StatusIcon status={data.status} />
                    </div>
                    <div className="text-[10px] text-zinc-500 truncate max-w-[150px]">{data.description}</div>
                </div>
            </div>
            <Handle type="source" position={Position.Bottom} className="w-3 h-3 bg-zinc-500" />
        </div>
    );
};

export const nodeTypes = {
    agent: AgentNode,
    task: TaskNode,
};
