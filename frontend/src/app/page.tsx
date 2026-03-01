"use client";

import { useState, useEffect } from 'react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend, ResponsiveContainer,
  AreaChart, Area, ComposedChart, Line, PieChart, Pie, Cell
} from 'recharts';
import { Settings, BarChart3, Layout, TrendingDown, Layers, Info, PieChart as PieChartIcon, Package, Ruler, Sparkles, Bot, Send, Loader2 } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

export default function Home() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);

  // Params
  const [numFloors, setNumFloors] = useState(15);
  const [elementsPerFloor, setElementsPerFloor] = useState(60);
  const [floorCycleWeeks, setFloorCycleWeeks] = useState(2);
  const [overlapFactor, setOverlapFactor] = useState(50);
  const [cureWeeks, setCureWeeks] = useState(1);
  const [isSimulating, setIsSimulating] = useState(false);
  const [activeTab, setActiveTab] = useState<'analytics' | 'kits' | 'simulation' | 'kpis' | 'ai_copilot'>('analytics');

  // Chat State
  const [chatHistory, setChatHistory] = useState<{ role: string, content: string }[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [isChatting, setIsChatting] = useState(false);
  const fetchSimulation = async () => {
    setIsSimulating(true);
    try {
      const response = await fetch('http://localhost:8000/api/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          num_floors: numFloors,
          elements_per_floor: elementsPerFloor,
          floor_cycle_weeks: floorCycleWeeks,
          overlap_factor: overlapFactor / 100.0,
          cure_weeks: cureWeeks
        })
      });
      const result = await response.json();
      if (result.status === 'success') {
        setData(result.data);
        if (result.data.ai_insights) {
          setChatHistory([{ role: 'model', content: result.data.ai_insights }]);
        }
      }
    } catch (error) {
      console.error("Simulation failed:", error);
    } finally {
      setIsChatting(false);
      setIsSimulating(false);
      setLoading(false);
    }
  };

  const sendMessage = async () => {
    if (!chatInput.trim() || !data) return;

    const newMessage = { role: 'user', content: chatInput };
    const newHistory = [...chatHistory, newMessage];
    setChatHistory(newHistory);
    setChatInput('');
    setIsChatting(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: newMessage.content,
          history: chatHistory.slice(-10),
          context: {
            efficiency_metrics: data.efficiency_metrics,
            optimization_results: data.optimization_results
          }
        })
      });
      const result = await response.json();
      if (result.status === 'success') {
        setChatHistory([...newHistory, { role: 'model', content: result.response }]);
      }
    } catch (error) {
      console.error("Chat failed:", error);
      setChatHistory([...newHistory, { role: 'model', content: "Sorry, I encountered an error communicating with the backend. Please ensure the FastAPI server is running." }]);
    } finally {
      setIsChatting(false);
    }
  };

  // Initial load
  useEffect(() => {
    fetchSimulation();
  }, []);

  // Debounced update when sliders change
  useEffect(() => {
    if (loading) return; // skip first render bounce
    const timer = setTimeout(() => {
      fetchSimulation();
    }, 800);
    return () => clearTimeout(timer);
  }, [numFloors, elementsPerFloor, floorCycleWeeks, overlapFactor, cureWeeks]);

  if (loading || !data) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="flex flex-col items-center">
          <div className="animate-spin rounded-full h-16 w-16 border-t-4 border-createch-blue mb-4"></div>
          <h2 className="text-xl font-semibold text-createch-darkBlue">Initializing L&T CreaTech Engine...</h2>
        </div>
      </div>
    );
  }

  const eff = data.efficiency_metrics;
  const opt = data.optimization_results;
  const inv = data.inventory_metrics;

  // Formatting for Recharts
  const entropyData = Object.keys(eff.details).map(key => ({
    name: key,
    Entropy: eff.details[key].entropy
  }));

  const activeCurveData = inv.weekly_active_curve.map((d: any) => ({
    name: `W${d.week}`,
    Area: d.active_area
  }));

  const inventoryCompareData = [
    { name: 'Siloed Baseline', "Safety Stock": inv.baseline_safety_stock },
    { name: 'Pooled Optimized', "Safety Stock": inv.optimized_safety_stock },
  ];

  const signaturesData = Object.keys(eff.details).map(key => ({
    name: key,
    value: eff.details[key].unique_geometric_signatures
  }));
  const PIE_COLORS = ['#0056b3', '#00d4ff', '#e6f2ff', '#003d82', '#64748b', '#94a3b8'];

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Sidebar Controls */}
      <div className="w-80 bg-white border-r border-slate-200 shadow-sm flex flex-col h-screen sticky top-0">
        <div className="p-6 border-b border-slate-100 bg-createch-blue text-white">
          <div className="flex items-center gap-2 mb-1">
            <Layers className="h-6 w-6 text-createch-accent" />
            <h1 className="text-2xl font-bold tracking-tight">CreaTech</h1>
          </div>
          <p className="text-sm text-createch-lightBlue mb-0">by L&T Construction</p>
        </div>

        <div className="p-6 overflow-y-auto flex-1">
          <div className="flex items-center gap-2 mb-6 text-slate-800">
            <Settings className="w-5 h-5" />
            <h2 className="font-semibold text-lg">Project Controls</h2>
          </div>

          <div className="space-y-6">
            <div>
              <div className="flex justify-between mb-1">
                <label className="text-sm font-medium text-slate-700">Floors</label>
                <span className="text-sm text-createch-blue font-semibold">{numFloors}</span>
              </div>
              <input type="range" min="5" max="50" value={numFloors} onChange={(e) => setNumFloors(Number(e.target.value))} className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-createch-blue" />
            </div>

            <div>
              <div className="flex justify-between mb-1">
                <label className="text-sm font-medium text-slate-700">Elements / Floor</label>
                <span className="text-sm text-createch-blue font-semibold">{elementsPerFloor}</span>
              </div>
              <input type="range" min="20" max="100" value={elementsPerFloor} onChange={(e) => setElementsPerFloor(Number(e.target.value))} className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-createch-blue" />
            </div>

            <hr className="border-slate-200 my-4" />

            <div>
              <div className="flex justify-between mb-1">
                <label className="text-sm font-medium text-slate-700">Floor Cycle (Weeks)</label>
                <span className="text-sm text-createch-blue font-semibold">{floorCycleWeeks}</span>
              </div>
              <input type="range" min="1" max="6" value={floorCycleWeeks} onChange={(e) => setFloorCycleWeeks(Number(e.target.value))} className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-createch-blue" />
            </div>

            <div>
              <div className="flex justify-between mb-1">
                <label className="text-sm font-medium text-slate-700">Overlap Factor (%)</label>
                <span className="text-sm text-createch-blue font-semibold">{overlapFactor}%</span>
              </div>
              <input type="range" min="0" max="100" step="10" value={overlapFactor} onChange={(e) => setOverlapFactor(Number(e.target.value))} className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-createch-blue" />
            </div>

            <div>
              <div className="flex justify-between mb-1">
                <label className="text-sm font-medium text-slate-700">Cure Delay (Weeks)</label>
                <span className="text-sm text-createch-blue font-semibold">{cureWeeks}</span>
              </div>
              <input type="range" min="1" max="4" value={cureWeeks} onChange={(e) => setCureWeeks(Number(e.target.value))} className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-createch-blue" />
            </div>
          </div>

          <div className="mt-8 pt-6 border-t border-slate-200 text-xs text-slate-400">
            {isSimulating ? (
              <span className="flex items-center text-createch-blue">
                <div className="animate-spin h-3 w-3 border-2 border-createch-blue border-t-transparent rounded-full mr-2"></div>
                Optimizing Combinatorics...
              </span>
            ) : "Live Synchronization Active."}
          </div>
        </div>
      </div>

      {/* Main Dashboard Area */}
      <div className="flex-1 p-8 overflow-y-auto">
        <header className="mb-8">
          <h2 className="text-3xl font-bold text-slate-900 tracking-tight">Advanced Formwork Optimization</h2>
          <p className="text-slate-500 mt-1">Combinatorial Kit Planning & Risk-Adjusted Simulation</p>
        </header>

        {/* Top KPIs */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden transition-all duration-300 hover:shadow-md hover:border-createch-lightBlue p-6 border-l-4 border-l-createch-blue">
            <h3 className="text-sm font-medium text-slate-500 uppercase tracking-wider">Repetition Density</h3>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-bold text-createch-blue tracking-tight">{(eff.repetition_density * 100).toFixed(1)}%</span>
            </div>
          </div>
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden transition-all duration-300 hover:shadow-md hover:border-createch-lightBlue p-6 border-l-4 border-l-createch-blue">
            <h3 className="text-sm font-medium text-slate-500 uppercase tracking-wider">Kit Coverage</h3>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-bold text-createch-blue tracking-tight">{(opt.kit_coverage_ratio * 100).toFixed(1)}%</span>
            </div>
          </div>
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden transition-all duration-300 hover:shadow-md hover:border-createch-lightBlue p-6 border-l-4 border-l-createch-accent">
            <h3 className="text-sm font-medium text-slate-500 uppercase tracking-wider">SKU Complexity</h3>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-bold text-createch-blue tracking-tight">{opt.optimized_sku_complexity.toFixed(3)}</span>
            </div>
          </div>
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden transition-all duration-300 hover:shadow-md hover:border-createch-lightBlue p-6 border-l-4 border-l-emerald-500 bg-emerald-50/30">
            <h3 className="text-sm font-medium text-slate-500 uppercase tracking-wider text-emerald-700">Cost Savings</h3>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-bold text-emerald-600">${Math.round(inv.estimated_annual_saving).toLocaleString()}</span>
              <span className="text-sm text-emerald-600 flex items-center"><TrendingDown className="w-4 h-4 mr-1" /> Annually</span>
            </div>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex space-x-1 border-b border-slate-200 mb-8 overflow-x-auto whitespace-nowrap">
          {[
            { id: 'analytics', label: '📊 Element Analytics' },
            { id: 'kits', label: '🧩 Kit Optimization' },
            { id: 'simulation', label: '📈 Risk-Adjusted Schedule' },
            { id: 'kpis', label: '⚙️ Construction KPIs' },
            { id: 'ai_copilot', label: '✨ AI DfM Copilot' }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-6 py-3 text-sm font-medium border-b-2 transition-colors duration-200 ${activeTab === tab.id
                ? 'border-createch-blue text-createch-blue'
                : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
                }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Tab Content Areas */}
        <div className="min-h-[500px] mb-12">

          {/* TAB 1: Analytics */}
          {activeTab === 'analytics' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <div className="flex items-center gap-2 mb-6">
                  <BarChart3 className="text-createch-blue w-5 h-5" />
                  <h3 className="text-lg font-semibold text-slate-800">Dimensional Entropy by Element Type</h3>
                </div>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={entropyData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                      <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#475569', fontWeight: 500 }} />
                      <YAxis axisLine={false} tickLine={false} tick={{ fill: '#64748b' }} />
                      <RechartsTooltip cursor={{ fill: '#f1f5f9' }} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                      <Bar dataKey="Entropy" fill="#0056b3" radius={[6, 6, 0, 0]} barSize={40} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-sm text-slate-500 mt-4 text-center">Higher entropy indicates high variability in dimensions, requiring customized formwork.</p>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <div className="flex items-center gap-2 mb-6">
                  <PieChartIcon className="text-createch-blue w-5 h-5" />
                  <h3 className="text-lg font-semibold text-slate-800">Geometric Signatures</h3>
                </div>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={signaturesData}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={100}
                        paddingAngle={5}
                        dataKey="value"
                        label={({ name, percent }: any) => `${name} ${((percent || 0) * 100).toFixed(0)}%`}
                      >
                        {signaturesData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                        ))}
                      </Pie>
                      <RechartsTooltip contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-sm text-slate-500 mt-4 text-center">Number of unique geometric signatures required per element type.</p>
              </div>
            </div>
          )}

          {/* TAB 2: Kit Optimization */}
          {activeTab === 'kits' && (
            <div className="space-y-6">
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex flex-col md:flex-row items-center justify-between">
                <div>
                  <h3 className="text-xl font-bold text-slate-800">Combinatorial Grid Packing</h3>
                  <p className="text-slate-500 mt-1">Total Standard Library Panels optimized to build the project: <strong className="text-createch-blue">{opt.total_panels_required.toLocaleString()} units</strong> using just <strong className="text-createch-blue">{opt.global_unique_skus} unique SKUs</strong>.</p>
                </div>
                <Package className="w-12 h-12 text-createch-lightBlue hidden md:block" />
              </div>

              <div className="grid grid-cols-1 gap-6">
                {Object.keys(opt.details).map(etype => {
                  const edata = opt.details[etype];
                  if (!edata.optimized_kits || edata.optimized_kits.length === 0) return null;
                  return (
                    <div key={etype} className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                      <h4 className="text-lg font-bold text-slate-800 mb-4 flex items-center gap-2"><Layout className="w-5 h-5 text-createch-blue" /> {etype} Standardized Panel Kits (Top Configs)</h4>
                      <div className="space-y-4">
                        {edata.optimized_kits.map((kit: any, i: number) => {
                          const compStr = Object.entries(kit.kit_composition).map(([sku, cnt]) => `${sku} (x${cnt})`).join(', ');
                          return (
                            <div key={i} className="flex flex-col md:flex-row md:items-center justify-between p-4 bg-slate-50 rounded-lg border border-slate-100">
                              <div className="mb-2 md:mb-0">
                                <p className="font-semibold text-slate-700">Kit #{i + 1} <span className="text-sm font-normal text-slate-500">({kit.element_count} elements, {kit.signature_area.toFixed(2)}m² each)</span></p>
                                <p className="text-sm text-createch-blue font-medium mt-1">Components: {compStr}</p>
                              </div>
                              <div className="text-left md:text-right">
                                <span className="block text-xs text-slate-500 uppercase font-semibold">Overage Waste</span>
                                <span className={`text-lg font-bold ${kit.overage_waste < 0.5 ? 'text-emerald-500' : 'text-amber-500'}`}>{kit.overage_waste.toFixed(2)} m²</span>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* TAB 3: Risk-Adjusted Simulation */}
          {activeTab === 'simulation' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden transition-all duration-300 hover:shadow-md hover:border-createch-lightBlue p-6">
                <div className="flex items-center gap-2 mb-6">
                  <BarChart3 className="text-createch-blue w-5 h-5" />
                  <h3 className="text-lg font-semibold text-slate-800">Active Peak Demand Simulation</h3>
                </div>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={activeCurveData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                      <defs>
                        <linearGradient id="colorArea" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#0056b3" stopOpacity={0.3} />
                          <stop offset="95%" stopColor="#0056b3" stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                      <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#64748b' }} />
                      <YAxis axisLine={false} tickLine={false} tick={{ fill: '#64748b' }} />
                      <RechartsTooltip contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                      <Area type="monotone" dataKey="Area" stroke="#0056b3" strokeWidth={3} fillOpacity={1} fill="url(#colorArea)" />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden transition-all duration-300 hover:shadow-md hover:border-createch-lightBlue p-6">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-2">
                    <Layout className="text-createch-blue w-5 h-5" />
                    <h3 className="text-lg font-semibold text-slate-800">Risk-Adjusted Safety Stock Reduction</h3>
                  </div>
                </div>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={inventoryCompareData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }} barSize={60}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                      <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#475569', fontWeight: 500 }} />
                      <YAxis axisLine={false} tickLine={false} tick={{ fill: '#64748b' }} />
                      <RechartsTooltip cursor={{ fill: '#f1f5f9' }} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                      <Bar dataKey="Safety Stock" fill="#0056b3" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: KPIs */}
          {/* TAB 4: KPIs */}
          {activeTab === 'kpis' && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8 flex flex-col items-center text-center">
                <div className="w-16 h-16 bg-createch-lightBlue rounded-full flex items-center justify-center mb-4">
                  <Layers className="w-8 h-8 text-createch-blue" />
                </div>
                <h3 className="text-slate-500 uppercase tracking-widest text-sm font-semibold mb-2">Total Concrete Volume</h3>
                <span className="text-5xl font-bold text-slate-800">{data.total_volume_m3.toLocaleString(undefined, { maximumFractionDigits: 1 })} m³</span>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8 flex flex-col items-center text-center">
                <div className="w-16 h-16 bg-createch-lightBlue rounded-full flex items-center justify-center mb-4">
                  <Layout className="w-8 h-8 text-createch-blue" />
                </div>
                <h3 className="text-slate-500 uppercase tracking-widest text-sm font-semibold mb-2">Total Formwork Area</h3>
                <span className="text-5xl font-bold text-slate-800">{data.total_area_m2.toLocaleString(undefined, { maximumFractionDigits: 1 })} m²</span>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8 flex flex-col items-center text-center md:col-span-2">
                <div className="w-16 h-16 bg-createch-lightBlue rounded-full flex items-center justify-center mb-4">
                  <Ruler className="w-8 h-8 text-createch-blue" />
                </div>
                <h3 className="text-slate-500 uppercase tracking-widest text-sm font-semibold mb-2">Formwork to Concrete Ratio</h3>
                <span className="text-5xl font-bold text-slate-800">{(data.total_area_m2 / data.total_volume_m3).toFixed(2)} m²/m³</span>
                <p className="text-sm text-slate-400 mt-2">A lower ratio typically indicates a more efficient, monolithic design.</p>
              </div>
            </div>
          )}

          {/* TAB 5: AI Copilot */}
          {activeTab === 'ai_copilot' && (
            <div className="bg-gradient-to-br from-[#f8fafc] to-[#e6f2ff] rounded-xl shadow-sm border border-createch-lightBlue p-0 relative overflow-hidden flex flex-col h-[600px]">
              {/* Decorative background circle */}
              <div className="absolute -top-24 -right-24 w-64 h-64 bg-createch-blue/5 rounded-full blur-3xl pointer-events-none"></div>

              <div className="flex items-center gap-4 p-6 border-b border-createch-lightBlue/50 bg-white/50 backdrop-blur-sm z-10">
                <div className="w-12 h-12 bg-createch-blue text-white rounded-xl flex items-center justify-center shadow-lg shadow-createch-blue/20 shrink-0">
                  <Bot className="w-7 h-7" />
                </div>
                <div>
                  <h3 className="text-xl font-bold text-slate-800 flex items-center gap-2">
                    L&T Design-for-Manufacturability Copilot <Sparkles className="w-4 h-4 text-amber-500" />
                  </h3>
                  <p className="text-slate-500 mt-1 text-sm font-medium">Interactive AI Assistant for Formwork Optimization & BoQ Standardisation</p>
                </div>
              </div>

              {/* Chat Messages Area */}
              <div className="flex-1 overflow-y-auto p-6 space-y-6 z-10 scrollbar-thin scrollbar-thumb-slate-200">
                {chatHistory.length === 0 && (
                  <div className="text-center text-slate-500 py-10">
                    <Bot className="w-12 h-12 mx-auto text-slate-300 mb-4" />
                    <p>Run a simulation first to generate the initial BoQ DfM insights.</p>
                  </div>
                )}

                {chatHistory.map((msg, idx) => (
                  <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[85%] rounded-2xl p-5 shadow-sm bg-white border border-slate-200 text-slate-700 ${msg.role === 'user' ? 'rounded-tr-sm' : 'rounded-tl-sm'
                      }`}>
                      {msg.role === 'user' ? (
                        <p className="whitespace-pre-wrap">{msg.content}</p>
                      ) : (
                        <div className="prose prose-sm max-w-none prose-li:marker:text-createch-blue">
                          <ReactMarkdown>{msg.content}</ReactMarkdown>
                        </div>
                      )}
                    </div>
                  </div>
                ))}

                {isChatting && (
                  <div className="flex justify-start">
                    <div className="bg-white border border-slate-200 rounded-2xl rounded-tl-sm p-5 shadow-sm">
                      <Loader2 className="w-5 h-5 text-createch-blue animate-spin" />
                    </div>
                  </div>
                )}
              </div>

              {/* Chat Input Area */}
              <div className="p-4 bg-white border-t border-slate-200 z-10">
                <form
                  onSubmit={(e) => { e.preventDefault(); sendMessage(); }}
                  className="flex gap-3 max-w-4xl mx-auto"
                >
                  <input
                    type="text"
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    placeholder="Ask the AI Copilot about the BoQ, waste, or kit optimization..."
                    className="flex-1 bg-slate-50 border border-slate-200 rounded-xl px-4 py-3 text-slate-700 focus:outline-none focus:ring-2 focus:ring-createch-blue/50 focus:border-createch-blue transition-all"
                    disabled={isChatting || !data}
                  />
                  <button
                    type="submit"
                    disabled={isChatting || !chatInput.trim() || !data}
                    className="bg-createch-blue hover:bg-createch-accent text-white rounded-xl px-5 py-3 flex items-center justify-center transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-md shadow-createch-blue/20"
                  >
                    {isChatting ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
                  </button>
                </form>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
