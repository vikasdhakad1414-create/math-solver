import React, { useState, useRef, useEffect } from 'react';
import { 
  Camera, 
  Upload, 
  Edit3, 
  Sparkles, 
  RefreshCw, 
  Trash2, 
  Check, 
  Video, 
  Image as ImageIcon,
  HelpCircle,
  FolderOpen
} from 'lucide-react';
import MathView from './MathView';

export default function CapturePanel({ 
  onImageCaptured, 
  onSampleSelected, 
  samples = [],
  isScanning = false,
  capturedImage = null,
  onClearImage
}) {
  const [activeTab, setActiveTab] = useState('upload'); // 'upload' | 'camera' | 'draw' | 'samples'
  
  // Camera State
  const videoRef = useRef(null);
  const [cameraStream, setCameraStream] = useState(null);
  const [cameraError, setCameraError] = useState(null);
  const [facingMode, setFacingMode] = useState('environment'); // 'environment' | 'user'

  // Canvas Whiteboard State
  const canvasRef = useRef(null);
  const [isDrawing, setIsDrawing] = useState(false);
  const [penColor, setPenColor] = useState('#1e293b');
  const [penWidth, setPenWidth] = useState(3);
  const [hasDrawn, setHasDrawn] = useState(false);

  // Drag and drop state
  const [dragOver, setDragOver] = useState(false);

  // Initialize/Stop Camera
  useEffect(() => {
    if (activeTab === 'camera') {
      startCamera();
    } else {
      stopCamera();
    }
    return () => stopCamera();
  }, [activeTab, facingMode]);

  const startCamera = async () => {
    setCameraError(null);
    try {
      if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
      }
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { 
          facingMode: facingMode,
          width: { ideal: 1280 },
          height: { ideal: 720 }
        }
      });
      setCameraStream(stream);
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err) {
      console.warn("Camera access failed:", err);
      setCameraError("Camera unavailable or permission denied. Please upload an image or use the whiteboard sketchpad.");
    }
  };

  const stopCamera = () => {
    if (cameraStream) {
      cameraStream.getTracks().forEach(track => track.stop());
      setCameraStream(null);
    }
  };

  const snapPhoto = () => {
    if (!videoRef.current) return;
    const video = videoRef.current;
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    const base64 = canvas.toDataURL('image/jpeg', 0.85);
    onImageCaptured(base64);
  };

  // Handle File Upload
  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      processFile(file);
    }
  };

  const processFile = (file) => {
    const reader = new FileReader();
    reader.onload = (ev) => {
      if (ev.target?.result) {
        onImageCaptured(ev.target.result);
      }
    };
    reader.readAsDataURL(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files?.[0];
    if (file) {
      processFile(file);
    }
  };

  // Whiteboard drawing handlers
  const startDraw = (e) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const ctx = canvas.getContext('2d');
    ctx.beginPath();
    const clientX = e.clientX || (e.touches && e.touches[0].clientX);
    const clientY = e.clientY || (e.touches && e.touches[0].clientY);
    ctx.moveTo(clientX - rect.left, clientY - rect.top);
    setIsDrawing(true);
    setHasDrawn(true);
  };

  const draw = (e) => {
    if (!isDrawing) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const ctx = canvas.getContext('2d');
    ctx.strokeStyle = penColor;
    ctx.lineWidth = penWidth;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    const clientX = e.clientX || (e.touches && e.touches[0].clientX);
    const clientY = e.clientY || (e.touches && e.touches[0].clientY);
    ctx.lineTo(clientX - rect.left, clientY - rect.top);
    ctx.stroke();
  };

  const stopDraw = () => {
    setIsDrawing(false);
  };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    setHasDrawn(false);
  };

  const submitCanvasDrawing = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const tempCanvas = document.createElement('canvas');
    tempCanvas.width = canvas.width;
    tempCanvas.height = canvas.height;
    const tempCtx = tempCanvas.getContext('2d');
    tempCtx.fillStyle = '#ffffff';
    tempCtx.fillRect(0, 0, tempCanvas.width, tempCanvas.height);
    tempCtx.drawImage(canvas, 0, 0);
    const base64 = tempCanvas.toDataURL('image/jpeg', 0.9);
    onImageCaptured(base64);
  };

  return (
    <div className="bg-white rounded-2xl border border-paper-border shadow-notebook overflow-hidden">
      {/* Input Method Navigation Tabs */}
      <div className="flex border-b border-paper-border bg-paper-50 px-3 pt-2 gap-1 sm:gap-2 overflow-x-auto">
        <button
          onClick={() => setActiveTab('upload')}
          className={`flex items-center gap-2 px-3.5 py-2.5 rounded-t-xl text-xs sm:text-sm font-medium border-t border-x transition-all ${
            activeTab === 'upload'
              ? 'bg-white text-marigold-700 border-paper-border shadow-sm -mb-px font-semibold'
              : 'border-transparent text-ink-light hover:text-ink'
          }`}
        >
          <Upload className="w-4 h-4 text-marigold-600" />
          <span>Upload Image</span>
        </button>

        <button
          onClick={() => setActiveTab('camera')}
          className={`flex items-center gap-2 px-3.5 py-2.5 rounded-t-xl text-xs sm:text-sm font-medium border-t border-x transition-all ${
            activeTab === 'camera'
              ? 'bg-white text-marigold-700 border-paper-border shadow-sm -mb-px font-semibold'
              : 'border-transparent text-ink-light hover:text-ink'
          }`}
        >
          <Camera className="w-4 h-4 text-marigold-600" />
          <span>Snap Photo</span>
        </button>

        <button
          onClick={() => setActiveTab('draw')}
          className={`flex items-center gap-2 px-3.5 py-2.5 rounded-t-xl text-xs sm:text-sm font-medium border-t border-x transition-all ${
            activeTab === 'draw'
              ? 'bg-white text-marigold-700 border-paper-border shadow-sm -mb-px font-semibold'
              : 'border-transparent text-ink-light hover:text-ink'
          }`}
        >
          <Edit3 className="w-4 h-4 text-marigold-600" />
          <span>Write Math</span>
        </button>

        <button
          onClick={() => setActiveTab('samples')}
          className={`flex items-center gap-2 px-3.5 py-2.5 rounded-t-xl text-xs sm:text-sm font-medium border-t border-x transition-all ${
            activeTab === 'samples'
              ? 'bg-white text-marigold-700 border-paper-border shadow-sm -mb-px font-semibold'
              : 'border-transparent text-ink-light hover:text-ink'
          }`}
        >
          <Sparkles className="w-4 h-4 text-amber-500" />
          <span>Sample Gallery</span>
        </button>
      </div>

      {/* Tab Panels */}
      <div className="p-4 sm:p-6">
        {/* 1. UPLOAD TAB */}
        {activeTab === 'upload' && (
          <div>
            {capturedImage ? (
              <div className="space-y-3">
                <div className="relative rounded-xl border border-paper-border bg-paper-50 p-3 overflow-hidden flex flex-col items-center justify-center">
                  <div className="flex items-center justify-between w-full pb-2 mb-2 border-b border-paper-border text-xs">
                    <span className="font-bold text-emerald-800 flex items-center gap-1.5">
                      <Check className="w-4 h-4 text-emerald-600" />
                      Uploaded Math Image Loaded
                    </span>
                    {onClearImage && (
                      <button
                        onClick={onClearImage}
                        className="text-red-600 hover:text-red-700 text-xs font-semibold hover:underline"
                      >
                        Remove Image
                      </button>
                    )}
                  </div>
                  <img
                    src={capturedImage}
                    alt="Captured Math Expression"
                    className="max-h-48 rounded-lg object-contain border border-paper-border/80 shadow-sm"
                  />
                </div>

                <div className="flex items-center justify-between gap-2">
                  <label className="flex-1 text-center py-2 px-3 rounded-xl bg-paper-100 hover:bg-paper-200 border border-paper-border text-xs font-semibold text-ink cursor-pointer transition-colors">
                    <span>Choose Different Photo</span>
                    <input
                      type="file"
                      accept="image/*"
                      onChange={handleFileChange}
                      className="hidden"
                    />
                  </label>
                  <button
                    onClick={() => onImageCaptured(capturedImage)}
                    disabled={isScanning}
                    className="py-2 px-4 rounded-xl bg-marigold-500 hover:bg-marigold-600 text-amber-950 font-bold text-xs shadow-sm transition-all flex items-center gap-1.5"
                  >
                    <RefreshCw className={`w-3.5 h-3.5 ${isScanning ? 'animate-spin' : ''}`} />
                    <span>{isScanning ? 'Scanning...' : 'Re-scan'}</span>
                  </button>
                </div>
              </div>
            ) : (
              <div
                onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
                className={`border-2 border-dashed rounded-xl p-8 text-center transition-all ${
                  dragOver 
                    ? 'border-marigold-500 bg-marigold-50/50 scale-[0.99]' 
                    : 'border-paper-border bg-paper-50/60 hover:bg-paper-50 hover:border-marigold-300'
                }`}
              >
                <div className="w-14 h-14 mx-auto rounded-2xl bg-marigold-100 flex items-center justify-center text-marigold-600 mb-3 shadow-inner">
                  <ImageIcon className="w-7 h-7" />
                </div>
                <h3 className="text-base font-semibold text-ink mb-1">
                  Drop handwritten math photo or textbook scan
                </h3>
                <p className="text-xs text-ink-light max-w-sm mx-auto mb-4">
                  Works with notebook pages, worksheets, sketches, or math captures.
                </p>
                <label className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-marigold-500 hover:bg-marigold-600 text-amber-950 font-semibold text-xs sm:text-sm shadow-sm hover:shadow cursor-pointer transition-all">
                  <FolderOpen className="w-4 h-4" />
                  <span>Browse File</span>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleFileChange}
                    className="hidden"
                  />
                </label>
              </div>
            )}
          </div>
        )}

        {/* 2. CAMERA TAB */}
        {activeTab === 'camera' && (
          <div className="space-y-4">
            {cameraError ? (
              <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs sm:text-sm">
                <p className="font-semibold mb-1">Camera Notice</p>
                <p>{cameraError}</p>
                <button
                  onClick={startCamera}
                  className="mt-3 px-3 py-1.5 rounded-lg bg-amber-200 hover:bg-amber-300 font-medium text-xs transition-colors"
                >
                  Retry Camera Permission
                </button>
              </div>
            ) : (
              <div className="relative rounded-xl overflow-hidden bg-ink-dark aspect-video max-h-[360px] flex items-center justify-center">
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className="w-full h-full object-cover"
                />
                
                {/* Viewfinder Target Box Overlay */}
                <div className="absolute inset-8 border-2 border-dashed border-marigold-400/80 rounded-lg pointer-events-none flex flex-col justify-between p-3">
                  <span className="text-[10px] text-marigold-300 bg-black/40 px-2 py-0.5 rounded w-max">
                    Align math equation here
                  </span>
                </div>

                {/* Floating Snap Button */}
                <div className="absolute bottom-4 inset-x-0 flex justify-center items-center gap-3">
                  <button
                    onClick={() => setFacingMode(prev => prev === 'environment' ? 'user' : 'environment')}
                    className="p-2.5 rounded-full bg-black/50 hover:bg-black/70 text-white backdrop-blur-sm transition-all"
                    title="Flip camera"
                  >
                    <RefreshCw className="w-4 h-4" />
                  </button>
                  <button
                    onClick={snapPhoto}
                    disabled={isScanning}
                    className="flex items-center gap-2 px-6 py-2.5 rounded-full bg-marigold-500 hover:bg-marigold-400 text-amber-950 font-bold text-sm shadow-lg transform active:scale-95 transition-all"
                  >
                    <Camera className="w-4 h-4" />
                    <span>Snap & Scan</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {/* 3. DRAW / WHITEBOARD TAB */}
        {activeTab === 'draw' && (
          <div className="space-y-3">
            {/* Whiteboard Toolbar */}
            <div className="flex items-center justify-between flex-wrap gap-2 pb-2 border-b border-paper-border">
              <div className="flex items-center gap-2">
                <span className="text-xs font-medium text-ink-light">Ink:</span>
                <button
                  onClick={() => setPenColor('#1e293b')}
                  className={`w-6 h-6 rounded-full bg-ink transition-transform ${penColor === '#1e293b' ? 'ring-2 ring-marigold-500 scale-110' : ''}`}
                  title="Black ink"
                />
                <button
                  onClick={() => setPenColor('#1d4ed8')}
                  className={`w-6 h-6 rounded-full bg-blue-700 transition-transform ${penColor === '#1d4ed8' ? 'ring-2 ring-marigold-500 scale-110' : ''}`}
                  title="Blue ink"
                />
                <button
                  onClick={() => setPenColor('#b91c1c')}
                  className={`w-6 h-6 rounded-full bg-red-700 transition-transform ${penColor === '#b91c1c' ? 'ring-2 ring-marigold-500 scale-110' : ''}`}
                  title="Red ink"
                />
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={clearCanvas}
                  className="flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium text-red-600 hover:bg-red-50 border border-red-200 transition-colors"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                  <span>Clear</span>
                </button>
                <button
                  onClick={submitCanvasDrawing}
                  disabled={!hasDrawn || isScanning}
                  className="flex items-center gap-1 px-3.5 py-1 rounded-lg text-xs font-semibold bg-marigold-500 hover:bg-marigold-600 text-amber-950 disabled:opacity-50 transition-all"
                >
                  <Check className="w-3.5 h-3.5" />
                  <span>Scan Drawing</span>
                </button>
              </div>
            </div>

            {/* Canvas Drawing Surface */}
            <div className="relative rounded-xl border border-paper-border bg-grid-notebook overflow-hidden cursor-crosshair h-[220px]">
              <canvas
                ref={canvasRef}
                width={800}
                height={220}
                className="w-full h-full touch-none"
                onMouseDown={startDraw}
                onMouseMove={draw}
                onMouseUp={stopDraw}
                onMouseLeave={stopDraw}
                onTouchStart={startDraw}
                onTouchMove={draw}
                onTouchEnd={stopDraw}
              />
              {!hasDrawn && (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none text-ink-light/40 font-handwriting text-2xl">
                  Write or sketch any equation with your mouse or finger here...
                </div>
              )}
            </div>
          </div>
        )}

        {/* 4. SAMPLE PROBLEMS GALLERY */}
        {activeTab === 'samples' && (
          <div className="space-y-3">
            <p className="text-xs text-ink-light">
              Select any pre-configured exam problem to immediately test the step-by-step teaching engine:
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              {samples.map((sample) => (
                <div
                  key={sample.id}
                  onClick={() => onSampleSelected(sample)}
                  className="group p-3 rounded-xl border border-paper-border bg-paper-50 hover:bg-marigold-50/50 hover:border-marigold-300 cursor-pointer transition-all text-left flex flex-col justify-between"
                >
                  <div className="flex items-start justify-between gap-2 mb-1">
                    <span className="text-xs font-semibold text-ink group-hover:text-marigold-900 line-clamp-1">
                      {sample.title}
                    </span>
                    <span className={`text-[9px] uppercase font-bold px-1.5 py-0.5 rounded ${
                      sample.difficulty === 'easy' ? 'bg-emerald-100 text-emerald-800' :
                      sample.difficulty === 'hard' ? 'bg-purple-100 text-purple-800' :
                      'bg-amber-100 text-amber-800'
                    }`}>
                      {sample.difficulty}
                    </span>
                  </div>
                  <div className="py-1 px-2 bg-white rounded-lg border border-paper-border/60 text-xs overflow-x-auto text-ink">
                    <MathView math={sample.latex || sample.expression} />
                  </div>
                  <p className="text-[11px] text-ink-light mt-1.5 line-clamp-1">
                    {sample.notes}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
