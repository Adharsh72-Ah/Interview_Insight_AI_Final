import React, { useEffect } from 'react';
import { useMicrophone } from '../hooks/useMicrophone';

const Microphone = ({ isActive = true, onStop = null, maxDuration = null }) => {
  const { isRecording, error, audioLevel, duration, startRecording, stopRecording } = useMicrophone();

  useEffect(() => {
    if (isActive && !isRecording) {
      startRecording();
    }
  }, [isActive, isRecording, startRecording]);

  useEffect(() => {
    if (maxDuration && duration >= maxDuration && isRecording) {
      handleStop();
    }
  }, [duration, maxDuration, isRecording]);

  const handleStop = async () => {
    const audioBlob = await stopRecording();
    if (onStop) {
      onStop(audioBlob, duration);
    }
  };

  if (error) {
    return (
      <div className="flex items-center justify-center bg-red-100 border border-red-400 rounded-lg p-4">
        <div className="text-red-800">
          <p className="font-bold">Microphone Error</p>
          <p className="text-sm">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center gap-4">
      {/* Audio Level Visualizer */}
      <div className="w-full max-w-md">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-semibold">Audio Level</span>
          <span className="text-xs text-gray-600">{Math.round(audioLevel)}%</span>
        </div>
        <div className="relative h-2 bg-gray-200 rounded-full overflow-hidden">
          <div
            className={`h-full transition-all ${audioLevel > 70 ? 'bg-red-500' : audioLevel > 40 ? 'bg-yellow-500' : 'bg-green-500'}`}
            style={{ width: `${audioLevel}%` }}
          />
        </div>
      </div>

      {/* Duration Display */}
      <div className="text-center">
        <p className="text-2xl font-mono font-bold text-blue-600">
          {Math.floor(duration / 60).toString().padStart(2, '0')}:{(duration % 60).toString().padStart(2, '0')}
        </p>
        <p className="text-xs text-gray-600">Recording time</p>
      </div>

      {/* Status Indicator */}
      <div className="flex items-center gap-2">
        {isRecording && (
          <>
            <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
            <span className="text-sm font-semibold text-red-600">Recording...</span>
          </>
        )}
        {!isRecording && !error && (
          <>
            <div className="w-3 h-3 bg-green-500 rounded-full"></div>
            <span className="text-sm font-semibold text-green-600">Ready</span>
          </>
        )}
      </div>

      {/* Stop Button */}
      {isRecording && (
        <button
          onClick={handleStop}
          className="px-4 py-2 bg-red-500 text-white rounded-lg font-semibold hover:bg-red-600 transition"
        >
          ⏹️ Stop Recording
        </button>
      )}
    </div>
  );
};

export default Microphone;
