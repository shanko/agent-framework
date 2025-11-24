import React from 'react';
import {
    Bot,
    FileText,
    GripVertical,
    PenTool,
    Globe,
    Book,
    Briefcase,
    GraduationCap,
    Zap,
    LayoutTemplate,
    Database,
    Search,
    Wrench,
    Code,
    Cpu,
    Layers,
    Scissors,
    RefreshCw
} from 'lucide-react';

const Sidebar = () => {
    const onDragStart = (event, nodeType, label, role = '') => {
        event.dataTransfer.setData('application/reactflow', nodeType);
        event.dataTransfer.setData('application/label', label);
        if (role) {
            event.dataTransfer.setData('application/role', role);
        }
        event.dataTransfer.effectAllowed = 'move';
    };

    const DraggableItem = ({ type, label, role, icon: Icon, colorClass, bgClass }) => (
        <div
            className={`flex items-center gap-3 p-3 bg-zinc-800/50 border border-zinc-700/50 rounded-lg cursor-grab hover:bg-zinc-800 transition-all group ${colorClass}`}
            onDragStart={(event) => onDragStart(event, type, label, role)}
            draggable
        >
            <GripVertical size={16} className="text-zinc-600" />
            <div className={`p-1.5 rounded ${bgClass} group-hover:text-white transition-colors`}>
                <Icon size={18} />
            </div>
            <span className="text-sm font-medium text-zinc-200">{label}</span>
        </div>
    );

    const SectionHeader = ({ title, icon: Icon }) => (
        <div className="flex items-center gap-2 text-xs font-bold text-zinc-500 mb-3 mt-2 uppercase tracking-wider">
            {Icon && <Icon size={12} />}
            {title}
        </div>
    );

    return (
        <aside className="w-64 bg-zinc-900 border-r border-zinc-800 flex flex-col z-20 overflow-y-auto custom-scrollbar">
            <div className="p-4 border-b border-zinc-800">
                <h2 className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Node Palette</h2>
            </div>

            <div className="p-4 space-y-6">
                {/* Core Agents */}
                <div>
                    <SectionHeader title="Core Agents" icon={Cpu} />
                    <div className="space-y-2 pl-2 border-l border-zinc-800">
                        <DraggableItem
                            type="agent"
                            label="Base Agent"
                            role="General Agent"
                            icon={Bot}
                            colorClass="hover:border-orange-500/50"
                            bgClass="bg-orange-500/10 text-orange-500 group-hover:bg-orange-500"
                        />
                        <DraggableItem
                            type="agent"
                            label="Manager"
                            role="Project Manager"
                            icon={Layers}
                            colorClass="hover:border-orange-600/50"
                            bgClass="bg-orange-600/10 text-orange-600 group-hover:bg-orange-600"
                        />
                    </div>
                </div>

                {/* RAG & Knowledge */}
                <div>
                    <SectionHeader title="RAG & Knowledge" icon={Database} />
                    <div className="space-y-2 pl-2 border-l border-zinc-800">
                        <DraggableItem
                            type="agent"
                            label="RAG Agent"
                            role="Knowledge Retriever"
                            icon={Search}
                            colorClass="hover:border-blue-400/50"
                            bgClass="bg-blue-400/10 text-blue-400 group-hover:bg-blue-400"
                        />
                        <DraggableItem
                            type="agent"
                            label="Researcher"
                            role="Deep Researcher"
                            icon={Globe}
                            colorClass="hover:border-blue-600/50"
                            bgClass="bg-blue-600/10 text-blue-600 group-hover:bg-blue-600"
                        />
                    </div>
                </div>

                {/* Actions & Tools */}
                <div>
                    <SectionHeader title="Actions & Tools" icon={Wrench} />
                    <div className="space-y-2 pl-2 border-l border-zinc-800">
                        <DraggableItem
                            type="agent"
                            label="Action Agent"
                            role="Action Executor"
                            icon={Zap}
                            colorClass="hover:border-red-500/50"
                            bgClass="bg-red-500/10 text-red-500 group-hover:bg-red-500"
                        />
                        <DraggableItem
                            type="agent"
                            label="Coder"
                            role="Senior Developer"
                            icon={Code}
                            colorClass="hover:border-red-400/50"
                            bgClass="bg-red-400/10 text-red-400 group-hover:bg-red-400"
                        />
                    </div>
                </div>

                {/* Manipulation */}
                <div>
                    <SectionHeader title="Manipulation" icon={Scissors} />
                    <div className="space-y-2 pl-2 border-l border-zinc-800">
                        <DraggableItem
                            type="agent"
                            label="Data Transformer"
                            role="Data Engineer"
                            icon={RefreshCw}
                            colorClass="hover:border-purple-400/50"
                            bgClass="bg-purple-400/10 text-purple-400 group-hover:bg-purple-400"
                        />
                        <DraggableItem
                            type="agent"
                            label="Summarizer"
                            role="Content Summarizer"
                            icon={FileText}
                            colorClass="hover:border-purple-600/50"
                            bgClass="bg-purple-600/10 text-purple-600 group-hover:bg-purple-600"
                        />
                    </div>
                </div>

                {/* Specialized Roles */}
                <div>
                    <SectionHeader title="Specialized Roles" icon={Briefcase} />
                    <div className="space-y-2 pl-2 border-l border-zinc-800">
                        <DraggableItem
                            type="agent"
                            label="Writer"
                            role="Content Writer"
                            icon={PenTool}
                            colorClass="hover:border-pink-500/50"
                            bgClass="bg-pink-500/10 text-pink-500 group-hover:bg-pink-500"
                        />
                        <DraggableItem
                            type="agent"
                            label="CEO"
                            role="Chief Executive Officer"
                            icon={Briefcase}
                            colorClass="hover:border-yellow-600/50"
                            bgClass="bg-yellow-600/10 text-yellow-600 group-hover:bg-yellow-600"
                        />
                        <DraggableItem
                            type="agent"
                            label="Tutor"
                            role="AI Tutor"
                            icon={GraduationCap}
                            colorClass="hover:border-yellow-400/50"
                            bgClass="bg-yellow-400/10 text-yellow-400 group-hover:bg-yellow-400"
                        />
                    </div>
                </div>

                {/* Tasks & Workflows */}
                <div>
                    <SectionHeader title="Tasks & Flows" icon={LayoutTemplate} />
                    <div className="space-y-2 pl-2 border-l border-zinc-800">
                        <DraggableItem
                            type="task"
                            label="Task"
                            icon={FileText}
                            colorClass="hover:border-green-500/50"
                            bgClass="bg-green-500/10 text-green-500 group-hover:bg-green-500"
                        />
                        <DraggableItem
                            type="task"
                            label="Workflow"
                            icon={LayoutTemplate}
                            colorClass="hover:border-teal-500/50"
                            bgClass="bg-teal-500/10 text-teal-500 group-hover:bg-teal-500"
                        />
                    </div>
                </div>
            </div>
        </aside>
    );
};

export default Sidebar;
