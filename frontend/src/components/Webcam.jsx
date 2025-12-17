import React, { useEffect, useRef } from 'react';
import { useWebcam } from '../hooks/useWebcam';

const Webcam = ({ isActive = true, onFrame = null, className = '' }) => {
  const { videoRef, startWebcam, stopWebcam, captureFrame, error } = useWebcam();
  const captureIntervalRef = useRef(null);

  useEffect(() => {
    if (isActive) {
      startWebcam();

      // Capture frames periodically for expression analysis
      if (onFrame) {
        captureIntervalRef.current = setInterval(async () => {
          const frameData = await captureFrame();
          if (frameData) {
            onFrame(frameData);
          }
        }, 1000); // Every second
      }
    } else {
      stopWebcam();
      if (captureIntervalRef.current) {
        clearInterval(captureIntervalRef.current);
      }
    }

    return () => {
      if (captureIntervalRef.current) {
        clearInterval(captureIntervalRef.current);
      }
    };
  }, [isActive, startWebcam, stopWebcam, captureFrame, onFrame]);

  if (error) {
    return (
      <div className={`flex items-center justify-center bg-red-100 border border-red-400 rounded-lg p-4 ${className}`}>
        <div className="text-red-800">
          <p className="font-bold">Webcam Error</p>
          <p className="text-sm">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className={`relative bg-black rounded-lg overflow-hidden ${className}`}>
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        className="w-full h-full object-cover"
      />
      <div className="absolute top-4 right-4 bg-red-600 text-white px-3 py-1 rounded-full text-sm font-semibold">
        🔴 RECORDING
      </div>
    </div>
  );
};

export default Webcam;
